import gzip
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parent
HU_URL = "https://epgshare01.online/epgshare01/epg_ripper_HU1.xml.gz"

def download(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read()

print("Magyar EPG letöltése...")
raw = download(HU_URL)
hu_xml = gzip.decompress(raw)
hu_root = ET.fromstring(hu_xml)

print("Cell FM EPG beolvasása...")
cell_root = ET.parse(BASE / "cell-fm.xml").getroot()

channels = {
    ch.get("id") for ch in hu_root.findall("channel")
}

if "cell-fm" in channels:
    raise RuntimeError("A magyar EPG már tartalmazza a cell-fm csatornát.")

cell_channels = cell_root.findall("channel")
cell_programmes = cell_root.findall("programme")

if not any(ch.get("id") == "cell-fm" for ch in cell_channels):
    raise RuntimeError("A Cell FM csatorna hiányzik a saját XMLTV-ből.")

if not cell_programmes:
    raise RuntimeError("A Cell FM XMLTV nem tartalmaz műsorbejegyzést.")

for channel in cell_channels:
    hu_root.append(channel)

for programme in cell_programmes:
    if programme.get("channel") != "cell-fm":
        raise RuntimeError("Nem várt csatornaazonosító a Cell FM EPG-ben.")
    hu_root.append(programme)

ET.indent(hu_root, space="  ")

out = BASE / "merged.xml"
ET.ElementTree(hu_root).write(
    out, encoding="utf-8", xml_declaration=True
)

check = ET.parse(out).getroot()
print("Összefűzött XMLTV elkészült:", out)
print("Magyar csatornák:", len(hu_root.findall("channel")) - len(cell_channels))
print("Cell FM csatornák:", sum(
    ch.get("id") == "cell-fm" for ch in check.findall("channel")
))
print("Összes műsorbejegyzés:", len(check.findall("programme")))
print("Cell FM műsorbejegyzések:", sum(
    p.get("channel") == "cell-fm"
    for p in check.findall("programme")
))
