"""Autonomous research from deterministic local evidence and optional public discovery."""

from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urljoin

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from ..errors import ContractError
from .extract import Corpus, cad_links, clean, extract_claim
from .providers import AcquisitionError, SourceBytes, WebProvider, public_https


@lru_cache(maxsize=2)
def _validator(name):
    schema = json.loads(files(__package__).joinpath(name + ".schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _check_schema(name, payload):
    error = best_match(_validator(name).iter_errors(payload))
    if error:
        location = "/".join(str(item) for item in error.absolute_path)
        raise ContractError(f"research_{name}_schema", f"/{name}/{location}", error.message)


def _validate_options(request):
    options = request["options"]
    _check_schema("options", options)
    budgets = request["policy"]["budgets"]
    for key in ("max_requests", "max_bytes"):
        if key in budgets and (type(budgets[key]) is not int or budgets[key] <= 0):
            raise ContractError("research_budget", f"/policy/budgets/{key}", "expected a positive integer")
    sources = options.get("source_inputs", [])
    seen = set()
    for source in sources:
        identifier = source["id"]
        if identifier in seen or set(source.get("derived_from", [])) - seen:
            raise ContractError("research_source_lineage", "/options/source_inputs", f"duplicate or unresolved lineage: {identifier}")
        seen.add(identifier)
        if source.get("url"):
            public_https(source["url"])
        modes = sum(bool(source.get(mode)) for mode in ("asset_ref", "locator_only", "unavailable_reason"))
        if modes > 1 or not modes and not source.get("url"):
            raise ContractError("research_source_mode", "/options/source_inputs", identifier)
        rule_ids = [claim["id"] for claim in source.get("claims", [])]
        if len(rule_ids) != len(set(rule_ids)):
            raise ContractError("research_duplicate_claim", "/options/source_inputs", identifier)
    return options


def _discover(product_name, options, web, context):
    provider = options.get("provider_policy", {})
    endpoint = provider.get("search_endpoint")
    if not endpoint:
        return [], [], []
    maximum = provider.get("max_search_results", 10)
    followed_limit = provider.get("max_followed_hits", 4)
    mode = provider.get("search_kind", "bing_rss")
    model_tokens = [word for word in re.findall(r"\b[A-Za-z0-9_.-]+\b", product_name)
                    if any(c.isalpha() for c in word) and any(c.isdecimal() for c in word)]
    queries = dict.fromkeys([product_name, *model_tokens[:1], product_name + " CAD STEP 3D model"])
    hits, receipts = {}, []
    for query in queries:
        try:
            if mode == "catalog_html":
                page = web.search_catalog(endpoint, query, provider.get("search_query_parameter", "q"))
                corpus = Corpus.from_source(page)
                found = [{"url": urljoin(page.uri, href), "title": label[:256], "retrieved_from": page.uri}
                         for href, label in corpus.links]
            else:
                found, page = web.search(endpoint, query, maximum)
        except AcquisitionError as exc:
            context.diagnostic("search_unavailable", f"{query}: {exc}", retryable=web.enabled)
            receipts.append({"query": query, "status": "unavailable", "message": str(exc)})
            continue
        matched = {}
        for item in found:
            try:
                public_https(item["url"])
            except AcquisitionError:
                continue
            if item["url"] == page.uri or not _relevant(item, product_name, model_tokens):
                continue
            matched.setdefault(item["url"], item)
            if len(matched) >= maximum:
                break
        for item in matched.values():
            entry = hits.setdefault(item["url"], {**item, "queries": []})
            entry["queries"].append(query)
        receipts.append({"query": query, "status": "retrieved" if matched else "no_relevant_hits",
                         "url": page.uri, "body_sha256": page.digest, "observed_at": page.observed_at,
                         "hit_count": len(found), "relevant_count": len(matched)})
        if not matched:
            context.diagnostic("search_no_relevant_hits", query, retryable=True)

    known = {source.get("url") for source in options.get("source_inputs", [])}
    sources = []
    for item in hits.values():
        url = item["url"]
        if url in known or len(sources) >= followed_limit or public_https(url) not in web.hosts:
            continue
        sources.append({"id": "search-" + sha256(url.encode()).hexdigest()[:20], "url": url,
                        "title": item["title"] or "Public search result", "classification": "search_hit",
                        "independence_group": f"search-landing:{public_https(url)}"})
    return list(hits.values()), sources, receipts


def _relevant(hit, product_name, model_tokens):
    text = (hit.get("title", "") + " " + unquote(hit["url"])).casefold()
    words = {word for word in re.findall(r"[^\W_]+", product_name.casefold()) if len(word) > 2}
    if model_tokens:
        return any(re.search(rf"(?<![\w-]){re.escape(token.casefold())}(?![\w-])", text) for token in model_tokens)
    text_words = set(re.findall(r"[^\W_]+", text))
    return bool(words) and len(words & text_words) >= max(1, (2 * len(words) + 2) // 3)


def _acquire(source, web, context):
    if source.get("unavailable_reason"):
        raise AcquisitionError(source["unavailable_reason"])
    if source.get("locator_only"):
        return None, None
    if "asset_ref" in source:
        path = context.input_path(source["asset_ref"])
        configured = context.input_asset(source["asset_ref"])
        data = path.read_bytes()
        if sha256(data).hexdigest() != configured["sha256"]:
            raise AcquisitionError("Input asset changed while reading")
        media = source.get("media_type", configured["media_type"])
        return SourceBytes(data, media, source.get("encoding", "utf-8"), "local", source.get("url")), path
    return web.fetch(source["url"]), None


def _source_group(source, payload, sources, groups_by_digest):
    parents = source.get("derived_from", [])
    groups = {sources[parent]["independence_group"] for parent in parents}
    earlier = groups_by_digest.get(payload.digest) if payload else None
    if earlier:
        groups.add(earlier)
    if len(groups) > 1:
        raise ContractError("research_source_lineage", "/options/source_inputs", "digest and declared ancestry disagree")
    authority = next(iter(groups), None)
    default = f"sha256:{payload.digest}" if payload else f"locator:{source.get('url', source['id'])}"
    group = authority or source.get("independence_group") or default
    return group, [{"id": parent} for parent in parents], bool(authority and source.get("independence_group") not in (None, authority))


def _register(source, payload, path, context, group, parents, unavailable):
    uri = (payload.uri if payload else None) or source.get("url")
    if uri:
        locator = {"kind": "url_locator", "uri": uri}
        if source.get("fragment"):
            locator["fragment"] = source["fragment"]
    else:
        locator = {"kind": "legacy_note", "text": source.get("fragment", source["title"])}
    options = {
        "source_kind": "inference" if source["classification"] == "inference" else "document",
        "source_key": source.get("source_key", uri or source["id"]), "locator": locator,
        "source_revision": source.get("source_revision"), "independence_group": group,
        "derived_from": parents, "unavailable": unavailable, "observed_at": payload.observed_at if payload else None,
        "media_type": payload.media_type if payload else "application/octet-stream",
    }
    if payload is None or (path is None and not source.get("snapshot_basis")):
        return context.register_source(source["id"], **options)
    temporary = None
    try:
        with NamedTemporaryFile(dir=context.root, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(payload.content)
        return context.register_source(source["id"], path=temporary, **options)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _scope_key(scope):
    return tuple(clean(scope.get(field, "")).casefold() for field in ("part_number", "version", "conditions"))


def _matches_exact_model(corpus, model):
    identifiers = corpus.product_identifiers()
    if identifiers:
        return model.casefold() in {value.casefold() for value in identifiers}
    return corpus.includes_model(model)


def _claims(source, corpus, ref, group, target, context):
    results = []
    for rule in source.get("claims", []):
        scope = rule.get("scope", source.get("scope"))
        applicability = "unverified_scope"
        if scope and _matches_exact_model(corpus, scope["part_number"]) and corpus.includes_model(scope["version"]):
            applicability = "applicable" if target and _scope_key(scope) == _scope_key(target) else "different_scope"
        if applicability == "unverified_scope":
            context.diagnostic("claim_scope_unverified", f"{source['id']}/{rule['id']}", ref=ref)
        try:
            result = extract_claim(corpus, rule)
        except (ValueError, ContractError) as exc:
            context.diagnostic("claim_unresolved", f"{source['id']}/{rule['id']}: {exc}", ref=ref)
            continue
        results.append({"id": f"{source['id']}/{rule['id']}", "property": rule["property"], "scope": scope,
                        "source_ref": ref, "independence_group": group, "applicability": applicability,
                        "classification": source["classification"], **result})
    return results


def _assess(claims, required_properties, target, min_groups):
    relevant = defaultdict(list)
    for claim in claims:
        if claim["applicability"] == "applicable" and claim["classification"] not in {"inference", "search_hit"}:
            relevant[claim["property"]].append(claim)
    assessments, conflicts, unresolved = [], [], []
    for name in sorted(set(required_properties) | relevant.keys()):
        choices = defaultdict(list)
        for claim in relevant[name]:
            value = claim["normalized"]
            normalized = {**value, "value": clean(value["value"]).casefold()} if isinstance(value["value"], str) else value
            choices[json.dumps(normalized, sort_keys=True)].append(claim)
        ids = [claim["id"] for claim in relevant[name]]
        groups = sorted({claim["independence_group"] for claim in relevant[name]})
        if not choices:
            status = "unknown"
        elif len(choices) > 1:
            status = "conflicting"
            conflicts.append({"id": f"conflict-{name}", "property": name, "scope": target, "alternatives": [
                {"normalized": reports[0]["normalized"], "claim_ids": [claim["id"] for claim in reports]}
                for _, reports in sorted(choices.items())
            ]})
        else:
            status = "supported" if len(groups) >= min_groups else "single_lineage"
        assessments.append({"property": name, "status": status, "claim_ids": ids, "independence_groups": groups})
        if status != "supported" and name in required_properties:
            unresolved.append({"property": name, "reason": status})
    return assessments, conflicts, unresolved


def run(request: dict, context) -> None:
    """Populate and seal a research module result using the common module context."""
    options = _validate_options(request)
    product = options.get("product_name", request["objective"]["part_scope"])
    target = options.get("identity")
    web = WebProvider(request["policy"], options.get("provider_policy", {}).get("allowed_hosts", []))
    search_hits, discovered, receipts = _discover(product, options, web, context)
    declared = options.get("source_inputs")
    if declared is None:
        declared = [{"id": f"local-{index}", "classification": "other", "title": asset["relative_path"],
                     "asset_ref": asset["id"]} for index, asset in enumerate(request["input_assets"], 1)]

    sources, groups_by_digest = {}, {}
    all_claims, refs, cad = [], [], []
    for source in [*declared, *discovered]:
        payload, path, error = None, None, None
        try:
            payload, path = _acquire(source, web, context)
        except (AcquisitionError, OSError) as exc:
            error = str(exc)
        group, parents, adjusted = _source_group(source, payload, sources, groups_by_digest)
        ref = _register(source, payload, path, context, group, parents, error is not None)
        if error:
            context.diagnostic("source_unavailable", f"{source['id']}: {error}", ref=ref,
                               retryable=bool(source.get("url") and web.enabled and not source.get("unavailable_reason")))
        if adjusted:
            context.diagnostic("duplicate_source_lineage", f"{source['id']} shares a verified lineage: {group}", ref=ref)
        saved = payload is not None and (path is not None or bool(source.get("snapshot_basis")))
        details = {"id": source["id"], "source_ref": ref, "title": source["title"],
                   "classification": source["classification"], "independence_group": group,
                   "source_revision": source.get("source_revision"), "scope": source.get("scope"),
                   "derived_from": parents, "availability": "snapshot" if saved else "unavailable" if error else "locator_only",
                   "source_url": source.get("url"), "retrieval_error": error,
                   "snapshot_basis": source.get("snapshot_basis") if saved else None}
        sources[source["id"]] = details
        if source["classification"] == "cad_portal" and source.get("url"):
            cad.append({"url": source["url"], "kind": "cad_portal_locator", "format": None,
                        "source_ref": ref, "scope": source.get("scope"), "access": details["availability"],
                        "file_retrieved": False, "download_rights": "unverified"})
        if payload is None:
            continue
        groups_by_digest[payload.digest] = group
        details.update(scan_sha256=payload.digest, media_type=payload.media_type, byte_length=len(payload.content),
                       transport=payload.transport, resolved_url=payload.uri, observed_at=payload.observed_at)
        try:
            corpus = Corpus.from_source(payload)
        except (AcquisitionError, ContractError) as exc:
            context.diagnostic("source_text_unavailable", f"{source['id']}: {exc}", ref=ref)
            continue
        details["structured_products"] = corpus.products
        details["exact_target_token_present"] = bool(target and corpus.includes_model(target["part_number"]))
        requested_model = target["part_number"] if target else next((word for word in re.findall(r"\b[A-Za-z0-9_.-]+\b", product)
                    if any(c.isalpha() for c in word) and any(c.isdecimal() for c in word)), None)
        if requested_model and corpus.product_identifiers():
            details["structured_product_match"] = _matches_exact_model(corpus, requested_model)
            if not details["structured_product_match"]:
                context.diagnostic("catalogue_variant_mismatch", f"{source['id']}: selected page metadata does not match {requested_model}", ref=ref)
        extracted = _claims(source, corpus, ref, group, target, context)
        if extracted:
            refs.append(ref)
            all_claims.extend(extracted)
        cad.extend({**candidate, "source_ref": ref, "scope": source.get("scope") if (
                        requested_model and requested_model.casefold() in unquote(candidate["url"]).casefold()) else None,
                    "access": "discovered",
                    "file_retrieved": False, "download_rights": "unverified"}
                   for candidate in cad_links(corpus, payload.uri or source.get("url")))

    # Treat a search result as discovery metadata. Even a promising title gives no engineering claim.
    for hit in search_hits:
        discovered_cad = cad_links(Corpus("", links=[(hit["url"], hit["title"])]), hit["url"])
        cad.extend({**item, "scope": None, "access": "search_hit", "file_retrieved": False,
                    "download_rights": "unverified", "source_url": hit["retrieved_from"]} for item in discovered_cad)
    required = options.get("required_properties", [])
    min_groups = options.get("citation_requirements", {}).get("minimum_independence_groups", 1)
    assessments, conflicts, unresolved = _assess(all_claims, required, target, min_groups)
    if target is None:
        unresolved.append({"property": "product_identity", "reason": "part_number_and_version_require_verification"})
    for conflict in conflicts:
        context.diagnostic("conflicting_evidence", f"{conflict['property']} has incompatible applicable values")
    if not all_claims:
        unresolved.append({"property": "claims", "reason": "no_locatable_claims_extracted"})
    for row in sources.values():
        if row["availability"] == "unavailable":
            unresolved.append({"source_id": row["id"], "reason": "source_unavailable"})
    if receipts and not search_hits:
        unresolved.append({"property": "online_discovery", "reason": "no_relevant_hits"})

    library = {"kind": "research_evidence_library", "product_name": product, "target_scope": target,
               "sources": list(sources.values()), "claims": all_claims, "assessments": assessments,
               "conflicts": conflicts, "unresolved": unresolved}
    _check_schema("result", library)
    report = {"product_name": product, "target_scope": target, "questions": options.get("research_questions", []),
              "search_receipts": receipts, "search_hits": search_hits, "sources": list(sources.values()),
              "cad_locators": cad, "network_usage": {"requests": web.requests, "body_bytes": web.read_bytes},
              "unresolved": unresolved}
    evidence_ref = context.write_json("research-evidence.json", library)
    report_ref = context.write_json("research-sources.json", report)
    candidates = [context.write_json("research-cad-locators.json", {"locators": cad})] if cad else []
    checks = [
        {"metric": "locatable_claims", "status": "pass" if all_claims else "not_verified", "observed": len(all_claims)},
        {"metric": "applicable_conflicts_retained", "status": "pass", "observed": len(conflicts)},
    ]
    output = {"evidence_library_ref": evidence_ref, "sources_report_ref": report_ref, "claim_refs": refs,
              "unresolved_queries": unresolved, "candidate_refs": candidates}
    context.finish(output, status="partial" if unresolved or conflicts else "ok", checks=checks)
