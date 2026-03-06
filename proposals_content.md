# Proposals for Improving Balance in Prime World

Based on a thorough analysis of 65 heroes, their base characteristics, stat growths, and ability scaling, the following balance issues have been identified.

## 1. Top Balance Issues

### A. Significant Stat Budget Disparities
- **Observations**: The `totalStatsBudget` variable varies significantly across heroes. Most modern or "meta" heroes have a budget of **5.2** (e.g., Firefox, Archeress, Inventor, Gunner, Wayfarer), while older or utility-focused heroes sit at **4.4** (e.g., Healer, Plague Doctor, Dryad).
- **Impact**: A 18% difference in raw stat budget creates a massive power gap in the late game. "High budget" heroes naturally scale better even with similar talent builds.
- **Problematic Heroes**:
    - **Weakest**: Healer, Plague Doctor, Dryad (4.4).
    - **Strongest**: Firefox, Archeress, Inventor, Gunner, Wayfarer (5.2).

### B. Health Distribution vs. Range Advantage
- **Observations**: Some ranged heroes have base health and growth comparable to or even exceeding melee fighters.
- **Example**:
    - **Night Queen** (Ranged): 1020 Base Life (+30 growth).
    - **Blade Master** (Melee): 1020 Base Life (+34.5 growth).
    - **Vampire** (Melee): 1080 Base Life (+30 growth).
- **Impact**: Ranged heroes should pay for their range advantage with lower survivability. Currently, some ranged heroes are too tanky, making them hard to punish for poor positioning.

### C. The "Defender" Stat Paradox
- **Observations**: Several heroes with the "Defender" role have lower survivability stats than "Fighters" or even some "Assasins".
- **Example**:
    - **Duelist** (Fighter): 900 Life (+33).
    - **Prince** (Fighter/Defender): 900 Life (+33).
    - **Mountain Man** (Defender): 984 Life (+36).
    - **Vampire** (Fighter): 1080 Life (+30).
- **Impact**: True Defenders (like Mountain Man) feel less impactful when Fighters can soak nearly as much damage while dealing significantly more.

### D. Flexible Scaling (`max(Str, Int)`)
- **Observations**: Many top-tier heroes use `max(sStrength, sIntellect)` in their scaling formulas (e.g., Prince, Night Queen, Firefox).
- **Impact**: This removes the opportunity cost of building one stat over the other. A hero can stack the stat that provides the best secondary benefit (like Attack Speed from Strength or Mana from Intellect) without sacrificing ability power.

---

## 2. Proposals for Improving Balance

### Proposal 1: Standardize Stat Budgets
- **Action**: Normalize the `totalStatsBudget` for all heroes to a range of **4.8 to 5.0**.
- **Target**: Increase budgets for Healer, Dryad, and Plague Doctor to 4.8. Decrease budgets for the 5.2 "super-carries" to 5.0.
- **Goal**: Reduce the baseline power gap between heroes.

### Proposal 2: Enforce Ranged Survivability Penalty
- **Action**: Reduce base Life of ranged heroes with >900 health by 10-15%.
- **Target**: Night Queen (1020 -> 880), Firefox (960 -> 850).
- **Goal**: Make positioning and protection more critical for ranged carries.

### Proposal 3: Buff "Pure" Defenders
- **Action**: Increase the base Stamina and Will growth for heroes with >0.75 Defender efficiency.
- **Target**: Mountain Man, Highlander, Iron Knight.
- **Goal**: Ensure Defenders are the undisputed kings of mitigation.

### Proposal 4: Specialize Scaling Formulas
- **Action**: Replace `max(sStrength, sIntellect)` with a primary stat requirement for key abilities on non-hybrid heroes.
- **Target**: Change Prince's A1 (Damage) to Strength only and A2 (Heal) to Intellect only.
- **Goal**: Force players to make meaningful choices in their talent builds.

### Proposal 5: Fix "Zero Budget" Inconsistencies
- **Action**: Several heroes (Berserker, Shaman, Bomber) appear to have a budget of `0` or undefined in the data.
- **Goal**: Audit these heroes to ensure they aren't benefitting from hidden stat bonuses or suffering from lack of scaling.

---

## 3. Evaluated Effectiveness by Role
- **Fighters**: Currently very strong due to high health pools and flexible scaling.
- **Casters/Support**: Generally weak due to the lowest stat budgets (4.4) and high squishiness.
- **Assassins**: Effective, but overshadowed by tanky Fighters who can burst almost as well.

By implementing these changes, we can move away from a "stats-first" meta toward one that rewards tactical role fulfillment and strategic building.
