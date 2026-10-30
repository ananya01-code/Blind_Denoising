
# Blind Denoising of Real Sensor Noise

## Objective

Train a residual U-Net on real sensor noise from SIDD-Medium and evaluate its performance against noisy input, BM3D, and DnCNN.

## Evaluation

- SIDD validation: PSNR and SSIM
- DND: Cross-camera evaluation through the official evaluation server
- Noise-level ablation
- Failure-case analysis

## Project Structure

- data/: datasets (not tracked by Git)
- notebooks/: experiments
- src/: reusable code
- tests/: code checks
- reports/: result tables and analysis
- outputs/: generated outputs (not tracked by Git)
- checkpoints/: model weights (not tracked by Git)

## Reproducibility

Commands and environment details will be added after the experimental pipeline is established.
