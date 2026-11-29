#!/usr/bin/env bash
# One command that reproduces the main table.
#   bash run_all.sh              FULL re-run (needs an NVIDIA GPU + internet; ~3 h on a Kaggle T4): builds the split, tunes BM3D,
#                                trains the U-Net, evaluates all methods, then regenerates the tables into results_rerun/.
#   bash run_all.sh --from-logs  regenerates the same tables in seconds from the committed logs/ (no GPU).
# DND scores come ONLY from the official server and cannot be recomputed offline (see README).
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = "--from-logs" ]; then python scripts/make_tables.py --logs logs --out results_from_logs; exit 0; fi
python -m pip install -q -r requirements.txt
python scripts/prepare_notebook.py notebooks/blind_denoising_final.ipynb work/run_notebook.ipynb
python -m jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 work/run_notebook.ipynb --output executed.ipynb --output-dir work
python scripts/extract_logs.py work/executed.ipynb logs_rerun
python scripts/make_tables.py --logs logs_rerun --out results_rerun
echo "Done. Compare results_rerun/main_tables_regenerated.md with results/results.md (seed 42; GPU non-determinism can move PSNR by a few hundredths of a dB)."
