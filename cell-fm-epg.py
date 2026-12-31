import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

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

current_start = now - timedelta(seconds=elapsed)
current_stop = current_start + timedelta(seconds=duration)

def xmltime(value):
    return value.strftime("%Y%m%d%H%M%S +0000")

def add_programme(root, start, stop, title, artist):
    if stop <= start:
        return
    p = ET.SubElement(root, "programme", {
        "start": xmltime(start),
        "stop": xmltime(stop),
        "channel": "cell-fm"
    })
    display_title = f"{artist} – {title}" if artist else title
    ET.SubElement(p, "title", {"lang": "hu"}).text = display_title
    if artist:
        ET.SubElement(p, "sub-title", {"lang": "hu"}).text = artist

root = ET.Element("tv", {
    "source-info-name": "Cell FM",
    "generator-info-name": "Cell FM XMLTV updater"
})

channel = ET.SubElement(root, "channel", {"id": "cell-fm"})
ET.SubElement(channel, "display-name").text = "Cell FM"
ET.SubElement(channel, "icon", {
    "src": data.get("art") or "https://sendfm.com/luister/cell-fm"
})

history = []
for item in data.get("recent", []):
    played = item.get("playedAt")
    if not played or not item.get("title"):
        continue
    try:
        start = datetime.fromisoformat(played.replace("Z", "+00:00"))
        start = start.astimezone(timezone.utc)
        if start < current_start:
            history.append((
                start,
                item.get("title", ""),
                item.get("artist", "")
            ))
    except (ValueError, TypeError):
        continue

history.sort(key=lambda x: x[0])

for i, item in enumerate(history):
    start, title, artist = item
    stop = (
        history[i + 1][0]
        if i + 1 < len(history)
        else current_start
    )
    add_programme(root, start, stop, title, artist)

add_programme(
    root,
    current_start,
    current_stop,
    data["title"],
    data.get("artist", "")
)

ET.indent(root, space="  ")
ET.ElementTree(root).write(
    OUT,
    encoding="utf-8",
    xml_declaration=True
)

print("Cell FM XMLTV frissítve:", OUT)
print("Korábbi számok:", len(history))
print("Aktuális szám:", data["title"])
print("Előadó:", data.get("artist", ""))
print("Kezdés:", xmltime(current_start))
print("Vége:", xmltime(current_stop))
