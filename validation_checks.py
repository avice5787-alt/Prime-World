import json

def main():
    with open("hero_detailed_analysis.json", "r") as f:
        data = json.load(f)

    # 1. Check for complete data for all heroes
    if len(data) != 65:
        print(f"Warning: Expected 65 heroes, found {len(data)}")

    # 2. Check for missing stats
    missing_stats = []
    for h in data:
        if not h.get('stats'):
            missing_stats.append(h['name'])

    if missing_stats:
        print(f"Heroes with missing stats: {', '.join(missing_stats)}")
    else:
        print("All heroes have stat data.")

    # 3. Check for ability data
    missing_abs = []
    for h in data:
        if not h.get('abilities'):
            missing_abs.append(h['name'])

    if missing_abs:
        print(f"Heroes with missing abilities: {', '.join(missing_abs)}")
    else:
        print("All heroes have ability data.")

if __name__ == "__main__":
    main()
