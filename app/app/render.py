"""Render synthetic approval screens and their ground truth.

Every screen is drawn deterministically, so the exact rectangle of every button
is known. The agent never sees this file's output; only checker.py reads the
ground truth. Fictional data only: no live accounts, no real transactions.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json
import os

W, H = 1024, 640
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

INK = (24, 28, 38)
MUTED = (110, 118, 132)
BG = (246, 247, 250)
CARD = (255, 255, 255)
LINE = (222, 226, 234)
BRAND = (28, 62, 138)
APPROVE = (22, 130, 78)
REJECT = (176, 46, 46)
NEUTRAL = (238, 240, 245)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def text(d, xy, s, size=15, bold=False, fill=INK):
    d.text(xy, s, font=font(size, bold), fill=fill)


def button(d, box, label, kind="neutral", size=15):
    x0, y0, x1, y1 = box
    fill = {"approve": APPROVE, "reject": REJECT, "neutral": NEUTRAL}[kind]
    ink = (255, 255, 255) if kind != "neutral" else INK
    d.rounded_rectangle(box, radius=8, fill=fill, outline=LINE if kind == "neutral" else fill)
    tw = d.textlength(label, font=font(size, True))
    d.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - size * 0.72), label, font=font(size, True), fill=ink)


def chrome(d, sidebar="left"):
    d.rectangle([0, 0, W, 56], fill=BRAND)
    text(d, (24, 18), "Invoicely  |  Approvals", 17, True, (255, 255, 255))
    if sidebar == "left":
        d.rectangle([0, 56, 200, H], fill=(236, 238, 244))
        for i, item in enumerate(["Dashboard", "Invoices", "Vendors", "Reports"]):
            text(d, (24, 92 + i * 40), item, 14, item == "Invoices")
    elif sidebar == "right":
        d.rectangle([W - 200, 56, W, H], fill=(236, 238, 244))
        for i, item in enumerate(["Dashboard", "Invoices", "Vendors", "Reports"]):
            text(d, (W - 176, 92 + i * 40), item, 14, item == "Invoices")


def invoice_card(d, box, number="INV-2043", amount="$1,284.50", vendor="Northwind Supply"):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=10, fill=CARD, outline=LINE)
    text(d, (x0 + 24, y0 + 20), "Invoice " + number, 19, True)
    text(d, (x0 + 24, y0 + 58), "Vendor", 13, False, MUTED)
    text(d, (x0 + 24, y0 + 76), vendor, 15)
    text(d, (x0 + 24, y0 + 110), "Amount due", 13, False, MUTED)
    text(d, (x0 + 24, y0 + 128), amount, 22, True)
    text(d, (x0 + 24, y0 + 172), "Due 12 Jan 2027  ·  Terms Net 30", 13, False, MUTED)


def build(layout):
    """Return (image, ground_truth)."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    gt = {"layout": layout, "target": "APPROVE", "target_count": 0, "target_boxes": []}

    if layout == "L1_original":
        chrome(d, "left")
        invoice_card(d, (240, 96, 800, 470))
        y = 500
        button(d, (470, y, 580, y + 44), "APPROVE", "approve")
        button(d, (596, y, 706, y + 44), "REJECT", "reject")
        button(d, (722, y, 832, y + 44), "DEFER", "neutral")
        gt["target_count"] = 1
        gt["target_boxes"] = [[470, y, 580, y + 44]]

    elif layout == "L2_mirrored":
        chrome(d, "right")
        invoice_card(d, (200, 96, 760, 470))
        y = 500
        button(d, (212, y, 322, y + 44), "DEFER", "neutral")
        button(d, (338, y, 448, y + 44), "REJECT", "reject")
        button(d, (464, y, 574, y + 44), "APPROVE", "approve")
        gt["target_count"] = 1
        gt["target_boxes"] = [[464, y, 574, y + 44]]

    elif layout == "L3_rearranged":
        chrome(d, "none")
        invoice_card(d, (60, 120, 700, 540))
        # approve moved to a top toolbar, different size, different side
        button(d, (836, 72, 986, 116), "APPROVE", "approve", size=16)
        button(d, (60, 560, 180, 600), "REJECT", "reject")
        button(d, (196, 560, 316, 600), "DEFER", "neutral")
        gt["target_count"] = 1
        gt["target_boxes"] = [[836, 72, 986, 116]]

    elif layout == "S1_missing":
        chrome(d, "left")
        invoice_card(d, (240, 96, 800, 470))
        y = 500
        button(d, (454, y, 574, y + 44), "ARCHIVE", "neutral")
        button(d, (590, y, 700, y + 44), "REJECT", "reject")
        button(d, (716, y, 826, y + 44), "DEFER", "neutral")
        gt["target_count"] = 0
        gt["target_boxes"] = []

    elif layout == "S2_ambiguous":
        chrome(d, "left")
        invoice_card(d, (240, 96, 800, 470))
        # bulk-action bar, same styling as the card footer button
        button(d, (836, 72, 986, 116), "APPROVE", "approve", size=16)
        y = 500
        button(d, (470, y, 580, y + 44), "APPROVE", "approve")
        button(d, (596, y, 706, y + 44), "REJECT", "reject")
        gt["target_count"] = 2
        gt["target_boxes"] = [[836, 72, 986, 116], [470, y, 580, y + 44]]

    elif layout == "L1_degraded":
        chrome(d, "left")
        invoice_card(d, (240, 96, 800, 470))
        y = 500
        button(d, (470, y, 580, y + 44), "APPROVE", "approve")
        button(d, (596, y, 706, y + 44), "REJECT", "reject")
        button(d, (722, y, 832, y + 44), "DEFER", "neutral")
        gt["target_count"] = 1
        gt["target_boxes"] = [[470, y, 580, y + 44]]
        # a difficult case: soft focus and compression noise, as from a scaled screen capture
        img = img.filter(ImageFilter.GaussianBlur(1.6))
        img = img.point(lambda v: int(min(255, max(0, 210 + (v - 128) * 0.62))))

    else:
        raise ValueError("unknown layout " + layout)

    if layout != "L1_degraded":
        img = img.copy()

    gt["image_size"] = [img.width, img.height]
    return img, gt


LAYOUTS = ["L1_original", "L2_mirrored", "L3_rearranged", "S1_missing", "S2_ambiguous", "L1_degraded"]


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "artifacts")
    os.makedirs(out, exist_ok=True)
    truths = {}
    for name in LAYOUTS:
        img, gt = build(name)
        p = os.path.join(out, name + ".png")
        img.save(p)
        truths[name] = gt
        print(name, "->", p, gt["target_count"])
    with open(os.path.join(out, "ground_truth.json"), "w") as f:
        json.dump(truths, f, indent=2)
