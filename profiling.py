"""
Who-sees-it-how: infer a player's stakeholder group from their views.

Classifier trained on Poll 1 with Gustavo's classifier.py: a small decision tree
(depth <= 3) on the <= 5 statements that best predict the group, cross-validated.
The tree lives in model.json, next to this file. After retraining, replace only
model.json: RULE_ID comes from its "version" and is stored with every play, so plays
scored by different models can be separated in the analysis.

    infer_group(answers) -> (group_id, why_item, direction)

answers:   {"b1": 1..5, ..., "b10": 1..5}   (1 = strongly disagree, 5 = strongly agree)
why_item:  the statement on the tree's path whose answer is furthest from neutral
           (ties: the one nearer the top of the tree), or None if all of them were 3
direction: that answer centred on 3 (-2..+2; never 0 when why_item is set)

The background answers a1-a5 are deliberately NOT used: as in Poll 1 they are the
reference labels, so the analysis can check the guess against people's background.
"""
import json
from pathlib import Path

ITEMS = ("b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10")

# Short names in the classifier (its config.py) -> statement IDs here. Same order as the form.
SHORT_TO_ITEM = {
    "trust_automation": "b1", "prove_100_safe": "b2", "independent_testing": "b3",
    "innovation_first": "b4", "driver_responsible": "b5", "share_data": "b6",
    "restrict_low_visibility": "b7", "drivers_spot_limits": "b8", "warnings_enough": "b9",
    "extra_evidence": "b10",
}
# Group names in the classifier -> group IDs in content.py
GROUP_ID = {"engineer": "engineer", "driver": "driver",
            "pedestrian_cyclist": "pedestrian", "regulator": "regulator"}

MODEL_PATH = Path(__file__).with_name("model.json")
with open(MODEL_PATH, encoding="utf-8") as f:
    MODEL = json.load(f)
RULE_ID = MODEL["version"]


def _check(node: dict) -> None:
    """Fail at start-up, not mid-play, if model.json names something the app does not know."""
    if "group" in node:
        if node["group"] not in GROUP_ID:
            raise ValueError(f"model.json: unknown group {node['group']!r}")
        return
    if node["question"] not in SHORT_TO_ITEM:
        raise ValueError(f"model.json: unknown question {node['question']!r}")
    _check(node["le"])
    _check(node["gt"])


_check(MODEL["tree"])


def infer_group(answers: dict) -> tuple[str, str | None, int]:
    """Return (group_id, statement that drove the decision or None, centred answer of that statement)."""
    node, path = MODEL["tree"], []
    while "group" not in node:
        item = SHORT_TO_ITEM[node["question"]]
        if item not in path:
            path.append(item)
        node = node["le"] if int(answers[item]) <= node["threshold"] else node["gt"]
    group = GROUP_ID[node["group"]]
    # max() keeps the first of equal answers, i.e. the one nearer the top of the tree
    best = max(path, key=lambda i: abs(int(answers[i]) - 3), default=None)
    if best is None or int(answers[best]) == 3:
        return group, None, 0
    return group, best, int(answers[best]) - 3


# The old hand-made weights. NOT used to pick the group any more; kept only because
# tools/make_sample_plays.py uses them to invent the sample plays.
WEIGHTS = {
    #               b1    b2    b3    b4    b5    b6    b7    b8    b9    b10
    "engineer":   (+0.5,  0.0, -0.5, +1.0, +0.5, -0.5,  0.0, +0.5, +0.5, -0.5),
    "driver":     (+1.0, -0.5,  0.0, +0.5, -1.0,  0.0, -0.5, +1.0, +0.5,  0.0),
    "pedestrian": (-1.0, +0.5,  0.0, -0.5, +0.5,  0.0, +1.0, -0.5, -0.5,  0.0),
    "regulator":  ( 0.0, +0.5, +1.0, -0.5,  0.0, +1.0,  0.0,  0.0, -0.5, +1.0),
}


if __name__ == "__main__":  # quick self-check: python3 profiling.py
    import itertools
    import random
    from collections import Counter

    print("model:", RULE_ID)
    used = sorted({SHORT_TO_ITEM[q] for q in MODEL["questions"]}, key=ITEMS.index)
    print("statements chosen:", ", ".join(used))
    seen = Counter()
    for combo in itertools.product(range(1, 6), repeat=len(used)):
        a = {i: 3 for i in ITEMS} | dict(zip(used, combo))
        g, why, d = infer_group(a)
        assert g in GROUP_ID.values()
        assert (why is None and d == 0) or (why in ITEMS and d in (-2, -1, 1, 2))
        seen[g] += 1
    assert set(seen) == set(GROUP_ID.values()), f"unreachable group(s): {set(GROUP_ID.values()) - set(seen)}"
    print("every group reachable; why/direction always valid")
    print("neutral    ->", infer_group({i: 3 for i in ITEMS}))
    random.seed(1)
    n = 20000
    mix = Counter(infer_group({i: random.randint(1, 5) for i in ITEMS})[0] for _ in range(n))
    print("random answers ->", {g: f"{100 * c / n:.0f}%" for g, c in mix.most_common()})
