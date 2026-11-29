# Results — 52 held-out SIDD-CC validation blocks (9 physical scenes; train 158 pairs / dev 20 / val 52) + DND (official server)

All SIDD-CC numbers are 8-bit sRGB PSNR/SSIM from one shared metric function. DND numbers come ONLY from the official DND server.

## Table 1 — SIDD-CC held-out validation (the proposal's four methods)
| Method | PSNR 8-bit (dB) | PSNR float | SSIM |
|---|---:|---:|---:|
| Noisy input | 29.213 | 29.213 | 0.5898 |
| BM3D (blind sigma x tuned scale 8.0) | 37.950 | 38.008 | 0.9352 |
| DnCNN (public pretrained, KAIR) | 35.111 | 35.138 | 0.8630 |
| Residual U-Net (ours) | 40.872 | 40.983 | 0.9526 |

### Supplementary
| Method | PSNR 8-bit (dB) | PSNR float | SSIM |
|---|---:|---:|---:|
| BM3D (oracle sigma, uses GT) | 33.100 | 33.119 | 0.7909 |
| BM3D (blind, untuned) | 29.664 | 29.673 | 0.6130 |
| Residual U-Net + 8x TTA | 41.099 | 41.217 | 0.9554 |
| DnCNN-BN trained by us (**FAILED convergence gate, 30.096 dB — excluded from all conclusions**) | 30.096 | 30.105 | 0.6420 |

## O2 — margins on SIDD-CC (8-bit PSNR; criterion: U-Net >= +1.0 dB over BM3D) — MET
- U-Net minus BM3D (blind sigma x tuned scale): **+2.921 dB**; wins 52/52; 95% CI over blocks [+2.51, +3.35], over scenes [+2.26, +3.60]
- U-Net minus BM3D (oracle sigma): +7.771 dB; wins 52/52; CI blocks [+6.93, +8.63], scenes [+5.72, +9.26]
- U-Net minus DnCNN (public): +5.761 dB; wins 52/52; CI blocks [+5.12, +6.42], scenes [+4.37, +6.74]
- U-Net minus Noisy: +11.658 dB; wins 52/52; CI blocks [+10.66, +12.68], scenes [+9.11, +13.48]
- DnCNN (public) minus BM3D: -2.840 dB; wins 0/52; CI blocks [-3.21, -2.48], scenes [-3.50, -1.88]
- BM3D minus Noisy: +8.737 dB; wins 52/52
- Full-resolution 8-bit PSNR over all pixels: Noisy 28.561, Residual U-Net 40.552, DnCNN (public) 34.303 (BM3D omitted: too slow at 12 MP)

## O4 — PSNR by measured noise level (4 equal groups of 13 blocks by std(noisy - clean); Q1 lowest)
| Group | noise std | Noisy | BM3D | DnCNN (public) | U-Net | U-Net minus BM3D | DnCNN minus BM3D |
|---|---|---:|---:|---:|---:|---:|---:|
| Q1 | 0.0103-0.0246 | 34.488 | 41.704 | 39.242 | 43.461 | +1.758 | -2.462 |
| Q2 | 0.0250-0.0327 | 30.576 | 38.819 | 36.783 | 41.031 | +2.212 | -2.036 |
| Q3 | 0.0327-0.0415 | 28.285 | 38.147 | 34.837 | 41.732 | +3.585 | -3.310 |
| Q4 | 0.0415-0.1302 | 23.505 | 33.132 | 29.581 | 37.262 | +4.130 | -3.551 |

The U-Net's margin over BM3D grows with the noise level of the input.

## O3 / Arms B, C — DND (official server, sRGB) — Table 2
| Method | SIDD-CC PSNR | SIDD-CC margin over BM3D | DND PSNR (server) | DND SSIM (server) | DND margin over BM3D |
|---|---:|---:|---:|---:|---:|
| Noisy input | 29.213 | -8.737 | not submitted | not submitted | n/a |
| BM3D (blind sigma x tuned scale 8.0) | 37.950 | 0.000 | 37.630 | 0.9342 | 0.000 |
| DnCNN (public pretrained, KAIR) | 35.111 | -2.840 | 32.429 | 0.7896 | -5.200 |
| Residual U-Net (ours) | 40.872 | +2.921 | 39.285 | 0.9492 | +1.655 |

**Arm C (headline):** the U-Net's margin over BM3D is **smaller on unseen cameras (+1.66 dB on DND) than on SIDD-CC (+2.92 dB)** but remains positive, i.e. the advantage of real-noise training largely survives the change of cameras. This matches the direction declared in advance. DnCNN (public) is below BM3D on both sets.
Server runtimes (whole 1000-crop set, incl. I/O, Kaggle T4 GPU / 4 CPU cores): BM3D 334.5 min (~20 s per crop), DnCNN 5.9 min, U-Net 6.4 min.

## O5 — failure analysis
- SIDD-CC: the 12 cases with the smallest U-Net margin over BM3D (margins +0.27 to +1.79 dB; the U-Net still wins all 12). Heuristic category counts: over-smoothing / texture loss 8, structured artefacts 4 (the other two predefined categories did not occur under the heuristic rules; labels are heuristic, verify by eye).
- DND: qualitative panel (`figure3b_dnd_qualitative.png`); cases chosen with a fixed random seed, no ground truth, labels assigned by visual inspection.

## Setup / training
Residual U-Net: 1,928,483 parameters, 21,500 iterations (~75 min on one T4), one seed; dev PSNR (EMA) 41.21. BM3D scale grid on held-out dev patches: {1.0: 30.05, 1.5: 30.71, 2.0: 31.60, 2.5: 32.69, 3.0: 33.91, 4.0: 36.26, 5.0: 37.74, 6.0: 38.40, 8.0: 38.78}; chosen scale 8.0. BM3D runtime 6.8 s per 256x256 block (1 core).

## Disclosures / limitations (state these in the report)
1. SIDD-CC subset with our own scene-level split (158/20/52 pairs; 25/5/9 scenes) was used instead of SIDD-Medium with the official validation split.
2. The BM3D scale chosen (8.0) is the largest value in the grid and the dev curve was still rising (38.40 at 6.0, 38.78 at 8.0), so the BM3D baseline may be slightly under-tuned; the same scale was used on DND. The curve is flattening (+0.37 dB from 6.0 to 8.0), so further tuning is expected to change BM3D by a small amount, but this is an extrapolation, not a measured result. Our blind-sigma BM3D scores 37.63 dB on DND, above the 34.51 dB published for BM3D, so it is a strong baseline.
3. The in-house DnCNN-BN baseline did not converge in this run (convergence gate failed, 30.1 dB) and is not used; the proposal's DnCNN row is the public KAIR model, trained by its authors on synthetic Gaussian noise, so it is not an architecture-controlled comparison.
4. One model, one seed; confidence intervals reflect sampling of test blocks/scenes only.
5. The optional 4th DND submission (noisy input) was not made, so there is no DND margin over the noisy input.
6. Local SSIM and the server's SSIM may differ in implementation; they are never compared with each other. Absolute PSNR is not compared across SIDD-CC and DND; only margins are.
7. Only sRGB images are used (no raw-domain conclusions).
8. DND outputs were bundled with an equivalent re-implementation of the kit's bundling (same format: `Idenoised`, `israw=False`, `eval_version`), because the kit's loop calls the denoiser 4x per crop and breaks on current numpy; the server accepted and scored the files. The denoised crops are float32 in [0,1] from a single forward pass (no TTA).
9. DND server scores were typed in by hand from the submission page: U-Net 39.285 / 0.9492, BM3D 37.6297 / 0.9342, DnCNN 32.4294 / 0.7896.
