import os
import xml.etree.ElementTree as ET
import json
import re

DATA_ROOT = "pw/branches/r1117/Data"
HEROES_DB = os.path.join(DATA_ROOT, "Heroes/_.HRDB.xdb")

ROLE_NAMES = ["None", "Defender", "Fighter", "Assassin", "Marksman/Caster", "Support", "Unique"]

def get_text(file_path):
    if not os.path.exists(file_path):
        return ""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            for encoding in ['utf-16', 'utf-8', 'windows-1251']:
                try:
                    return content.decode(encoding).strip().replace('\ufeff', '')
                except:
                    continue
    except:
        return ""
    return ""

def parse_hrob(hrob_path):
    if not hrob_path.endswith(".xdb"):
        hrob_path += ".xdb"

    if not os.path.exists(hrob_path):
        return None

    try:
        tree = ET.parse(hrob_path)
        root = tree.getroot()
    except Exception as e:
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
    else:
        # Fallback to stat link
        stats_link = root.find("stats")
        if stats_link is not None:
            stats_href = stats_link.get("href")
            if stats_href and stats_href != hrob_path: # Avoid infinite loop
                linked_stats = parse_stats_container(os.path.join(DATA_ROOT, stats_href.lstrip('/')))
                if linked_stats:
                    data['stats'] = linked_stats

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

    budget_elem = root.find("totalStatsBudget")
    if budget_elem is not None:
        data['stat_budget'] = budget_elem.text

    return data

def parse_stats_container(stats_path):
    if not stats_path.endswith(".xdb"): stats_path += ".xdb"
    if not os.path.exists(stats_path): return None
    try:
        tree = ET.parse(stats_path)
        root = tree.getroot()
        container = root.find(".//StatsContainer/stats")
        if container is None: return None
        stats = {}
        for item in container.findall("Item"):
            stat_id_elem = item.find("statId")
            if stat_id_elem is None: continue
            stat_id = stat_id_elem.text
            value_elem = item.find("value/sString")
            inc_elem = item.find("increment/sString")
            val = value_elem.text if value_elem is not None else "0"
            inc = inc_elem.text if inc_elem is not None else "0"
            stats[stat_id] = {"base": val, "inc": inc}
        return stats
    except:
        return None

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
                if any(keyword in formula for keyword in ["sStrength", "sIntellect", "sDexterity", "sStamina", "sWill", "sLife", "damageScale", "abilityScale", "healScale"]):
                    scalings.append(f"{var_name}: {formula}")
        return scalings
    except:
        return []

def parse_talents(hero_folder_name):
    talent_dir = os.path.join(DATA_ROOT, f"Items/Talents/Class/{hero_folder_name}")
    if not os.path.exists(talent_dir):
        parent_dir = os.path.dirname(talent_dir)
        if os.path.exists(parent_dir):
            for d in os.listdir(parent_dir):
                if d.lower() == hero_folder_name.lower():
                    talent_dir = os.path.join(parent_dir, d)
                    break
    if not os.path.exists(talent_dir):
        return {}

    abilities = {}
    files = sorted(os.listdir(talent_dir))
    for f in files:
        if f.endswith(".TALENT.xdb") and f.startswith("Ability"):
            ab_id_match = re.search(r'Ability_?A?(\d)', f)
            if not ab_id_match: continue
            num = ab_id_match.group(1)
            ab_key = f"A{num}"
            suffix = ""
            if "_SUP" in f: suffix = " (SUP)"
            if "_Upg" in f: suffix = " (Upg)"
            ability_full_id = f.replace(".TALENT.xdb", "")
            talent_file = os.path.join(talent_dir, f)
            try:
                tree = ET.parse(talent_file)
                root = tree.getroot()
                name_elem = root.find("name")
                ab_name = ""
                if name_elem is not None:
                    textref = name_elem.get("textref")
                    if textref:
                        ab_name = get_text(os.path.join(DATA_ROOT, textref.lstrip('/')))
                if not ab_name: ab_name = ability_full_id
                scalings = extract_scalings_from_file(talent_file)
                if ab_key not in abilities:
                    abilities[ab_key] = []
                abilities[ab_key].append({
                    "id": ability_full_id,
                    "name": ab_name + suffix,
                    "scalings": scalings
                })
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
    processed_hrobs = set()
    for item in root.findall(".//heroes/Item"):
        href = item.get("href")
        if not href: continue
        if href in processed_hrobs: continue
        processed_hrobs.add(href)
        hrob_path = os.path.join(DATA_ROOT, href.lstrip('/'))
        path_parts = href.split('/')
        hero_folder_name = path_parts[-2]
        hero_info = parse_hrob(hrob_path)
        if hero_info:
            hero_info['folder_name'] = hero_folder_name
            hero_info['abilities'] = parse_talents(hero_folder_name)
            heroes_data.append(hero_info)
    with open("hero_detailed_analysis.json", "w") as f:
        json.dump(heroes_data, f, indent=2, ensure_ascii=False)
    print(f"Extraction complete. Processed {len(heroes_data)} heroes.")

if __name__ == "__main__":
    main()
