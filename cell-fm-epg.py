import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

API = "https://sendfm.com/api/zender/cell-fm/nu"
OUT = Path(__file__).with_name("cell-fm.xml")

req = urllib.request.Request(
    API,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    data = json.loads(response.read().decode("utf-8"))

if not data.get("online") or not data.get("title"):
    raise RuntimeError("A Cell FM aktuális műsoradata nem érhető el.")

now = datetime.now(timezone.utc)
elapsed = max(0, int(data.get("elapsed") or 0))
duration = max(60, int(data.get("duration") or 240))

start = now - timedelta(seconds=elapsed)
stop = start + timedelta(seconds=duration)

def xmltime(value):
    return value.strftime("%Y%m%d%H%M%S +0000")

root = ET.Element("tv", {
    "source-info-name": "Cell FM",
    "generator-info-name": "Cell FM XMLTV updater"
})

channel = ET.SubElement(root, "channel", {"id": "cell-fm"})
ET.SubElement(channel, "display-name").text = "Cell FM"
ET.SubElement(channel, "icon", {
    "src": data.get("art") or
    "https://sendfm.com/luister/cell-fm"
})

programme = ET.SubElement(root, "programme", {
    "start": xmltime(start),
    "stop": xmltime(stop),
    "channel": "cell-fm"
})

ET.SubElement(programme, "title", {
    "lang": "hu"
}).text = data["title"]

if data.get("artist"):
    ET.SubElement(programme, "sub-title", {
        "lang": "hu"
    }).text = data["artist"]

ET.indent(root, space="  ")
ET.ElementTree(root).write(
    OUT,
    encoding="utf-8",
    xml_declaration=True
)

print("Cell FM XMLTV frissítve:", OUT)
print("Előadó:", data.get("artist", ""))
print("Műsorszám:", data["title"])
print("Kezdés:", xmltime(start))
print("Vége:", xmltime(stop))
