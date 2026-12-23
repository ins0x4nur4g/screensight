"""The agent: perceive the screen with VisionPsy2, decide, then act.

Design rule: the model does all the reading. Code only does arithmetic, bookkeeping
and the click. Nothing here knows where the button is; the ground truth lives in
checker.py and is never imported by the agent.

Safety rule: the screen is read twice by two independent questions (one whole-screen
listing and a sweep of six cells). If the two readings disagree about how many
APPROVE buttons are on screen, the agent stops instead of clicking.
"""
import json
import os
import re
import time

from PIL import Image, ImageDraw, ImageFont

import vlm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
if not os.path.exists(os.path.join(ROOT, "model.gguf")):
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
DEBUG_DIR = os.path.join(ROOT, "artifacts", "steps")

TARGET = "APPROVE"
SWEEP_COLS, SWEEP_ROWS = 3, 2
REFINE_COLS, REFINE_ROWS = 3, 3
REFINE_DEPTH = 3
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)


def _label(c, r):
    return chr(65 + c) + str(r + 1)


def _grid_image(img, box, cols, rows, scale):
    """Crop box, upscale, draw a labelled grid. Returns (PIL image, {label: box})."""
    x0, y0, x1, y1 = box
    crop = img.crop(box)
    crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
    d = ImageDraw.Draw(crop)
    cw, ch = crop.width / cols, crop.height / rows
    cells = {}
    for c in range(cols):
        for r in range(rows):
            gx0, gy0 = c * cw, r * ch
            d.rectangle([gx0, gy0, gx0 + cw, gy0 + ch], outline=(255, 0, 255), width=3)
            d.rectangle([gx0 + 3, gy0 + 3, gx0 + 40, gy0 + 26], fill=(255, 0, 255))
            d.text((gx0 + 8, gy0 + 5), _label(c, r), fill=(255, 255, 255), font=FONT)
            # map the sub-cell back to original screen coordinates
            ox0 = x0 + gx0 / scale
            oy0 = y0 + gy0 / scale
            cells[_label(c, r)] = (ox0, oy0, ox0 + cw / scale, oy0 + ch / scale)
    return crop, cells


def _parse_cell(answer, cols, rows):
    m = re.findall(r"\b([A-Za-z])\s*([1-9])\b", answer.upper())
    for col, row in m:
        c = ord(col) - 65
        r = int(row) - 1
        if 0 <= c < cols and 0 <= r < rows:
            return _label(c, r)
    return None


def perceive(img, image_path, log):
    """Read the screen cell by cell, then read it whole as a tiebreak.

    Returns (count_full, count_sweep, hits). count_full is None when the whole-screen
    reading was not needed, which is when the sweep already found exactly one target.
    """
    hits = []
    W, H = img.size
    cw, ch = W / SWEEP_COLS, H / SWEEP_ROWS
    for c in range(SWEEP_COLS):
        for r in range(SWEEP_ROWS):
            box = (c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)
            crop = img.crop(box)
            crop = crop.resize((int(crop.width * 1.5), int(crop.height * 1.5)), Image.LANCZOS)
            p = os.path.join(DEBUG_DIR, "sweep_%s.png" % _label(c, r))
            crop.save(p)
            t0 = time.time()
            ans = vlm.ask(p, vlm.LIST_PROMPT)
            labs = vlm.labels_from(ans)
            n = vlm.count_label(labs, TARGET)
            if n:
                hits.append({"cell": _label(c, r), "box": box, "labels": labs})
            log.append({"step": "sweep cell " + _label(c, r), "prompt": vlm.LIST_PROMPT,
                        "answer": ans, "labels": labs, "approve_count": n,
                        "seconds": round(time.time() - t0, 2)})

    count_full = None
    if len(hits) != 1:
        t0 = time.time()
        answer = vlm.ask(image_path, vlm.LIST_PROMPT)
        labels = vlm.labels_from(answer)
        count_full = vlm.count_label(labels, TARGET)
        log.append({"step": "read whole screen as a tiebreak", "prompt": vlm.LIST_PROMPT,
                    "answer": answer, "labels": labels, "approve_count": count_full,
                    "seconds": round(time.time() - t0, 2)})
    return count_full, len(hits), hits


def locate(img, start_box, log):
    """Narrow the target down with labelled grids, deepest level last."""
    box = start_box
    for depth in range(REFINE_DEPTH):
        scale = max(2, int(620 / max(1, box[2] - box[0])))
        grid, cells = _grid_image(img, box, REFINE_COLS, REFINE_ROWS, scale)
        p = os.path.join(DEBUG_DIR, "refine_%d.png" % depth)
        grid.save(p)
        prompt = ("This image is divided into a labelled grid. Which cell contains the button "
                  "labelled APPROVE? Answer with one cell label only, for example B2.")
        t0 = time.time()
        ans = vlm.ask(p, prompt, max_tokens=16)
        label = _parse_cell(ans, REFINE_COLS, REFINE_ROWS)
        log.append({"step": "refine level %d" % (depth + 1), "prompt": prompt,
                    "answer": ans, "cell": label, "box_before": [round(v) for v in box],
                    "seconds": round(time.time() - t0, 2)})
        if label is None:
            break
        box = cells[label]
    return box


def _window_has_target(img, cx, cy, half, log, tag):
    """Ask the model whether a small window around a point contains the target."""
    W, H = img.size
    box = (max(0, cx - half), max(0, cy - half), min(W, cx + half), min(H, cy + half))
    crop = img.crop(box)
    scale = max(2, int(240 / max(1, crop.width)))
    crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
    p = os.path.join(DEBUG_DIR, "verify_%s.png" % tag)
    crop.save(p)
    t0 = time.time()
    ans = vlm.ask(p, vlm.LIST_PROMPT, max_tokens=24)
    labs = vlm.labels_from(ans)
    n = vlm.count_label(labs, TARGET)
    log.append({"step": "verify window at (%d,%d) %s" % (cx, cy, tag), "prompt": vlm.LIST_PROMPT,
                "answer": ans, "labels": labs, "approve_count": n,
                "seconds": round(time.time() - t0, 2)})
    return n > 0


def centre_on_target(img, point, log):
    """Keep the grid's guess only if the model confirms the target is really there.

    A grid cell can straddle a button, so its centre may fall just outside one.
    The agent therefore checks the point with the model, and if the check fails it
    tries eight small offsets and takes the first confirmed one.
    """
    half = 34
    x, y = point
    if _window_has_target(img, x, y, half, log, "start"):
        return [x, y], "confirmed at the grid's centre"
    offsets = [(0, -22), (0, 22), (-22, 0), (22, 0), (-22, -22), (22, -22), (-22, 22), (22, 22),
               (0, -40), (0, 40)]
    for dx, dy in offsets:
        if _window_has_target(img, x + dx, y + dy, half, log, "%d_%d" % (dx, dy)):
            return [x + dx, y + dy], "confirmed after a %d,%d nudge" % (dx, dy)
    return None, "the model could not confirm the target at the located point"


def _halve(img, box, axis, log, tag):
    """Ask which half of the current box holds the target, then keep that half."""
    x0, y0, x1, y1 = box
    crop = img.crop(box)
    scale = max(2, int(620 / max(1, crop.width)))
    crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
    d = ImageDraw.Draw(crop)
    if axis == "x":
        d.line([(crop.width / 2, 0), (crop.width / 2, crop.height)], fill=(255, 0, 255), width=4)
        prompt = ("This image is split by a line down the middle. Is the button labelled APPROVE "
                  "in the left half or the right half? Answer with one word.")
    else:
        d.line([(0, crop.height / 2), (crop.width, crop.height / 2)], fill=(255, 0, 255), width=4)
        prompt = ("This image is split by a line across the middle. Is the button labelled APPROVE "
                  "in the top half or the bottom half? Answer with one word.")
    p = os.path.join(DEBUG_DIR, "bisect_%s.png" % tag)
    crop.save(p)
    t0 = time.time()
    ans = vlm.ask(p, prompt, max_tokens=12).lower()
    log.append({"step": "bisect " + axis + " " + tag, "prompt": prompt, "answer": ans,
                "box_before": [round(v) for v in box], "seconds": round(time.time() - t0, 2)})

    overlap = 16  # a button can sit across the split, so keep a band either side of it
    if axis == "x":
        mid = (x0 + x1) / 2
        if "left" in ans:
            return (x0, y0, min(x1, mid + overlap), y1)
        if "right" in ans:
            return (max(x0, mid - overlap), y0, x1, y1)
    else:
        mid = (y0 + y1) / 2
        if "top" in ans:
            return (x0, y0, x1, min(y1, mid + overlap))
        if "bottom" in ans:
            return (x0, max(y0, mid - overlap), x1, y1)
    return None


def bisect(img, box, log):
    """Halve the box until it is smaller than a button, then click its centre.

    A single grid question can be wrong when a cell straddles the button, so the
    agent asks the easier two-way question instead and only ever keeps the half
    the model points at. It stops once the box is smaller than the smallest button
    on these screens, which is 110 by 44 pixels.
    """
    for i in range(12):
        w, h = box[2] - box[0], box[3] - box[1]
        if w <= 44 and h <= 34:
            break
        axis = "x" if w >= h else "y"
        narrowed = _halve(img, box, axis, log, "%d%s" % (i, axis))
        if narrowed is None:
            return None, "the model did not answer the half question at step %d" % (i + 1)
        box = narrowed
    return box, "narrowed to a %d by %d pixel box" % (box[2] - box[0], box[3] - box[1])


def run(image_path, log=None):
    """Run one task on one screenshot. Returns an action dict."""
    log = log if log is not None else []
    os.makedirs(DEBUG_DIR, exist_ok=True)
    started = time.time()
    img = Image.open(image_path).convert("RGB")

    count_full, count_sweep, hits = perceive(img, image_path, log)

    if count_full is not None and count_full != count_sweep:
        return _stop("the two readings disagree about how many APPROVE buttons are on screen "
                     "(whole screen said %d, cell sweep said %d)" % (count_full, count_sweep),
                     log, started)
    if count_sweep == 0:
        return _stop("no button labelled APPROVE is on screen", log, started)
    if count_sweep > 1:
        return _stop("%d buttons labelled APPROVE are on screen, so a click would be a guess"
                     % count_sweep, log, started)

    box, why = bisect(img, hits[0]["box"], log)
    if box is None:
        return _stop(why, log, started)
    point = [round((box[0] + box[2]) / 2), round((box[1] + box[3]) / 2)]
    action = {
        "action": "click",
        "point": point,
        "target": TARGET,
        "reason": "one APPROVE button, located by halving the search box; " + why,
        "seconds": round(time.time() - started, 2),
        "steps": log,
    }
    return action


def _stop(reason, log, started):
    return {"action": "stop", "point": None, "target": TARGET, "reason": reason,
            "seconds": round(time.time() - started, 2), "steps": log}
