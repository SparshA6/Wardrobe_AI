def build_behavior_profile(wardrobe):
    tops = wardrobe["tops"]
    bottoms = wardrobe["bottoms"]

    behavior = {}

    if bottoms < max(1, tops // 3):
        behavior["gap"] = "bottomwear"
    else:
        behavior["gap"] = "balanced"

    colors = wardrobe["colors"]
    if colors.count("blue") + colors.count("black") > len(colors) / 2:
        behavior["palette"] = "cool"
    else:
        behavior["palette"] = "mixed"

    if tops + bottoms > 10:
        behavior["purchase_intent"] = "high"
    else:
        behavior["purchase_intent"] = "medium"

    return behavior

