"""Write the printed output of every code cell of an executed notebook to one text file per cell.
usage: python scripts/extract_logs.py <executed.ipynb> <out_dir>"""
import json, re, sys
from pathlib import Path
nb = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    txt = ""
    for o in c.get("outputs", []):
        if "text" in o: txt += "".join(o["text"])
        elif o.get("output_type") == "error": txt += f"ERROR {o['ename']}: {o['evalue']}\n"
    if not txt.strip(): continue
    src = "".join(c["source"]); m = re.search(r"# =+ (\d+)\.\s*([A-Za-z0-9 \-\(\)/,]+)", src)
    slug = re.sub(r"[^a-z0-9]+", "_", (f"section{m.group(1)}_{m.group(2)}" if m else src.strip().split("\n")[0]).lower()).strip("_")[:60]
    (out / f"cell{i:02d}_{slug}.txt").write_text(txt)
print("logs written to", out)
