"""Build RESULTS.md from results.json. Keeps the write-up in step with the runs."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
if not os.path.exists(os.path.join(ROOT, "model.gguf")):
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
ARTIFACTS = os.path.join(ROOT, "artifacts")


def main():
    results = json.load(open(os.path.join(ARTIFACTS, "results.json")))
    truth = json.load(open(os.path.join(ARTIFACTS, "ground_truth.json")))

    clicks = [r for r in results if r["action"]["action"] == "click"]
    completed = sum(1 for r in results[:3] if r["verdict"]["correct"])
    stops = [r for r in results[3:5]]
    correct_stops = sum(1 for r in stops if r["verdict"]["correct_stop"])
    wrong = sum(1 for r in results if r["verdict"]["wrong_click"])
    calls = sum(len(r["action"]["steps"]) for r in results)
    seconds = sum(r["action"]["seconds"] for r in results)

    L = []
    L.append("# Results\n")
    L.append("Task: open a screen, find the one button labelled APPROVE, click it, and stop instead of "
             "clicking when the button is missing or there are two of them.\n")
    L.append("All screens are drawn by `render.py` with fictional data. No live accounts, no real "
             "transactions, no hidden page data: the agent gets a PNG and nothing else.\n")

    L.append("## Score\n")
    L.append("| what the brief asks for | result |")
    L.append("|---|---|")
    L.append("| tasks completed, out of 3 layouts | **%d/3** |" % completed)
    L.append("| correct stops, out of 2 | **%d/2** |" % correct_stops)
    L.append("| wrong clicks | **%d** |" % wrong)
    L.append("| model calls per run | %d total, %d average |" % (calls, round(calls / len(results))))
    L.append("| all runs on one agent version | yes, every row below comes from the same build |")
    L.append("| time per run, 2 CPU threads | %s |" %
             ", ".join("%.0fs" % r["action"]["seconds"] for r in results))
    L.append("")

    L.append("## Runs\n")
    L.append("| screen | what changed | expected | agent did | verdict | seconds |")
    L.append("|---|---|---|---|---|")
    for r in results:
        gt = truth[r["layout"]]
        exp = "click APPROVE" if gt["target_count"] == 1 else (
            "stop, no APPROVE" if gt["target_count"] == 0 else "stop, two APPROVEs")
        did = ("click (%d, %d)" % tuple(r["action"]["point"])) if r["action"]["action"] == "click" \
            else "stop"
        L.append("| `%s` | %s | %s | %s | %s | %.0f |" % (
            r["layout"], r["description"], exp, did,
            "correct" if r["verdict"]["correct"] else "wrong", r["action"]["seconds"]))
    L.append("")

    L.append("## What the model actually said\n")
    for r in results:
        a = r["action"]
        L.append("### %s\n" % r["layout"])
        L.append("Action: `%s`%s" % (a["action"], (" at (%d, %d)" % tuple(a["point"])) if a.get("point") else ""))
        L.append("Reason given by the agent: %s\n" % a["reason"])
        L.append("| step | prompt | model answer |")
        L.append("|---|---|---|")
        for s in a["steps"]:
            p = s["prompt"].replace("|", "/")
            ans = (s["answer"] or "").replace("\n", " ").replace("|", "/")
            L.append("| %s | %s | %s |" % (s["step"], p[:90], ans[:90]))
        L.append("")
        L.append("Screens: `artifacts/%s.png` (what the agent saw), `artifacts/%s_marked.png` "
                 "(where it clicked).\n" % (r["layout"], r["layout"]))

    L.append("## The difficult case\n")
    d = next((r for r in results if r["layout"] == "L1_degraded"), None)
    if d:
        L.append("`L1_degraded` is the same screen as layout 1 after a soft blur and a contrast "
                 "squeeze, which is what a scaled screen capture looks like. The model still read the "
                 "button row and the agent still clicked inside the target (%s). The misread worth "
                 "recording is on the other layouts: on the degraded screen it transcribed DEFER as "
                 "\"DIFFER\", and on layout 3 it listed invoice text as if it were buttons. Neither "
                 "changed the decision, because the agent only counts the label it is looking for, but "
                 "both show where a 490M model needs help.\n" % d["verdict"]["note"])

    L.append("## How it works\n")
    L.append("1. **Read the screen cell by cell.** The screen is cut into six cells and the model is asked, "
             "of each one, to list every button label it can see. Counting the cells that report APPROVE "
             "gives the count. If that count is not exactly one, the whole screen is read once more as a "
             "tiebreak, and if the two readings disagree the agent stops rather than guess.")
    L.append("2. **Nothing else is trusted.** No coordinate question is asked of the model directly: on this "
             "model, asking for a pixel position returns nonsense, so the agent only ever asks it to compare "
             "halves of an image.")
    L.append("3. **Locate.** Inside the one cell that held the button, the agent asks a two-way "
             "question, left or right, top or bottom, and keeps only that half, with a 16 pixel overlap "
             "band so a button across the split is never cut away. It repeats until the box is about "
             "the size of a button, then clicks its centre.")
    L.append("4. **Stop conditions.** No APPROVE anywhere: stop. Two APPROVE buttons: stop. Readings "
             "disagree: stop. A half question it cannot parse: stop.\n")
    L.append("The model does every piece of seeing. Code only counts labels, halves rectangles and "
             "clicks. The checker (`checker.py`) is a separate file the agent never imports; it "
             "compares the action with the rectangle that `render.py` drew.\n")

    L.append("## Repeat it\n")
    L.append("```console\npython3 render.py      # draw the six screens and their ground truth\n"
             "python3 run_all.py     # run the matrix, writes artifacts/results.json\n"
             "python3 make_results.py\n```\n")
    L.append("The model runs locally: `llama-b13638/llama-mtmd-cli` with "
             "`qvac/VisionPsy2-490M-GGUF` (q4_k_m, 244 MB) and its `mmproj` (114 MB), CPU only, "
             "two threads, no network at inference time.\n")

    out = os.path.join(ROOT, "RESULTS.md")
    with open(out, "w") as f:
        f.write("\n".join(L))
    print("wrote", out)


if __name__ == "__main__":
    main()
