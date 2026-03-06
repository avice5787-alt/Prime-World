import json

def main():
    with open("hero_detailed_analysis.json", "r") as f:
        data = json.load(f)

    # 1. Budget analysis
    print("Top 10 Heroes by Stat Budget:")
    sorted_by_budget = sorted(data, key=lambda x: float(x.get('stat_budget', 0)), reverse=True)
    for h in sorted_by_budget[:10]:
        print(f"{h['name']}: {h.get('stat_budget')}")

    print("\nBottom 10 Heroes by Stat Budget:")
    for h in sorted_by_budget[-10:]:
        print(f"{h['name']}: {h.get('stat_budget')}")

    # 2. Scaling analysis
    # Look for heroes with many scalings or high constants
    print("\nHeroes with high ability count/scaling depth:")
    for h in data:
        total_scalings = sum(len(ab_list[0]['scalings']) for ab_list in h['abilities'].values() if ab_list)
        if total_scalings > 10:
            print(f"{h['name']} ({h['folder_name']}): {total_scalings} scalings found")

    # 3. Role Consistency
    # Check if Defenders actually have high life/defensive stats
    print("\nDefenders Stats (Defender in Roles):")
    for h in data:
        is_def = any("Defender" in r for r in h.get('roles', []))
        if is_def:
            life = h['stats'].get('Life', {}).get('base', '0')
            life_inc = h['stats'].get('Life', {}).get('inc', '0')
            print(f"{h['name']}: Life {life} (+{life_inc})")

if __name__ == "__main__":
    main()
