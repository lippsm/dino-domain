"""An approximate Pangea: today's countries slid and turned back together. A picture, not a scientific model."""
import math

def flat(center, pt):                       # azimuthal equidistant projection, in degrees
    lon0, lat0, lon, lat = map(math.radians, (*center, *pt))
    d = lon - lon0
    c = math.acos(max(-1, min(1, math.sin(lat0)*math.sin(lat) + math.cos(lat0)*math.cos(lat)*math.cos(d))))
    k = math.degrees(c / math.sin(c)) if c > 1e-9 else math.degrees(1)
    return (k*math.cos(lat)*math.sin(d), k*(math.cos(lat0)*math.sin(lat) - math.sin(lat0)*math.cos(lat)*math.cos(d)))

def mover(center, a, b, to_a, to_b):        # slide and turn a piece so points a, b land near to_a, to_b
    p, q = flat(center, a), flat(center, b)
    turn = math.atan2(to_b[1]-to_a[1], to_b[0]-to_a[0]) - math.atan2(q[1]-p[1], q[0]-p[0])
    mid, to = [(p[i]+q[i])/2 for i in (0, 1)], [(to_a[i]+to_b[i])/2 for i in (0, 1)]
    def move(pt):
        x, y = flat(center, pt)
        x, y = x-mid[0], y-mid[1]
        return (to[0] + x*math.cos(turn) - y*math.sin(turn), to[1] + x*math.sin(turn) + y*math.cos(turn))
    return move

AFR = lambda pt: flat((15, 0), pt)
north_america = mover((-95, 45), (-75.5, 35.2), (-63, 45), AFR((-18, 21)), AFR((-11, 33)))
eurasia = mover((50, 50), (-9, 40), (30, 60), AFR((-8, 39)), AFR((22, 61)))
south_america = mover((-60, -18), (-35, -6), (-48, -28), AFR((8, 3)), AFR((11, -18)))
arabia = mover((45, 25), (43, 13), (35, 28), AFR((42, 11.5)), AFR((34, 27.5)))
madagascar = mover((47, -19), (49, -12), (45, -25), AFR((43, -4)), AFR((39, -18)))
india = mover((78, 22), (72, 21), (77, 8), AFR((53, -3)), AFR((46, -19)))
antarctica = mover((0, -90), (0, -70), (40, -69), AFR((21, -40)), AFR((42, -27)))
australia = mover((134, -26), (115, -34), (141, -38), antarctica((108, -66)), antarctica((142, -67)))

# id: (name, mover, members, fact)
PIECES = {
    "canada": ("Canada", north_america, "CAN", "Much of this land was warm back then, with no ice."),
    "usa": ("United States", north_america, "USA", "Home of Coelophysis, a quick little hunter."),
    "mexico": ("Mexico", north_america, "MEX GTM BLZ HND SLV NIC CRI PAN CUB HTI DOM", "Part of it was still under the sea."),
    "greenland": ("Greenland", north_america, "GRL", "Plateosaurus roamed here. No ice sheet yet!"),
    "europe": ("Europe", eurasia, "PRT ESP FRA GBR IRL ISL NOR SWE FIN DNK NLD BEL LUX DEU CHE AUT ITA POL CZE SVK HUN SVN HRV BIH SRB MNE KOS ALB MKD GRC BGR ROU MDA UKR BLR LTU LVA EST", "Home of Plateosaurus, a long-necked plant eater."),
    "russia": ("Russia", eurasia, "RUS", "The far north was cooler than the middle of Pangea."),
    "middle": ("Central Asia", eurasia, "KAZ UZB TKM KGZ TJK AFG IRN TUR GEO ARM AZE", "Far from the ocean, much of Pangea was very dry."),
    "china": ("China", eurasia, "CHN MNG PRK KOR", "Home of Lufengosaurus."),
    "seasia": ("Southeast Asia", eurasia, "VNM LAO THA KHM MMR", "Isanosaurus, an early long-neck, was found here."),
    "brazil": ("Brazil", south_america, "BRA COL VEN GUY SUR ECU PER BOL FRA", "Home of Staurikosaurus, one of the first dinosaurs."),
    "argentina": ("Argentina", south_america, "ARG CHL URY PRY", "Home of Herrerasaurus, one of the first dinosaurs."),
    "nafrica": ("North Africa", AFR, "MAR SAH DZA TUN LBY EGY MRT MLI NER TCD SDN SEN GMB GNB", "The middle of Pangea had huge deserts."),
    "cafrica": ("Central Africa", AFR, "GIN SLE LBR CIV GHA TGO BEN NGA BFA CMR CAF SDS ETH ERI DJI SOM SOL KEN UGA RWA BDI COD COG GAB GNQ TZA", "Africa was right in the middle of Pangea."),
    "safrica": ("Southern Africa", AFR, "ZAF NAM BWA ZWE MOZ ZMB AGO MWI LSO SWZ", "Home of Massospondylus."),
    "arabia": ("Arabia", arabia, "SAU YEM OMN ARE QAT KWT IRQ JOR SYR LBN ISR PSX", "The Red Sea had not opened yet."),
    "madagascar": ("Madagascar", madagascar, "MDG", "It was tucked between Africa and India."),
    "india": ("India", india, "IND PAK NPL BTN BGD LKA", "Home of Barapasaurus, an early giant."),
    "antarctica": ("Antarctica", antarctica, "ATA", "Cryolophosaurus lived here. It had a crest on its head!"),
    "australia": ("Australia", australia, "AUS PNG", "It was joined to Antarctica."),
}
JOINED = """canada-usa usa-mexico canada-greenland greenland-europe canada-europe usa-europe usa-nafrica mexico-brazil mexico-nafrica
europe-nafrica europe-russia europe-middle russia-middle russia-china middle-china china-seasia middle-arabia
nafrica-cafrica nafrica-arabia cafrica-arabia cafrica-safrica nafrica-brazil cafrica-brazil safrica-brazil safrica-argentina
brazil-argentina cafrica-madagascar safrica-madagascar madagascar-india cafrica-india india-antarctica india-australia
safrica-antarctica argentina-antarctica antarctica-australia madagascar-antarctica""".split()

# which parts of far-flung countries to keep: (west, east, south, north)
KEEP = {"USA": (-130, -60, 24, 50), "FRA": (-6, 10, 41, 52), "NOR": (0, 32, 57, 72)}
FRENCH_GUIANA = (-55, -51, 2, 6)

def area(r):
    return abs(sum(r[i-1][0]*r[i][1] - r[i][0]*r[i-1][1] for i in range(len(r))))/2

def centroid(r):
    a = sum(r[i-1][0]*r[i][1] - r[i][0]*r[i-1][1] for i in range(len(r)))
    return [sum((r[i-1][k]+r[i][k])*(r[i-1][0]*r[i][1] - r[i][0]*r[i-1][1]) for i in range(len(r)))/(3*a) for k in (0, 1)]

def build(geo):
    shapes = {}
    for f in geo["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        shapes[f["properties"]["ADM0_A3"]] = [p[0] for p in polys]
    out = {}
    for pid, (name, move, members, fact) in PIECES.items():
        rings = []
        for m in members.split():
            for ring in shapes[m]:
                cx, cy = sum(x for x, _ in ring)/len(ring), sum(y for _, y in ring)/len(ring)
                box = FRENCH_GUIANA if (m == "FRA" and pid == "brazil") else KEEP.get(m)
                if box and not (box[0] <= cx <= box[1] and box[2] <= cy <= box[3]):
                    continue
                if m == "ATA":                  # drop the seam along the map edge
                    ring = [(x, y) for x, y in ring if y > -89.9 and abs(x) < 179.9]
                if area(ring) > 4:              # tiny islands only add clutter
                    rings.append([[round(v, 2) for v in move(pt)] for pt in ring])
        at = [round(v, 2) for v in centroid(max(rings, key=area))]
        out["p_" + pid] = {"name": name, "cap": "", "iso": "", "cont": "Pangea", "rings": rings, "at": at,
                           "fact": fact, "play": True, "near": set()}
    xs = [x for c in out.values() for r in c["rings"] for x, _ in r]
    ys = [y for c in out.values() for r in c["rings"] for _, y in r]
    pairs = [["p_" + i for i in pair.split("-")] for pair in JOINED]
    return out, pairs, [round(min(xs)), round(max(xs)), round(min(ys)), round(max(ys))]
