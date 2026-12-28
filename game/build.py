"""Builds index.html from template.html and the Natural Earth map (public domain)."""
import json, math, pathlib, sys

here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import pangea
import usa
geo = json.loads((here.parent / "mapdata" / "countries.geojson").read_text())

CAPITALS = dict(x.split(":") for x in """
FJI:Suva|TZA:Dodoma|CAN:Ottawa|USA:Washington, D.C.|KAZ:Astana|UZB:Tashkent|PNG:Port Moresby|IDN:Jakarta|ARG:Buenos Aires|CHL:Santiago|COD:Kinshasa|SOM:Mogadishu|KEN:Nairobi|SDN:Khartoum|TCD:N'Djamena|HTI:Port-au-Prince|DOM:Santo Domingo|RUS:Moscow|BHS:Nassau|NOR:Oslo|TLS:Dili|ZAF:Pretoria|LSO:Maseru|MEX:Mexico City|URY:Montevideo|BRA:Brasília|BOL:Sucre|PER:Lima|COL:Bogotá|PAN:Panama City|CRI:San José|NIC:Managua|HND:Tegucigalpa|SLV:San Salvador|GTM:Guatemala City|BLZ:Belmopan|VEN:Caracas|GUY:Georgetown|SUR:Paramaribo|FRA:Paris|ECU:Quito|JAM:Kingston|CUB:Havana|ZWE:Harare|BWA:Gaborone|NAM:Windhoek|SEN:Dakar|MLI:Bamako|MRT:Nouakchott|BEN:Porto-Novo|NER:Niamey|NGA:Abuja|CMR:Yaoundé|TGO:Lomé|GHA:Accra|CIV:Yamoussoukro|GIN:Conakry|GNB:Bissau|LBR:Monrovia|SLE:Freetown|BFA:Ouagadougou|CAF:Bangui|COG:Brazzaville|GAB:Libreville|GNQ:Malabo|ZMB:Lusaka|MWI:Lilongwe|MOZ:Maputo|SWZ:Mbabane|AGO:Luanda|BDI:Gitega|LBN:Beirut|MDG:Antananarivo|GMB:Banjul|TUN:Tunis|DZA:Algiers|JOR:Amman|ARE:Abu Dhabi|QAT:Doha|KWT:Kuwait City|IRQ:Baghdad|OMN:Muscat|VUT:Port Vila|KHM:Phnom Penh|THA:Bangkok|LAO:Vientiane|MMR:Naypyidaw|VNM:Hanoi|PRK:Pyongyang|KOR:Seoul|MNG:Ulaanbaatar|IND:New Delhi|BGD:Dhaka|BTN:Thimphu|NPL:Kathmandu|PAK:Islamabad|AFG:Kabul|TJK:Dushanbe|KGZ:Bishkek|TKM:Ashgabat|IRN:Tehran|SYR:Damascus|ARM:Yerevan|SWE:Stockholm|BLR:Minsk|UKR:Kyiv|POL:Warsaw|AUT:Vienna|HUN:Budapest|MDA:Chișinău|ROU:Bucharest|LTU:Vilnius|LVA:Riga|EST:Tallinn|DEU:Berlin|BGR:Sofia|GRC:Athens|TUR:Ankara|ALB:Tirana|HRV:Zagreb|CHE:Bern|LUX:Luxembourg|BEL:Brussels|NLD:Amsterdam|PRT:Lisbon|ESP:Madrid|IRL:Dublin|SLB:Honiara|NZL:Wellington|AUS:Canberra|LKA:Sri Jayawardenepura Kotte|CHN:Beijing|TWN:Taipei|ITA:Rome|DNK:Copenhagen|GBR:London|ISL:Reykjavík|AZE:Baku|GEO:Tbilisi|PHL:Manila|MYS:Kuala Lumpur|BRN:Bandar Seri Begawan|SVN:Ljubljana|FIN:Helsinki|SVK:Bratislava|CZE:Prague|ERI:Asmara|JPN:Tokyo|PRY:Asunción|YEM:Sana'a|SAU:Riyadh|CYP:Nicosia|MAR:Rabat|EGY:Cairo|LBY:Tripoli|ETH:Addis Ababa|DJI:Djibouti|UGA:Kampala|RWA:Kigali|BIH:Sarajevo|MKD:Skopje|SRB:Belgrade|MNE:Podgorica|KOS:Pristina|TTO:Port of Spain|SSD:Juba|SDS:Juba
""".strip().split("|"))

NAMES = {"USA": "United States", "RUS": "Russia", "COD": "DR Congo", "COG": "Republic of the Congo",
         "DOM": "Dominican Republic", "CAF": "Central African Republic", "GNQ": "Equatorial Guinea",
         "BIH": "Bosnia and Herzegovina", "SWZ": "Eswatini", "SDS": "South Sudan", "PSX": "Palestine",
         "BRN": "Brunei", "LAO": "Laos", "CZE": "Czechia", "CIV": "Ivory Coast"}
# Territories and disputed areas: drawn on the map, but not part of the game.
SCENERY = {"PRI", "GRL", "FLK", "NCL", "ATF", "SAH", "CYN", "SOL"}
# Water crossings, so every island can be reached.
SEA = """GBR-FRA GBR-IRL GBR-ISL GBR-NOR ISL-NOR DNK-SWE DNK-NOR ITA-ALB ITA-GRC
CUB-USA CUB-MEX CUB-BHS CUB-JAM CUB-HTI BHS-USA TTO-VEN TTO-DOM ZAF-LSO
MDG-MOZ
JPN-KOR JPN-CHN TWN-CHN TWN-PHL PHL-MYS PHL-IDN LKA-IND CYP-TUR CYP-LBN QAT-SAU
AUS-PNG AUS-NZL PNG-SLB SLB-VUT VUT-FJI FJI-NZL""".split()

countries, points = {}, {}
for f in geo["features"]:
    p = f["properties"]
    cid = p["ADM0_A3"]
    if cid == "ATA":
        continue
    g = f["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    rings = [[[round(x, 2), round(y, 2)] for x, y in poly[0]] for poly in polys]
    for r in rings:
        for x, y in r:
            points.setdefault((x, y), set()).add(cid)
    iso = p["ISO_A2_EH"]
    countries[cid] = {
        "name": NAMES.get(cid, p["NAME_LONG"]), "cap": CAPITALS.get(cid, ""),
        "iso": iso if len(iso) == 2 and iso.isalpha() else "",
        "cont": p["CONTINENT"], "at": [round(p["LABEL_X"], 2), round(p["LABEL_Y"], 2)],
        "rings": rings, "play": cid not in SCENERY, "near": set()}

# The Solar System level: round "countries" joined by flight paths. Not to scale.
# id, name, x, y, radius, color, fact (no fact = scenery, like the Sun)
SPACE = [
    ("sun", "Sun", -5, 0, 10, "#ffcc33", ""),
    ("mercury", "Mercury", 10, 0, 2.2, "#a9a29a", "The smallest planet, and the closest to the Sun."),
    ("venus", "Venus", 18, 10, 3, "#e8c178", "The hottest planet of all."),
    ("earth", "Earth", 26, -3, 3.2, "#2f7fd6", "Home! The only planet we know has life."),
    ("moon", "Moon", 27, -16, 1.8, "#cfd2d6", "People have walked here."),
    ("mars", "Mars", 36, 8, 2.6, "#d1603a", "The Red Planet. It has a giant volcano."),
    ("ceres", "Ceres", 43, -9, 1.6, "#8d8a86", "A dwarf planet in the asteroid belt."),
    ("jupiter", "Jupiter", 55, 3, 7.5, "#d9a577", "The biggest planet. Its red spot is a huge storm."),
    ("io", "Io", 49, 21, 1.8, "#e6d24a", "A moon covered in active volcanoes."),
    ("europa", "Europa", 60, 21, 1.8, "#e9e1cf", "Scientists think an ocean hides under its ice."),
    ("ganymede", "Ganymede", 55, -17, 2.1, "#9c9488", "The largest moon. It is bigger than Mercury."),
    ("saturn", "Saturn", 71, -5, 5.5, "#e3c98a", "Its rings are made mostly of ice and rock."),
    ("titan", "Titan", 72, 15, 2, "#d89b3c", "A moon with lakes of liquid methane."),
    ("uranus", "Uranus", 83, 5, 4.3, "#8fdbe0", "It spins tipped over on its side."),
    ("neptune", "Neptune", 92, -10, 4.2, "#4466d8", "It has some of the fastest winds of any planet."),
    ("pluto", "Pluto", 98, 11, 1.5, "#c9b29b", "A dwarf planet with a heart-shaped patch of ice."),
    ("haumea", "Haumea", 103, -14, 1.6, "#dfe6ee", "A dwarf planet shaped like an egg. It spins very fast."),
    ("makemake", "Makemake", 108, -1, 1.5, "#b86a4b", "A reddish dwarf planet, named for a god from Easter Island."),
    ("eris", "Eris", 111, 13, 1.6, "#f2f2f2", "A faraway dwarf planet, about the same size as Pluto."),
]
for cid, name, x, y, r, color, fact in SPACE:
    wide, tall = (1.35, .8) if cid == "haumea" else (1, 1)
    ring = [[round(x + wide*r*math.cos(i*math.pi/20), 2), round(y + tall*r*math.sin(i*math.pi/20), 2)] for i in range(40)]
    countries[cid] = {"name": name, "cap": "", "iso": "", "cont": "Solar System", "rings": [ring],
        "at": [x, y if cid == "sun" else round(y - r - 1.6, 2)], "mid": [x, y], "r": r, "color": color,
        "fact": fact, "play": bool(fact), "near": set()}

def link(a, b):
    countries[a]["near"].add(b)
    countries[b]["near"].add(a)

for ids in points.values():
    for a in ids:
        for b in ids:
            if a != b:
                link(a, b)
for pair in SEA:
    link(*pair.split("-"))
for pair in """mercury-venus venus-earth venus-mars earth-moon earth-mars moon-mars mars-ceres mars-jupiter ceres-jupiter
ceres-ganymede jupiter-io jupiter-europa jupiter-ganymede jupiter-saturn ganymede-saturn europa-titan saturn-titan
saturn-uranus titan-uranus uranus-neptune uranus-pluto neptune-pluto neptune-haumea pluto-makemake haumea-makemake makemake-eris pluto-eris""".split():
    link(*pair.split("-"))

pieces, joins, PANGEA_BOX = pangea.build(geo)
countries.update(pieces)
for pair in joins:
    link(*pair)

states, borders = usa.build(here.parent / "mapdata" / "states.geojson")
countries.update(states)
for pair in borders:
    link(*pair)

# Every continent must be fully connected, or a level could not be finished.
for cont in ["South America", "Africa", "Europe", "North America", "Asia", "Oceania", "Solar System", "Pangea", "USA"]:
    ids = {i for i, c in countries.items() if c["cont"] == cont and c["play"]}
    seen, todo = set(), [min(ids)]
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            todo += [n for n in countries[i]["near"] if n in ids]
    print(cont, len(ids), "unreachable:", sorted(ids - seen))

for c in countries.values():
    c["near"] = sorted(c["near"])
data = json.dumps(countries, ensure_ascii=False, separators=(",", ":"))
html = (here / "template.html").read_text().replace("__DATA__", data).replace("__PANGEA_BOX__", json.dumps(PANGEA_BOX))
(here.parent / "docs").mkdir(exist_ok=True)
(here.parent / "docs" / "index.html").write_text(html)
print("index.html", len(html.encode()) // 1024, "KB")
