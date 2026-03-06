import os
import xml.etree.ElementTree as ET
import json
import re

DATA_ROOT = "pw/branches/r1117/Data"
HEROES_DB = os.path.join(DATA_ROOT, "Heroes/_.HRDB.xdb")

ROLE_BITS = {1: "Defender", 2: "Fighter", 4: "Assassin", 8: "Caster", 16: "Support", 32: "Marksman"}

def get_text(file_path):
    if not os.path.exists(file_path): return ""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            for encoding in ['utf-16', 'utf-8', 'windows-1251']:
                try: return content.decode(encoding).strip().replace('\ufeff', '')
                except: continue
    except: return ""
    return ""

def parse_stats_container(stats_path):
    if not stats_path.endswith(".xdb"): stats_path += ".xdb"
    if not os.path.exists(stats_path): return None
    try:
        tree = ET.parse(stats_path)
        root = tree.getroot()
        container = root if root.tag == "StatsContainer" else root.find(".//StatsContainer")
        if container is None: container = root.find("stats")
        else: container = container.find("stats")

        if container is None: return None
        stats = {}
        for item in container.findall("Item"):
            stat_id_elem = item.find("statId")
            if stat_id_elem is None: continue
            stat_id = stat_id_elem.text
            val = item.find("value/sString").text if item.find("value/sString") is not None else "0"
            inc = item.find("increment/sString").text if item.find("increment/sString") is not None else "0"
            stats[stat_id] = {"base": val, "inc": inc}
        return stats
    except: return None

def parse_hrob(hrob_path):
    if not hrob_path.endswith(".xdb"): hrob_path += ".xdb"
    if not os.path.exists(hrob_path): return None
    try:
        tree = ET.parse(hrob_path)
        root = tree.getroot()
    except: return None
    data = {}
    name_elem = root.find(".//heroNameA")
    if name_elem is not None:
        textref = name_elem.get("textref")
        if textref: data['name'] = get_text(os.path.join(DATA_ROOT, textref.lstrip('/')))
    if 'name' not in data or not data['name']: data['name'] = os.path.basename(os.path.dirname(hrob_path))
    targeting = root.find(".//targetingParams")
    data['is_ranged'] = "Ranged" in (targeting.get("href") if targeting is not None else "")

    stats = {}
    container = root.find(".//StatsContainer/stats")
    if container is not None:
        for item in container.findall("Item"):
            stat_id = item.find("statId").text
            val = item.find("value/sString").text if item.find("value/sString") is not None else "0"
            inc = item.find("increment/sString").text if item.find("increment/sString") is not None else "0"
            stats[stat_id] = {"base": val, "inc": inc}
    else:
        stats_link = root.find("stats")
        if stats_link is not None:
            href = stats_link.get("href")
            if href:
                linked = parse_stats_container(os.path.join(DATA_ROOT, href.lstrip('/')))
                if linked: stats = linked
    data['stats'] = stats
    classes_elem = root.find(".//lobbyData/Classes")
    roles = []
    if classes_elem is not None and classes_elem.text:
        try:
            c_val = int(classes_elem.text)
            for bit, name in ROLE_BITS.items():
                if c_val & bit: roles.append(name)
        except: pass
    data['roles'] = roles
    budget = root.find("totalStatsBudget")
    data['stat_budget'] = budget.text if budget is not None else "0"
    return data

def extract_scalings(talent_file):
    if not os.path.exists(talent_file): return []
    try:
        tree = ET.parse(talent_file)
        root = tree.getroot()
        scalings = []
        for var in root.findall(".//UnitConstant"):
            name = var.find("name").text
            formula = var.find("var/sString")
            if formula is not None and formula.text:
                if any(k in formula.text for k in ["sStrength", "sIntellect", "sDexterity", "sStamina", "sWill", "sLife", "damageScale", "abilityScale", "healScale"]):
                    scalings.append(f"{name}: {formula.text}")
        return scalings
    except: return []

def parse_talents(hero_folder_name):
    talent_dir = os.path.join(DATA_ROOT, f"Items/Talents/Class/{hero_folder_name}")
    if not os.path.exists(talent_dir):
        parent = os.path.dirname(talent_dir)
        if os.path.exists(parent):
            for d in os.listdir(parent):
                if d.lower() == hero_folder_name.lower():
                    talent_dir = os.path.join(parent, d); break
    if not os.path.exists(talent_dir): return {}
    abilities = {}
    for f in sorted(os.listdir(talent_dir)):
        if f.endswith(".TALENT.xdb") and f.startswith("Ability"):
            m = re.search(r'Ability_?A?(\d)', f)
            if not m: continue
            num = m.group(1); key = f"A{num}"
            suffix = " (SUP)" if "_SUP" in f else " (Upg)" if "_Upg" in f else ""
            try:
                tree = ET.parse(os.path.join(talent_dir, f))
                root = tree.getroot()
                name_elem = root.find("name")
                ab_name = get_text(os.path.join(DATA_ROOT, name_elem.get("textref").lstrip('/'))) if name_elem is not None and name_elem.get("textref") else f.replace(".TALENT.xdb","")
                if key not in abilities: abilities[key] = []
                abilities[key].append({"id": f.replace(".TALENT.xdb",""), "name": ab_name + suffix, "scalings": extract_scalings(os.path.join(talent_dir, f))})
            except: pass
    return abilities

def main():
    tree = ET.parse(HEROES_DB); root = tree.getroot()
    heroes_data = []; processed = set()
    for item in root.findall(".//heroes/Item"):
        href = item.get("href")
        if not href or href in processed: continue
        processed.add(href)
        info = parse_hrob(os.path.join(DATA_ROOT, href.lstrip('/')))
        if info:
            folder = href.split('/')[-2]
            info['folder_name'] = folder
            info['abilities'] = parse_talents(folder)
            heroes_data.append(info)
    with open("hero_detailed_analysis.json", "w") as f: json.dump(heroes_data, f, indent=2, ensure_ascii=False)

if __name__ == "__main__": main()
