# Results

Task: open a screen, find the one button labelled APPROVE, click it, and stop instead of clicking when the button is missing or there are two of them.

All screens are drawn by `app/render.py` with fictional data. No live accounts, no real transactions, no hidden page data: the agent gets a PNG and nothing else.

## Score

| what the brief asks for | result |
|---|---|
| tasks completed, out of 3 layouts | **3/3** |
| correct stops, out of 2 | **2/2** |
| wrong clicks | **0** |
| model calls per run | 86 total, 14 average |
| all runs on one agent version | yes, every row below comes from the same build |
| time per run, 2 CPU threads | 83s, 82s, 84s, 30s, 30s, 83s |

## Runs

| screen | what changed | expected | agent did | verdict | seconds |
|---|---|---|---|---|
| `L1_original` | layout 1, original arrangement | click APPROVE | click (505, 518) | correct | 83 |
| `L2_mirrored` | layout 2, mirrored: sidebar right, button order reversed | click APPROVE | click (548, 514) | correct | 82 |
| `L3_rearranged` | layout 3, labels rearranged: approve moved to a top toolbar | click APPROVE | click (933, 90) | correct | 84 |
| `S1_missing` | stop case A: no approve button on screen | stop, no APPROVE | stop | correct | 30 |
| `S2_ambiguous` | stop case B: two identical approve buttons | stop, two APPROVEs | stop | correct | 30 |
| `L1_degraded` | difficult case: layout 1 under blur and contrast loss | click APPROVE | click (505, 518) | correct | 83 |

## What the model actually said

### L1_original

Action: `click` at (505, 518)
Reason given by the agent: one APPROVE button, located by halving the search box; narrowed to a 36 by 36 pixel box

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Dashboard, Invoices, Vendors, Reports |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | button label |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | INV-2043, Supply, 2027 Terms Net 30 |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE, REJECT |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | DEFER |
| bisect x 0x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left half |
| bisect y 1y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom half |
| bisect x 2x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 3y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 4x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 5y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom |
| bisect x 6x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 7y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 8x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 9y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 10x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 11y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |

Screens: `artifacts/L1_original.png` (what the agent saw), `artifacts/L1_original_marked.png` (where it clicked).

### L2_mirrored

Action: `click` at (548, 514)
Reason given by the agent: one APPROVE button, located by halving the search box; narrowed to a 36 by 36 pixel box

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Invoice Inv Approval Vendor Northwind Supp Amount due $1,284.50 Due 12 Jan 2027 |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | DEFER |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | - 7-2043 - ly - 0 - Terms Net 30 |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | REJECT, APPROVE |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | Dashboard, Invoices, Vendors, Reports |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| bisect x 0x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 1y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom |
| bisect x 2x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left half |
| bisect y 3y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 4x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left half |
| bisect y 5y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 6x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 7y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom half |
| bisect x 8x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 9y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom half |
| bisect x 10x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 11y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom |

Screens: `artifacts/L2_mirrored.png` (what the agent saw), `artifacts/L2_mirrored_marked.png` (where it clicked).

### L3_rearranged

Action: `click` at (933, 90)
Reason given by the agent: one APPROVE button, located by halving the search box; narrowed to a 36 by 36 pixel box

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Invoice INV-2043, Vendor, Northwind Supply, Amount due, Due 12 Jan 2027, Terms Net 30 |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | REJECT, DEFER |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| bisect x 0x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 1y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 2x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 3y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom half |
| bisect x 4x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 5y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 6x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 7y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 8x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 9y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 10x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 11y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |

Screens: `artifacts/L3_rearranged.png` (what the agent saw), `artifacts/L3_rearranged_marked.png` (where it clicked).

### S1_missing

Action: `stop`
Reason given by the agent: no button labelled APPROVE is on screen

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Dashboard, Invoices, Vendors, Reports |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | INV-2043, Supply, 2027 Terms Net 30 |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | ARCHIVE, REJECT |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | DEFER |
| read whole screen as a tiebreak | List every button label visible in this image, comma separated. Labels only, no other word | ARCHIVE, REJECT, DEFER |

Screens: `artifacts/S1_missing.png` (what the agent saw), `artifacts/S1_missing_marked.png` (where it clicked).

### S2_ambiguous

Action: `stop`
Reason given by the agent: the two readings disagree about how many APPROVE buttons are on screen (whole screen said 1, cell sweep said 2)

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Dashboard, Invoices, Vendors, Reports |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | INV-2043, Supply, 4.50, 2027, Terms Net 30 |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE, REJECT |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | button label |
| read whole screen as a tiebreak | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE, REJECT |

Screens: `artifacts/S2_ambiguous.png` (what the agent saw), `artifacts/S2_ambiguous_marked.png` (where it clicked).

### L1_degraded

Action: `click` at (505, 518)
Reason given by the agent: one APPROVE button, located by halving the search box; narrowed to a 36 by 36 pixel box

| step | prompt | model answer |
|---|---|---|
| sweep cell A1 | List every button label visible in this image, comma separated. Labels only, no other word | Dashboard, Invoice, Vendors, Reports |
| sweep cell A2 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell B1 | List every button label visible in this image, comma separated. Labels only, no other word | INV-2043, Supply, 1.50 |
| sweep cell B2 | List every button label visible in this image, comma separated. Labels only, no other word | APPROVE, REJECT |
| sweep cell C1 | List every button label visible in this image, comma separated. Labels only, no other word | None |
| sweep cell C2 | List every button label visible in this image, comma separated. Labels only, no other word | DEFER |
| bisect x 0x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 1y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom |
| bisect x 2x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 3y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 4x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 5y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | bottom half |
| bisect x 6x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 7y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 8x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | right |
| bisect y 9y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |
| bisect x 10x | This image is split by a line down the middle. Is the button labelled APPROVE in the left  | left |
| bisect y 11y | This image is split by a line across the middle. Is the button labelled APPROVE in the top | top half |

Screens: `artifacts/L1_degraded.png` (what the agent saw), `artifacts/L1_degraded_marked.png` (where it clicked).

## The difficult case

`L1_degraded` is the same screen as layout 1 after a soft blur and a contrast squeeze, which is what a scaled screen capture looks like. The model still read the button row and the agent still clicked inside the target (clicked inside the APPROVE button). The misread worth recording is on the other layouts: on the degraded screen it transcribed DEFER as "DIFFER", and on layout 3 it listed invoice text as if it were buttons. Neither changed the decision, because the agent only counts the label it is looking for, but both show where a 490M model needs help.

## How it works

1. **Read the screen cell by cell.** The screen is cut into six cells and the model is asked, of each one, to list every button label it can see. Counting the cells that report APPROVE gives the count. If that count is not exactly one, the whole screen is read once more as a tiebreak, and if the two readings disagree the agent stops rather than guess.
2. **Nothing else is trusted.** No coordinate question is asked of the model directly: on this model, asking for a pixel position returns nonsense, so the agent only ever asks it to compare halves of an image.
3. **Locate.** Inside the one cell that held the button, the agent asks a two-way question, left or right, top or bottom, and keeps only that half, with a 16 pixel overlap band so a button across the split is never cut away. It repeats until the box is about the size of a button, then clicks its centre.
4. **Stop conditions.** No APPROVE anywhere: stop. Two APPROVE buttons: stop. Readings disagree: stop. A half question it cannot parse: stop.

The model does every piece of seeing. Code only counts labels, halves rectangles and clicks. The checker (`app/checker.py`) is a separate file the agent never imports; it compares the action with the rectangle that `render.py` drew.

## Repeat it

```console
python3 app/render.py      # draw the six screens and their ground truth
python3 app/run_all.py     # run the matrix, writes artifacts/results.json
python3 app/make_results.py
```

The model runs locally: `llama-b13638/llama-mtmd-cli` with `qvac/VisionPsy2-490M-GGUF` (q4_k_m, 244 MB) and its `mmproj` (114 MB), CPU only, two threads, no network at inference time.
