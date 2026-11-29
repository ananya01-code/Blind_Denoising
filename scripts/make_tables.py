"""Regenerate the main tables from the printed notebook logs (no GPU needed).
usage: python scripts/make_tables.py --logs logs --out results
Reads: <logs>/*final_evaluation*.txt (Table 1, margins, noise-level table)  and  results/dnd_server_scores.json (server scores, typed from the DND site)."""
import argparse, csv, glob, json, re
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--logs", default="logs"); ap.add_argument("--out", default="results"); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
f = glob.glob(f"{a.logs}/*final_evaluation*.txt"); assert f, "final-evaluation log not found"
txt = open(f[0]).read(); row = re.compile(r"^(\S.*?)\s{2,}(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s*$")
main_blk, supp_blk = txt.split("=== TABLE 1")[1].split("--- supplementary ---")[0], txt.split("--- supplementary ---")[1].split("=== O2")[0]
def rows(b): return [m.groups() for m in (row.match(l) for l in b.splitlines()) if m]
T1, SUP = rows(main_blk), rows(supp_blk)
with open(out / "table1_main.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Method", "PSNR_8bit", "PSNR_float", "SSIM", "set"]); [w.writerow(list(r) + ["main"]) for r in T1]; [w.writerow(list(r) + ["supplementary"]) for r in SUP]
margins = [l for l in txt.splitlines() if " minus " in l and "dB" in l]
groups = [re.split(r"\s+", l.strip()) for l in txt.splitlines() if re.match(r"^Q\d\s", l)]
md = ["# Main table (regenerated from logs)", "", "| Method | PSNR 8-bit (dB) | PSNR float | SSIM |", "|---|---:|---:|---:|"] + [f"| {m} | {p} | {pf} | {s} |" for m, p, pf, s in T1]
md += ["", "## Supplementary", "", "| Method | PSNR 8-bit | PSNR float | SSIM |", "|---|---:|---:|---:|"] + [f"| {m} | {p} | {pf} | {s} |" for m, p, pf, s in SUP]
md += ["", "## Margins (8-bit PSNR)", ""] + [f"- {l}" for l in margins]
md += ["", "## Noise-level groups (Q1 lowest noise)", "", "```"] + [" ".join(g) for g in groups] + ["```"]
sc = Path("results/dnd_server_scores.json")
if sc.exists():
    S = json.load(open(sc)); sidd = {k: float(v[1]) for k, v in {"noisy": T1[0], "bm3d": T1[1], "dncnn": T1[2], "unet": T1[3]}.items()}
    nm = {"bm3d": "BM3D (blind sigma x tuned scale)", "dncnn": "DnCNN (public pretrained, KAIR)", "unet": "Residual U-Net (ours)"}
    md += ["", "## Table 2 - DND (official server scores) beside SIDD-CC, margins over BM3D", "", "| Method | SIDD-CC PSNR | SIDD-CC margin over BM3D | DND PSNR | DND SSIM | DND margin over BM3D |", "|---|---:|---:|---:|---:|---:|"]
    with open(out / "table2_dnd.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["Method", "SIDD_PSNR", "SIDD_margin_over_BM3D", "DND_PSNR", "DND_SSIM", "DND_margin_over_BM3D"])
        for k in ("bm3d", "dncnn", "unet"):
            dp, ds = S[k]; r = [nm[k], f"{sidd[k]:.3f}", f"{sidd[k]-sidd['bm3d']:+.3f}", f"{dp:.4f}", f"{ds:.4f}", f"{dp-S['bm3d'][0]:+.3f}"]; w.writerow(r); md.append("| " + " | ".join(r) + " |")
(out / "main_tables_regenerated.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
