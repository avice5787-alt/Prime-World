import os
import xml.etree.ElementTree as ET
import json
import re

DATA_ROOT = "pw/branches/r1117/Data"
HEROES_DB = os.path.join(DATA_ROOT, "Heroes/_.HRDB.xdb")

ROLE_NAMES = ["Unknown0", "Defender", "Fighter", "Assassin", "Caster", "Support", "Unknown6"]

def get_text(file_path):
    if not os.path.exists(file_path):
        return ""
    try:
        # Some files are UTF-16, some UTF-8
        with open(file_path, 'rb') as f:
            content = f.read()
            for encoding in ['utf-16', 'utf-8', 'windows-1251']:
                try:
                    return content.decode(encoding).strip()
                except:
                    continue
    except:
        return ""
    return ""

def parse_hrob(hrob_path):
    try:
        tree = ET.parse(hrob_path)
        root = tree.getroot()
    except:
        return None

    data = {}

    # Name
    name_elem = root.find(".//heroNameA")
    if name_elem is not None:
        textref = name_elem.get("textref")
        if textref:
            full_path = os.path.join(DATA_ROOT, textref.lstrip('/'))
            data['name'] = get_text(full_path)

    if 'name' not in data or not data['name']:
        data['name'] = os.path.basename(os.path.dirname(hrob_path))

    # Ranged/Melee
    targeting = root.find(".//targetingParams")
    if targeting is not None:
        href = targeting.get("href")
        data['is_ranged'] = "Ranged" in href if href else "Unknown"
    else:
        data['is_ranged'] = "Unknown"

    # Stats
    stats_container = root.find(".//StatsContainer/stats")
    if stats_container is not None:
        stats = {}
        for item in stats_container.findall("Item"):
            stat_id_elem = item.find("statId")
            if stat_id_elem is None: continue
            stat_id = stat_id_elem.text
            value_elem = item.find("value/sString")
            inc_elem = item.find("increment/sString")

            val = value_elem.text if value_elem is not None else "0"
            inc = inc_elem.text if inc_elem is not None else "0"

            stats[stat_id] = {"base": val, "inc": inc}
        data['stats'] = stats

    # Roles
    class_eff = root.find("classEfficiency")
    if class_eff is not None:
        eff_values = [item.text for item in class_eff.findall("Item")]
        roles = []
        for i, val in enumerate(eff_values):
            if val and float(val) > 0:
                name = ROLE_NAMES[i] if i < len(ROLE_NAMES) else f"Unknown{i}"
                roles.append(f"{name} ({val})")
        data['roles'] = roles

    return data

def extract_scalings_from_file(talent_file):
    if not os.path.exists(talent_file):
        return []
    try:
        tree = ET.parse(talent_file)
        root = tree.getroot()
        scalings = []
        for var in root.findall(".//UnitConstant"):
            var_name_elem = var.find("name")
            if var_name_elem is None: continue
            var_name = var_name_elem.text
            formula_elem = var.find("var/sString")
            if formula_elem is not None and formula_elem.text:
                formula = formula_elem.text
                if any(keyword in formula for keyword in ["sStrength", "sIntellect", "sDexterity", "sStamina", "sWill", "sLife"]):
                    scalings.append(f"{var_name}: {formula}")
        return scalings
    except:
        return []

def parse_talents(hero_id):
    talent_dir = os.path.join(DATA_ROOT, f"Items/Talents/Class/{hero_id}")
    if not os.path.exists(talent_dir):
        # Try finding the directory case-insensitively
        parent_dir = os.path.dirname(talent_dir)
        if os.path.exists(parent_dir):
            for d in os.listdir(parent_dir):
                if d.lower() == hero_id.lower():
                    talent_dir = os.path.join(parent_dir, d)
                    break

    if not os.path.exists(talent_dir):
        return {}

    abilities = {}
    # Find all Ability_*.TALENT.xdb files
    for f in os.listdir(talent_dir):
        if f.endswith(".TALENT.xdb") and f.startswith("Ability_"):
            ability_id = f.replace(".TALENT.xdb", "")
            talent_file = os.path.join(talent_dir, f)

            # Extract name
            try:
                tree = ET.parse(talent_file)
                root = tree.getroot()
                name_elem = root.find("name")
                ab_name = ""
                if name_elem is not None:
                    textref = name_elem.get("textref")
                    if textref:
                        ab_name = get_text(os.path.join(DATA_ROOT, textref.lstrip('/')))

                scalings = extract_scalings_from_file(talent_file)

                abilities[ability_id] = {"name": ab_name, "scalings": scalings}
            except:
                pass
    return abilities

def main():
    if not os.path.exists(HEROES_DB):
        print("Heroes DB not found!")
        return

    tree = ET.parse(HEROES_DB)
    root = tree.getroot()

    heroes_data = []
    for item in root.findall(".//heroes/Item"):
        href = item.get("href")
        if not href: continue

        hrob_path = os.path.join(DATA_ROOT, href.lstrip('/'))
        hero_folder_id = href.split('/')[-2]

        print(f"Processing {hero_folder_id}...")
        hero_info = parse_hrob(hrob_path)
        if hero_info:
            hero_info['folder_id'] = hero_folder_id
            hero_info['abilities'] = parse_talents(hero_folder_id)
            heroes_data.append(hero_info)

    with open("detailed_hero_data.json", "w") as f:
        json.dump(heroes_data, f, indent=2)

if __name__ == "__main__":
    main()
