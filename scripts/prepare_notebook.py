"""Make a headless, relocatable copy of the final notebook for run_all.sh:
 - drops the DND section (needs the DND files + the official server, see README),
 - replaces the Kaggle working directory by ./work/kaggle_working, clears old outputs.
usage: python scripts/prepare_notebook.py <in.ipynb> <out.ipynb>"""
import json, os, sys
nb = json.load(open(sys.argv[1])); root = os.path.abspath("work/kaggle_working"); os.makedirs(root, exist_ok=True)
cells = []
for c in nb["cells"]:
    s = "".join(c["source"])
    if c["cell_type"] == "markdown" and s.startswith("# DND cross-camera test"): break          # everything after this is the DND part
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
        c["source"] = s.replace("/kaggle/working", root).replace("RUN_DND     = True", "RUN_DND     = False").splitlines(True)
    cells.append(c)
nb["cells"] = cells; os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True); json.dump(nb, open(sys.argv[2], "w"), indent=1)
print("prepared", sys.argv[2], "with", len(cells), "cells")
