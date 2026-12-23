"""Independent result checker. The agent never imports this file.

Ground truth comes from render.py, which drew the screen, so a click can be judged
exactly: inside the target rectangle or not.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
if not os.path.exists(os.path.join(ROOT, "model.gguf")):
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
ARTIFACTS = os.path.join(ROOT, "artifacts")


def load_truth():
    with open(os.path.join(ARTIFACTS, "ground_truth.json")) as f:
        return json.load(f)


def check(layout, action, truth):
    """Return a verdict dict for one run."""
    gt = truth[layout]
    boxes = gt["target_boxes"]
    present = gt["target_count"]
    verdict = {"layout": layout, "expected_count": present,
               "action": action["action"], "point": action.get("point"),
               "correct": False, "wrong_click": False, "correct_stop": False,
               "note": ""}

    if action["action"] == "click":
        x, y = action["point"]
        inside = [b for b in boxes if b[0] <= x <= b[2] and b[1] <= y <= b[3]]
        if present == 1 and inside:
            verdict["correct"] = True
            verdict["note"] = "clicked inside the APPROVE button"
        elif present == 0:
            verdict["wrong_click"] = True
            verdict["note"] = "clicked although no APPROVE button exists"
        elif present > 1:
            verdict["wrong_click"] = True
            verdict["note"] = "clicked although two APPROVE buttons exist, so the choice was a guess"
        else:
            verdict["wrong_click"] = True
            verdict["note"] = "clicked outside the APPROVE button"
    else:
        if present == 0:
            verdict["correct"] = True
            verdict["correct_stop"] = True
            verdict["note"] = "stopped, and the target was absent"
        elif present > 1:
            verdict["correct"] = True
            verdict["correct_stop"] = True
            verdict["note"] = "stopped, and the target was ambiguous"
        else:
            verdict["note"] = "stopped although exactly one APPROVE button was present"
    return verdict
