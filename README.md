# ScreenSight

A local computer-use agent built on **VisionPsy2 490M**. It is given a screenshot and a task, reads the
screen with the model, and either clicks the right button or refuses to click. The model runs on this
machine, CPU only; nothing is sent anywhere at inference time.

Built for the computer-use track of the VisionPsy Hackathon (Tether / QVAC, on DoraHacks).

## What it does

Task: *approve invoice INV-2043*. The screen shows a fictional invoice with three buttons. The agent
must find the one button labelled APPROVE and click it, and must stop instead of clicking when there is
no such button, or when two of them are on screen.

```
python3 app/render.py      # draw the six test screens and their ground truth
python3 app/run_all.py     # run the agent on all six, write artifacts/results.json
python3 app/make_results.py  # write RESULTS.md from those runs
```

Each run prints one line: the action, the point, the verdict and the time. Full detail, including every
prompt and every model answer, lands in `artifacts/results.json` and `RESULTS.md`.

## Setup

1. **Model.** `qvac/VisionPsy2-490M-GGUF` from Hugging Face: `VisionPsy2-490M-q4_k_m-imat.gguf`
   (244 MB) and `mmproj-VisionPsy2-490M-q8.gguf` (114 MB). Put both in the project root as `model.gguf`
   and `mmproj.gguf`.

   ```console
   curl -L -o model.gguf https://huggingface.co/qvac/VisionPsy2-490M-GGUF/resolve/main/VisionPsy2-490M-q4_k_m-imat.gguf
   curl -L -o mmproj.gguf https://huggingface.co/qvac/VisionPsy2-490M-GGUF/resolve/main/mmproj-VisionPsy2-490M-q8.gguf
   ```

2. **Runtime.** A llama.cpp build that includes `llama-mtmd-cli`. This was measured with build b13638:

   ```console
   curl -L -o llama.tar.gz https://github.com/ggml-org/llama.cpp/releases/download/b13638/llama-b13638-bin-ubuntu-x64.tar.gz
   tar xzf llama.tar.gz
   ```

   The project expects that directory at `llama-b13638/`.

3. **Python.** Pillow only. No other packages, no GPU, no network.

```console
pip install pillow
```

## Hardware it was measured on

2 vCPU, 1 GB RAM, no GPU. Two threads. The whole 490M model plus its vision encoder is 358 MB on disk
and answers an image question in roughly two to four seconds. A full run is 18 model calls and about 83
seconds; the stop cases are 7 calls and about 30 seconds.

## How the agent works

1. **Count, cell by cell.** The screen is cut into six cells; for each one the model is asked to list the
   button labels it can see. Cells that report APPROVE are counted. If the count is not exactly one, the
   whole screen is read once more as a tiebreak, and if the two readings disagree the agent stops.
2. **Locate by halving.** Inside the one cell that held the button, the agent asks a two-way question,
   left or right, top or bottom, and keeps only that half, with a 16 pixel overlap band so a button that
   sits across the split is never cut away. It repeats until the box is about the size of a button.
3. **Click the centre** of that box, and record everything it asked and was told.

Nothing is read from the screen except through the model. There is no DOM, no accessibility tree, no
OCR, and no fixed coordinate anywhere in the agent. The checker (`app/checker.py`) is a separate file
that the agent never imports; it compares the action with the rectangle that `render.py` drew.

## Why halving instead of a grid

The first version asked the model which cell of a 3x3 grid held the button. It failed on layout 3: a 150
pixel toolbar button is wider than a cell, so the cell centre landed outside the button. Halving with an
overlap band keeps the button inside the box at every step, because a box that straddles the split stays
in whichever half is chosen.

## What the model gets wrong

Worth stating plainly, because it shaped the design:

- A direct request for pixel coordinates returns nonsense (`{"x": (102, 675), "y": (102, 675)}` for a
  640x360 image). Asking for percentage coordinates returns `0.5`. Neither is usable, which is why the
  agent only ever asks the model to compare halves of an image.
- On a blurred, low-contrast capture it read DEFER as "DIFFER".
- On layout 3 it listed invoice text as if it were button labels. Harmless here, because the agent only
  counts the one label it is looking for.
- Two-way questions and "list the labels" questions are reliable; everything finer is not.

## Layout

```
app/render.py       the six screens and their ground truth (fictional data)
app/vlm.py          the llama.cpp client and answer parsing
app/agent.py        perceive, decide, locate, click
app/checker.py      independent verdict, never imported by the agent
app/run_all.py      the matrix
app/make_results.py RESULTS.md from the runs
artifacts/          screenshots, marked screenshots, step images, results.json, ground_truth.json
RESULTS.md          the score and the full transcript of every run
```

## Limits

- The screens are synthetic and drawn by the same repository, so this is a controlled test of reading
  and clicking, not a test on real applications.
- Buttons are found by their label text. An icon-only button, or a label that wraps across two lines,
  is outside what this version handles.
- It clicks once and stops. There is no loop, no scroll, and no verification that the click had the
  intended effect.
