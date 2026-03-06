import os
import xml.etree.ElementTree as ET
import json
import re

DATA_ROOT = "pw/branches/r1117/Data"
HEROES_DB = os.path.join(DATA_ROOT, "Heroes/_.HRDB.xdb")

def get_text(file_path):
    if not os.path.exists(file_path):
        return ""
    try:
        with open(file_path, 'r', encoding='utf-16') as f:
            return f.read().strip()
    except:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except:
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

    # Ranged/Melee
    targeting = root.find(".//targetingParams")
    if targeting is not None:
        href = targeting.get("href")
        data['is_ranged'] = "Ranged" in href if href else "Unknown"

    # Stats
    stats_container = root.find(".//StatsContainer/stats")
    if stats_container is not None:
        stats = {}
        for item in stats_container.findall("Item"):
            stat_id = item.find("statId").text
            value_elem = item.find("value/sString")
            inc_elem = item.find("increment/sString")

            val = value_elem.text if value_elem is not None else "0"
            inc = inc_elem.text if inc_elem is not None else "0"

            stats[stat_id] = {"base": val, "inc": inc}
        data['stats'] = stats

    # Roles (Class Efficiency)
    # 0: Tank?, 1: Fighter?, 2: Assassin?, 3: Caster?, 4: Support?, 5: ?, 6: ?
    # Let's just grab the raw values for now
    class_eff = root.find("classEfficiency")
    if class_eff is not None:
        data['roles'] = [item.text for item in class_eff.findall("Item")]

    return data

def parse_talents(hero_id):
    talent_dir = os.path.join(DATA_ROOT, f"Items/Talents/Class/{hero_id}")
    if not os.path.exists(talent_dir):
        # Try capitalized version if not found
        talent_dir = os.path.join(DATA_ROOT, f"Items/Talents/Class/{hero_id[0].upper() + hero_id[1:]}")
        if not os.path.exists(talent_dir):
            return {}

    abilities = {}
    for i in range(5):
        talent_file = os.path.join(talent_dir, f"Ability_A{i}.TALENT.xdb")
        if os.path.exists(talent_file):
            try:
                tree = ET.parse(talent_file)
                root = tree.getroot()

                # Name
                name_elem = root.find("name")
                name = ""
                if name_elem is not None:
                    textref = name_elem.get("textref")
                    if textref:
                        name = get_text(os.path.join(DATA_ROOT, textref.lstrip('/')))

                # Scaling
                # Look for scaling in constants or formulas
                scalings = []
                for var in root.findall(".//UnitConstant"):
                    var_name = var.find("name").text
                    formula = var.find("var/sString")
                    if formula is not None and ("sStrength" in formula.text or "sIntellect" in formula.text or "sDexterity" in formula.text):
                        scalings.append(f"{var_name}: {formula.text}")

                abilities[f"A{i}"] = {"name": name, "scalings": scalings}
            except:
                pass
    return abilities

def main():
    tree = ET.parse(HEROES_DB)
    root = tree.getroot()

    heroes_data = []
    for item in root.findall(".//heroes/Item"):
        href = item.get("href")
        if not href: continue

        hrob_path = os.path.join(DATA_ROOT, href.lstrip('/'))
        hero_id = href.split('/')[-2]

        print(f"Processing {hero_id}...")
        hero_info = parse_hrob(hrob_path)
        if hero_info:
            hero_info['id'] = hero_id
            hero_info['abilities'] = parse_talents(hero_id)
            heroes_data.append(hero_info)

    with open("raw_hero_data.json", "w") as f:
        json.dump(heroes_data, f, indent=2)

if __name__ == "__main__":
    main()
