# Blind Denoising of Real Sensor Noise — CS-UCS532 P01 (Open Challenge)

**Problem statement (P01):** Real camera noise is signal-dependent, not the Gaussian kind textbooks assume. Train on real noisy-clean pairs, then see whether it survives a second, unseen camera.
Author (individual submission): Ananya Yadav, Roll No. 1024030299. Proposal: `docs/proposal.pdf`. Report: `docs/report.pdf`. Slides: `docs/slides.pptx`.
Repo: https://github.com/ananya01-code/Blind_Denoising

## Problem
Compare four methods with identical metric code: noisy input, BM3D (automatic noise estimate x one tuned global scale), the public pretrained DnCNN (KAIR `dncnn_color_blind`), and a small residual U-Net trained by us on real SIDD sRGB pairs. Evaluated in-camera (SIDD-CC held-out scenes) and cross-camera (DND, scored by the official server), reported as margins over BM3D and split by measured noise level.

## Data
| Data | Link | What was used |
|---|---|---|
| SIDD-CC (sRGB, a SIDD subset) | https://huggingface.co/datasets/MhdMohammadi/SIDD-CC (downloaded automatically by the notebook) | 230 noisy/clean pairs, 39 physical scenes. **Our own split by scene (stratified by camera):** train 158 pairs / 25 scenes, dev 20 / 5, validation 52 / 9 (seed 42 / 43). Not the official SIDD-Medium/validation split. |
| DND benchmark (sRGB) | https://noise.visinf.tu-darmstadt.de/ | 50 images x 20 crops of 512x512, scored only by the official server |
Original datasets: SIDD (Abdelhamed et al., CVPR 2018), DND (Plötz & Roth, CVPR 2017). No data or checkpoints are stored in this repo.

## Reproduce the main table (one command)
```bash
pip install -r requirements.txt      # (run_all.sh does this too)
bash run_all.sh                      # FULL re-run: needs an NVIDIA GPU + internet, ~3 h on a Kaggle T4 -> results_rerun/
bash run_all.sh --from-logs          # regenerates the same tables in seconds from the committed logs/ (no GPU)
```
`run_all.sh` executes `notebooks/blind_denoising_final.ipynb` (DND part removed, see below), extracts the printed logs and rebuilds Table 1, the margins and the noise-level table. **Seeds are fixed (seed 42; split seeds 42/43; `configs/config.json`) and the configuration is written once at the top of the notebook.** `run_all.sh` prints the seeds first (`logs/seeds_from_config.txt`). Note: the original Kaggle run did not print the seed; the print was added to notebook section 1 afterwards, so the committed run logs in `logs/cell*.txt` do not contain it. The seed is recorded in `configs/config.json`. GPU non-determinism can move PSNR by a few hundredths of a dB.
**DND scores cannot be recomputed offline:** they come only from the official server. The DND outputs are produced by section 15 of the notebook (needs the DND files `info.mat` + `images_srgb/`, a DND account, and the submission kit); the server scores we obtained are in `results/dnd_server_scores.json` and the screenshot `results/dnd_server_scores.png`.

## Hardware and runtime (Kaggle, Tesla T4 16 GB, 4 CPU cores, PyTorch 2.11.0+cu130, Python 3.13)
Pool build 1.7 min · BM3D tuning + 3 BM3D runs on 52 blocks ~16 min (7 s per 256x256 block per core) · U-Net training 75 min (21,500 iterations) · full-resolution check 18 min · DND outputs: U-Net 6.4 min, DnCNN 5.9 min, BM3D 334.5 min (1000 crops).

## Results (SIDD-CC held-out validation: 52 blocks, 9 scenes; 8-bit sRGB PSNR)
| Method | PSNR (dB) | SSIM | DND PSNR (server) | DND SSIM (server) |
|---|---:|---:|---:|---:|
| Noisy input | 29.213 | 0.5898 | not submitted | not submitted |
| BM3D (blind sigma x tuned scale 8.0) | 37.950 | 0.9352 | 37.630 | 0.9342 |
| DnCNN (public pretrained, KAIR) | 35.111 | 0.8630 | 32.429 | 0.7896 |
| Residual U-Net (ours) | 40.872 | 0.9526 | 39.285 | 0.9492 |

U-Net minus BM3D: **+2.92 dB** on SIDD-CC (95% CI over blocks [+2.51, +3.35], over scenes [+2.26, +3.60], wins 52/52; criterion +1 dB: met) and **+1.66 dB on DND**, so the margin is smaller on unseen cameras, as declared in advance, and still positive. The margin grows with measured noise: +1.76 / +2.21 / +3.59 / +4.13 dB for noise groups Q1..Q4. Full details: `results/results.md`, tables in `results/`, figures in `results/figures/`, raw printed logs in `logs/`.

## Changes from the proposal (honest summary)
- **Gates passed:** metric unit tests, BM3D above noisy input, public DnCNN evaluated, U-Net trained and evaluated, +1 dB criterion evaluated, DND scores obtained for BM3D, DnCNN and U-Net.
- **Dataset change (most important):** the proposal planned SIDD-Medium (sRGB) for training and the official SIDD validation split for testing. We instead used SIDD-CC (a 230-pair SIDD subset on Hugging Face) with our own scene-level split (train 158 / dev 20 / validation 52 pairs). Reason: the SIDD-Medium download and training were not practical within the available Kaggle compute. Consequently "SIDD validation" in the proposal corresponds to "SIDD-CC held-out validation" here, and our SIDD numbers are not comparable with published SIDD benchmark scores.
- **Direction declared on 18 Oct:** (a) smaller margin on DND than in-camera and (b) larger margin for noisier inputs. Both held (+1.66 vs +2.92 dB; +1.76 to +4.13 dB). The hypothesis was not changed after seeing results.
- **BM3D tuning:** the chosen scale (8.0) is the largest in the grid and the dev curve was still rising, so BM3D may be slightly under-tuned (same scale used on DND).
- **Dropped / not done:** the optional 4th DND submission (noisy input); the DnCNN-BN baseline trained by us failed its convergence gate and is excluded from conclusions; NAFNet-S variant not run; one model, one seed.
- DND outputs were bundled with an equivalent re-implementation of the kit's bundler (same file format), because the kit's loop calls the denoiser 4x per crop and breaks on current numpy.

## Limitations
sRGB only; small subset and small network; one seed (CIs reflect test-block/scene sampling only); public DnCNN trained on synthetic noise so not an architecture-controlled comparison; local and server SSIM may differ; failure-type labels on SIDD-CC are heuristic and DND failure cases are qualitative.

## Extension (beyond the four required rows)
Supplementary, all from `logs/cell12_*.txt`: (i) BM3D noise-parameter ablation: blind untuned 29.664 dB, blind x tuned scale 37.950 dB, oracle sigma (uses GT) 33.100 dB; (ii) 8x test-time augmentation for the U-Net: 40.872 -> 41.099 dB; (iii) scene-level bootstrap CI (9 scenes) next to the block-level CI; (iv) a negative result: the DnCNN-BN we trained ourselves failed its convergence gate (30.096 dB) and is excluded.

## Contribution statement
Individual submission. Ananya Yadav (1024030299) did all of the work: data split, metric code and unit tests, BM3D tuning, U-Net implementation and training, DND bundling and submission, analysis, figures, report and slides (with the AI assistance declared below).

## Repository layout
`notebooks/` final notebook (with outputs) · `scripts/` log extraction, headless-run preparation, table regeneration · `configs/config.json` · `logs/` printed outputs of the final run · `results/` final tables and figures · `docs/` proposal, report, slides.

## Credits (reused code, weights, data)
- SIDD dataset (Abdelhamed, Lin, Brown, CVPR 2018) via the Hugging Face copy `MhdMohammadi/SIDD-CC`.
- DND dataset, benchmark server and submission kit (Plötz & Roth, CVPR 2017).
- BM3D: Python package `bm3d` (pip) — Dabov et al., IEEE TIP 2007.
- DnCNN: pretrained `dncnn_color_blind.pth` and network definition from KAIR (https://github.com/cszn/KAIR, Zhang et al.) — Zhang et al., IEEE TIP 2017. Not retrained.
- U-Net family: Ronneberger et al. 2015; our residual U-Net is written by us in the notebook.
- scikit-image (SSIM, sigma estimation), PyTorch, NumPy, SciPy, h5py, joblib, matplotlib, pandas.

## AI declaration
An AI assistant (Claude, Anthropic) was used during this project to help write and debug the notebook code and helper scripts, to help interpret results, and to help draft this README and the report. All experiments were run by me and every reported number comes from the logs in this repository.
