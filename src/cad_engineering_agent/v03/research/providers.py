"""Read declared local assets and bounded public HTTPS metadata."""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import ipaddress
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree


class AcquisitionError(ValueError):
    """The selected provider could not supply an approved source."""


@dataclass(frozen=True)
class SourceBytes:
    content: bytes
    media_type: str
    encoding: str
    transport: str
    uri: str | None = None
    observed_at: str | None = None

    @property
    def digest(self):
        return sha256(self.content).hexdigest()


_TEXT_TYPES = {"text/html", "text/plain", "text/csv", "application/json", "application/xhtml+xml"}
_FEED_TYPES = {"application/rss+xml", "application/xml", "text/xml"}


def public_https(url):
    """Validate an HTTPS locator without following it or trusting subdomain suffixes."""
    if not isinstance(url, str) or any(character.isspace() or character == "\\" for character in url):
        raise AcquisitionError("Use an unambiguous public HTTPS URL")
    try:
        parts = urlsplit(url)
        valid = parts.scheme == "https" and parts.hostname and parts.port in (None, 443)
    except ValueError as exc:
        raise AcquisitionError("Use an unambiguous public HTTPS URL") from exc
    if not valid or parts.username or parts.password or "@" in parts.netloc:
        raise AcquisitionError("Use a public HTTPS URL with no credentials and default port")
    hostname = parts.hostname.rstrip(".").lower()
    try:
        ipaddress.ip_address(hostname)
    except ValueError:
        if "." in hostname and not hostname.endswith((".local", ".internal", ".localhost", ".test")):
            return hostname
    raise AcquisitionError("Use a public DNS hostname for the online provider")


class _BoundedRedirect(HTTPRedirectHandler):
    def __init__(self, budget):
        self.budget = budget

    def redirect_request(self, request, fp, code, message, headers, newurl):
        redirected = super().redirect_request(request, fp, code, message, headers, newurl)
        if redirected is not None:
            self.budget.authorize(redirected.full_url)
            request.timeout = min(request.timeout, self.budget._remaining_seconds())
        return redirected


class WebProvider:
    """Request count includes redirects. Time and accepted response bytes are cumulative."""

    def __init__(self, policy, allowed_hosts):
        self.enabled = policy["network_allowed"]
        budgets = policy.get("budgets", {})
        self.max_requests = budgets.get("max_requests", 6)
        self.max_bytes = budgets.get("max_bytes", 4_000_000)
        self.timeout = budgets.get("timeout_seconds", 20)
        self.hosts = {host.lower().rstrip(".") for host in allowed_hosts}
        self.requests = 0
        self.read_bytes = 0
        self.deadline = None
        self.opener = build_opener(_BoundedRedirect(self)) if self.enabled else None

    def _remaining_seconds(self):
        seconds = self.deadline - monotonic()
        if seconds <= 0:
            raise AcquisitionError("Online time budget exhausted")
        return seconds

    def authorize(self, url):
        if not self.enabled:
            raise AcquisitionError("Network access is disabled for this module request")
        if public_https(url) not in self.hosts:
            raise AcquisitionError("Host is outside the request's explicit allowlist")
        if self.deadline is None:
            self.deadline = monotonic() + self.timeout
        self._remaining_seconds()
        if self.requests >= self.max_requests or self.read_bytes >= self.max_bytes:
            raise AcquisitionError("Online request or byte budget exhausted")
        self.requests += 1

    def fetch(self, uri, media_types=_TEXT_TYPES):
        self.authorize(uri)
        request = Request(uri, headers={
            "User-Agent": "CAD-Engineering-Agent/0.3 public metadata",
            "Accept": ", ".join(sorted(media_types)),
            "Accept-Encoding": "identity",
        })
        try:
            with self.opener.open(request, timeout=self._remaining_seconds()) as response:
                final_uri = response.geturl()
                if public_https(final_uri) not in self.hosts:
                    raise AcquisitionError("Final URL is outside the request's explicit allowlist")
                media_type = response.headers.get_content_type()
                if media_type not in media_types:
                    raise AcquisitionError(f"Unsupported online content type {media_type}; retain its locator")
                if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                    raise AcquisitionError("Encoded responses are outside the bounded text provider")
                budget = self.max_bytes - self.read_bytes
                advertised = response.headers.get("Content-Length", "")
                content_length = int(advertised) if advertised.isascii() and advertised.isdecimal() and len(advertised) <= 20 else None
                if content_length is not None and content_length > budget:
                    raise AcquisitionError("Response exceeds remaining byte budget")
                chunks = []
                while budget:
                    self._remaining_seconds()
                    chunk = response.read1(min(budget, 65536))
                    if not chunk:
                        break
                    chunks.append(chunk)
                    budget -= len(chunk)
                    self.read_bytes += len(chunk)
                received = sum(map(len, chunks))
                if budget == 0 and content_length != received:
                    raise AcquisitionError("Response reached the byte budget before a complete body could be verified")
                if content_length is not None and content_length != received:
                    raise AcquisitionError("Response ended before its declared body length")
                self._remaining_seconds()
                now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
                return SourceBytes(b"".join(chunks), media_type, response.headers.get_content_charset() or "utf-8",
                                   "https", final_uri, now)
        except HTTPError as exc:
            exc.close()
            raise AcquisitionError(f"HTTP {exc.code}") from exc
        except (TimeoutError, URLError, OSError) as exc:
            raise AcquisitionError(f"HTTPS retrieval failed: {exc}") from exc

    @staticmethod
    def _query_url(endpoint, parameters):
        parts = urlsplit(endpoint)
        if f"{parts.scheme}://{parts.netloc}{parts.path}" != endpoint:
            raise AcquisitionError("Search endpoint must omit query and fragment")
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(parameters), ""))

    def search_catalog(self, endpoint, query, query_parameter):
        return self.fetch(self._query_url(endpoint, {query_parameter: query}), {"text/html", "application/xhtml+xml"})

    def search(self, endpoint, query, max_results):
        """Search a caller-approved Bing-compatible RSS endpoint for public locators."""
        uri = self._query_url(endpoint, {"format": "rss", "q": query})
        page = self.fetch(uri, _FEED_TYPES)
        if b"<!DOCTYPE" in page.content.upper() or b"<!ENTITY" in page.content.upper():
            raise AcquisitionError("Search feed contains unsupported markup")
        try:
            root = ElementTree.fromstring(page.content)
        except ElementTree.ParseError as exc:
            raise AcquisitionError("Search endpoint did not return a valid RSS feed") from exc
        if root.tag != "rss":
            raise AcquisitionError("Search endpoint did not return an RSS feed")
        hits = []
        for item in root.findall("./channel/item")[:max_results]:
            link = (item.findtext("link") or "").strip()
            try:
                public_https(link)
            except AcquisitionError:
                continue
            hits.append({"url": link, "title": (item.findtext("title") or "")[:256],
                         "query": query, "retrieved_from": page.uri})
        return hits, page
