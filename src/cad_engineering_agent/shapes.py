"""Planar geometry and analytic moments for editable section features."""
import math


def edges(points):
    return zip(points, (*points[1:], points[0]))


def polygon_area(points):
    return math.fsum(ax*by-bx*ay for (ax, ay), (bx, by) in edges(points))/2


def _cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def check_polygon(points):
    if len(set(map(tuple, points))) != len(points):
        raise ValueError("Polygon vertices must be distinct")
    segments = list(edges(points))
    for i, (a, b) in enumerate(segments):
        for j in range(i+2, len(segments)):
            if i == 0 and j == len(segments)-1:
                continue
            c, d = segments[j]
            overlap = all(max(min(a[k], b[k]), min(c[k], d[k])) <=
                          min(max(a[k], b[k]), max(c[k], d[k])) for k in (0, 1))
            if overlap and _cross(a,b,c)*_cross(a,b,d) <= 0 and _cross(c,d,a)*_cross(c,d,b) <= 0:
                raise ValueError("Polygon boundary self-intersects")
    area = polygon_area(points)
    if not math.isfinite(area) or not area:
        raise ValueError("Polygon area must be finite and nonzero")
    if any(abs(min(values)+max(values)) > 1e-7 for values in zip(*points)):
        raise ValueError("Polygon bounding box must be centered on local XY")
    return points if area > 0 else list(reversed(points))


def segment_distance(point, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length_squared = dx*dx+dy*dy
    if not length_squared:
        return math.dist(point, a)
    along = max(0, min(1, ((point[0]-a[0])*dx+(point[1]-a[1])*dy)/length_squared))
    return math.hypot(point[0]-a[0]-along*dx, point[1]-a[1]-along*dy)


def clearance(profile, point):
    x, y = point
    if profile["kind"] == "circle":
        return profile["diameter"]/2 - math.hypot(x, y)
    if profile["kind"] == "rectangle":
        return min(profile["width"]/2-abs(x), profile["depth"]/2-abs(y))
    segments = list(edges(profile["vertices"]))
    inside = sum((ay > y) != (by > y) and x < ax + (y-ay)*(bx-ax)/(by-ay)
                 for (ax, ay), (bx, by) in segments) % 2
    distance = min(segment_distance(point, a, b) for a, b in segments)
    return distance if inside else -distance


def profile_moments(profile):
    """Return area and the unnormalized first moments along local X and Y."""
    if profile["kind"] == "circle":
        radius = profile["diameter"]/2
        return math.pi*(radius*radius), 0, 0
    if profile["kind"] == "rectangle":
        return profile["width"]*profile["depth"], 0, 0
    points = profile["vertices"]
    cross_product = [(a, b, a[0]*b[1]-b[0]*a[1]) for a, b in edges(points)]
    return (polygon_area(points), *(math.fsum((a[axis]+b[axis])*term/6 for a,b,term in cross_product)
                                    for axis in (0, 1)))


def intervals(part):
    level = 0.0
    for section in part.get("axial_features", [part]):
        yield level, section
        level += section["height"]


def moments(part):
    if "edge_finish" in part:
        return finish_moments(part)
    volume, mx, my, mz = [], [], [], []
    for z, band in intervals(part):
        height = band["height"]
        outer, x, y = profile_moments(band["profile"])
        mass = outer*height
        volume.append(mass)
        mx.append(x*height)
        my.append(y*height)
        mz.append(mass*(z+height/2))
        for hole in band["holes"]:
            r1, r2 = hole["diameter"]/2, hole.get("end_diameter", hole["diameter"])/2
            terms = r1*r1 + r1*r2 + r2*r2
            removed = math.pi*terms/3 * height
            volume.append(-removed)
            mx.append(-removed*hole["center"][0])
            my.append(-removed*hole["center"][1])
            if terms:
                z_fraction = (r1*r1 + 2*r1*r2 + 3*r2*r2)/(4*terms)
                mz.append(-removed*(z+height*z_fraction))
    return tuple(math.fsum(values) for values in (volume, mx, my, mz))


def finish_moments(part):
    finish = part["edge_finish"]
    size = finish["size"]
    radius = part["profile"]["diameter"]/2
    inner = radius-size
    base = part["height"]-size
    if finish["kind"] == "chamfer":
        integral = size*(radius**2+radius*inner+inner**2)/3
        moment = size**2*(radius**2+2*radius*inner+3*inner**2)/12
    else:
        integral = inner**2*size + math.pi*inner*size**2/2 + 2*size**3/3
        moment = inner**2*size**2/2 + 2*inner*size**3/3 + size**4/4
    volume = math.pi*(radius**2*base + integral)
    axial = math.pi*(radius**2*base**2/2 + integral*base + moment)
    if finish["end"] == "lower":
        axial = volume*part["height"]-axial
    return volume, 0, 0, axial


def intents(bands):
    """Describe the boundary geometry and common-axis holes of the section stack."""
    tracks = {}
    for index, band in enumerate(bands):
        for hole in band["holes"]:
            tracks.setdefault(tuple(hole["center"]), []).append((index, hole))
    results = []
    for center, spans in sorted(tracks.items()):
        indices = [index for index, _ in spans]
        if indices != list(range(indices[0], indices[-1]+1)):
            raise ValueError("A hole axis has disconnected voids")
        enters_bottom = indices[0] == 0
        enters_top = indices[-1] == len(bands)-1
        if not (enters_bottom or enters_top):
            raise ValueError("Enclosed voids require separate connectivity evidence")
        diameters = {(hole["diameter"], hole.get("end_diameter", hole["diameter"])) for _,hole in spans}
        if any(start != end for start,end in diameters):
            kind = "countersink"
        elif len(diameters) > 1:
            kind = "stepped_hole"
        else:
            kind = "through_hole" if enters_bottom and enters_top else "blind_hole"
        results.append({"kind": kind, "center": list(center),
                        "entries": [side for side, active in (("lower", enters_bottom), ("upper", enters_top)) if active],
                        "sections": [bands[index]["id"] for index in indices]})
    for index, band in enumerate(bands[1:], start=1):
        previous = bands[index-1]["profile"]
        profile = band["profile"]
        if previous != profile:
            smaller = profile_moments(profile)[0] < profile_moments(previous)[0]
            groove = smaller and index+1 < len(bands) and bands[index+1]["profile"] == previous
            results.append({"kind": "annular_groove" if groove else "outer_step", "sections": [band["id"]]})
    return results
