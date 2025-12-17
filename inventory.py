from collections import Counter

def aggregate_inventory_signals(users):
    gaps = Counter()
    palettes = Counter()

    for user in users:
        gaps[user["behavior"]["gap"]] += 1
        palettes[user["behavior"]["palette"]] += 1

    return {
        "gap_distribution": dict(gaps),
        "palette_distribution": dict(palettes)
    }
