import json

def format_stat(stats, name):
    if name in stats:
        return f"{stats[name]['base']} (+{stats[name]['inc']})"
    return "-"

def main():
    with open("hero_detailed_analysis.json", "r") as f:
        data = json.load(f)

    data.sort(key=lambda x: x['name'])

    with open("hero_data_table.md", "w") as f:
        f.write("# Prime World Hero Detailed Analysis\n\n")

        f.write("## Summary Table\n\n")
        f.write("| Name | Ranged | Roles | Life | Str | Int | Dex | AtkSpd | Sta | Will | Budget |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")

        for h in data:
            s = h.get('stats', {})
            roles_str = ", ".join(h.get('roles', []))
            f.write(f"| {h['name']} | {'Yes' if h['is_ranged'] else 'No'} | {roles_str} | "
                    f"{format_stat(s, 'Life')} | "
                    f"{format_stat(s, 'Strength')} | "
                    f"{format_stat(s, 'Intellect')} | "
                    f"{format_stat(s, 'Dexterity')} | "
                    f"{format_stat(s, 'AttackSpeed')} | "
                    f"{format_stat(s, 'Stamina')} | "
                    f"{format_stat(s, 'Will')} | "
                    f"{h.get('stat_budget', '-')} |\n")

        f.write("\n## Detailed Ability Scaling\n\n")
        for h in data:
            f.write(f"### {h['name']} ({h['folder_name']})\n")
            abilities_dict = h.get('abilities', {})
            if not abilities_dict:
                f.write("*No ability data found.*\n")
            else:
                for ab_key in sorted(abilities_dict.keys()):
                    for ab_info in abilities_dict[ab_key]:
                        f.write(f"- **{ab_key} ({ab_info['id']}): {ab_info['name']}**\n")
                        if ab_info['scalings']:
                            for sc in ab_info['scalings']:
                                f.write(f"  - `{sc}`\n")
                        else:
                            f.write("  - *No scaling found in constants.*\n")
            f.write("\n")

if __name__ == "__main__":
    main()
