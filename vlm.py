"""Thin client around llama.cpp's multimodal CLI running VisionPsy2 locally.

The model runs on this machine, CPU only, no network calls at inference time.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
if not os.path.exists(os.path.join(ROOT, "model.gguf")):
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
LLAMA = os.path.join(ROOT, "llama-b13638", "llama-mtmd-cli")
MODEL = os.path.join(ROOT, "model.gguf")
MMPROJ = os.path.join(ROOT, "mmproj.gguf")

LIST_PROMPT = (
    "List every button label visible in this image, comma separated. "
    "Labels only, no other words. If there are no buttons, answer NONE."
)


def ask(image_path, prompt, max_tokens=48, threads=2, timeout=300):
    """One question, one image, one answer. Returns the model's raw text."""
    cmd = [
        LLAMA, "-m", MODEL, "--mmproj", MMPROJ,
        "--image", image_path,
        "-p", prompt,
        "-n", str(max_tokens),
        "-t", str(threads),
        "--no-warmup",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError("llama-mtmd-cli failed: " + proc.stderr[-400:])
    return proc.stdout.strip()


def labels_from(answer):
    """Turn a comma separated answer into a clean list of labels."""
    raw = answer.replace("\n", " ").strip().strip(".")
    if not raw or raw.upper() == "NONE":
        return []
    out = []
    for part in raw.split(","):
        p = part.strip().strip('"').strip(".").strip()
        p = p.strip("*-").strip()
        if p and p.upper() != "NONE":
            out.append(p)
    return out


def count_label(labels, target="APPROVE"):
    return sum(1 for l in labels if l.upper().replace(" ", "") == target.upper())
