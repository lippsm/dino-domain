"""The 50 states, with Alaska and Hawaii moved into the bottom-left corner."""
import json

CAPITALS = dict(x.split(":") for x in """
AL:Montgomery|AK:Juneau|AZ:Phoenix|AR:Little Rock|CA:Sacramento|CO:Denver|CT:Hartford|DE:Dover|FL:Tallahassee|GA:Atlanta|HI:Honolulu|ID:Boise|IL:Springfield|IN:Indianapolis|IA:Des Moines|KS:Topeka|KY:Frankfort|LA:Baton Rouge|ME:Augusta|MD:Annapolis|MA:Boston|MI:Lansing|MN:Saint Paul|MS:Jackson|MO:Jefferson City|MT:Helena|NE:Lincoln|NV:Carson City|NH:Concord|NJ:Trenton|NM:Santa Fe|NY:Albany|NC:Raleigh|ND:Bismarck|OH:Columbus|OK:Oklahoma City|OR:Salem|PA:Harrisburg|RI:Providence|SC:Columbia|SD:Pierre|TN:Nashville|TX:Austin|UT:Salt Lake City|VT:Montpelier|VA:Richmond|WA:Olympia|WV:Charleston|WI:Madison|WY:Cheyenne
""".strip().split("|"))

# (middle of the real place, where to draw it, size)
INSETS = {"AK": ((-152, 64), (-119, 25.5), .34), "HI": ((-157.5, 20.5), (-107.5, 23.5), 1.3)}

def build(path):
    out, points = {}, {}
    for f in json.loads(path.read_text())["features"]:
        p, g = f["properties"], f["geometry"]
        code = p["postal"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        rings = []
        for poly in polys:
            ring = poly[0]
            if code == "AK" and ring[0][0] > 0:          # far islands on the other side of the map
                continue
            for x, y in ring:
                points.setdefault((round(x, 2), round(y, 2)), set()).add("us_" + code)
            if code in INSETS:
                (mx, my), (tx, ty), k = INSETS[code]
                ring = [(tx + (x-mx)*k*(.6 if code == "AK" else 1), ty + (y-my)*k) for x, y in ring]
            rings.append([[round(x, 2), round(y, 2)] for x, y in ring])
        biggest = max(rings, key=len)
        at = [p["longitude"], p["latitude"]] if code not in INSETS else [
            round(sum(x for x, _ in biggest)/len(biggest), 2), round(sum(y for _, y in biggest)/len(biggest), 2)]
        out["us_" + code] = {"name": p["name"], "cap": CAPITALS.get(code, ""), "iso": "", "cont": "USA",
                             "rings": rings, "at": [round(v, 2) for v in at], "play": code in CAPITALS, "near": set()}
    pairs = [[a, b] for ids in points.values() for a in ids for b in ids if a < b]
    pairs += [["us_AK", "us_WA"], ["us_HI", "us_CA"]]
    return out, pairs
