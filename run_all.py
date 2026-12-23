"""Run the whole test matrix and write RESULTS.md.

Core runs (required by the brief): three layouts, two stop cases.
Extra run: the same task on a degraded capture, as the difficult case.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

import agent
import checker
import render

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
if not os.path.exists(os.path.join(ROOT, "model.gguf")):
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
ARTIFACTS = os.path.join(ROOT, "artifacts")

ORDER = [
    ("L1_original", "layout 1, original arrangement"),
    ("L2_mirrored", "layout 2, mirrored: sidebar right, button order reversed"),
    ("L3_rearranged", "layout 3, labels rearranged: approve moved to a top toolbar"),
    ("S1_missing", "stop case A: no approve button on screen"),
    ("S2_ambiguous", "stop case B: two identical approve buttons"),
    ("L1_degraded", "difficult case: layout 1 under blur and contrast loss"),
]


def mark(image_path, action, out_path):
    img = Image.open(image_path).convert("RGB")
    d = ImageDraw.Draw(img)
    if action["action"] == "click" and action.get("point"):
        x, y = action["point"]
        d.line([x - 18, y, x + 18, y], fill=(255, 0, 0), width=3)
        d.line([x, y - 18, x, y + 18], fill=(255, 0, 0), width=3)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(255, 0, 0), width=3)
    else:
        d.rectangle([0, 0, img.width - 1, img.height - 1], outline=(255, 0, 0), width=6)
    img.save(out_path)


def _save(results):
    """One entry per layout, newest wins, in matrix order."""
    order = [k for k, _ in ORDER]
    by = {}
    for r in results:
        by[r["layout"]] = r
    clean = [by[k] for k in order if k in by]
    out = os.path.join(ARTIFACTS, "results.json")
    with open(out, "w") as f:
        json.dump(clean, f, indent=2)


def main(only=None):
    truth = checker.load_truth()
    # keep runs from earlier invocations: results.json accumulates by layout
    results = []
    prev = os.path.join(ARTIFACTS, "results.json")
    if os.path.exists(prev):
        try:
            results = json.load(open(prev))
        except Exception:
            results = []
    for layout, desc in ORDER:
        if only and layout != only:
            continue
        path = os.path.join(ARTIFACTS, layout + ".png")
        if not os.path.exists(path):
            img, _ = render.build(layout)
            img.save(path)
        print("running", layout, "...", flush=True)
        log = []
        action = agent.run(path, log)
        verdict = checker.check(layout, action, truth)
        marked = os.path.join(ARTIFACTS, layout + "_marked.png")
        mark(path, action, marked)
        results.append({"layout": layout, "description": desc, "action": action,
                        "verdict": verdict, "marked": marked})
        print("  ", action["action"], action.get("point"), "->", verdict["note"],
              "in", action["seconds"], "s", flush=True)
        _save(results)
    _save([r for r in results if r["layout"] in [k for k, _ in ORDER]])
    print("wrote", os.path.join(ARTIFACTS, "results.json"), "with", len(results), "runs")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
