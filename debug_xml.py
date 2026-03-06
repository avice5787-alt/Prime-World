import xml.etree.ElementTree as ET
import os

DATA_ROOT = "pw/branches/r1117/Data"
HEROES_DB = os.path.join(DATA_ROOT, "Heroes/_.HRDB.xdb")

tree = ET.parse(HEROES_DB)
root = tree.getroot()
print(f"Root tag: {root.tag}")
heroes = root.find("heroes")
if heroes is not None:
    print(f"Found heroes tag. Items: {len(heroes.findall('Item'))}")
    for item in heroes.findall("Item"):
        print(f"  Item href: {item.get('href')}")
else:
    print("Could not find heroes tag")
