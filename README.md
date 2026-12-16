# Can You Still Read the Meme?

**A Comparative Analysis of Reaction, Multi-Panel, and Text-Heavy Memes Using Truncated Singular Value Decomposition**

MATH 176 · Numerical Analysis I · University of the Philippines Mindanao<br>
First Semester, Academic Year 2026–2027

[Notebook](MemeSVD.ipynb) · [Final report](MemeSVD_FINAL_REPORT.pdf) · [Reconstruction gallery (PDF)](MemeSVD_Gallery.pdf) · [Dataset](dataset/DATASET.md) · [Results](#results)

## Overview

How many singular components does it take to preserve a meme’s visual structure? We selected 30 images each from reaction, multi-panel, and text-heavy memes, favoring images that lost the least area in a square center crop. We converted the 90 selected images to 512 × 512 grayscale references.

We reconstructed each image with truncated singular value decomposition (SVD) at ranks 1–255 and compared it with bilinear downsampling and upsampling at 10 comparable storage budgets. Relative Frobenius error measured global pixel differences, and the Structural Similarity Index Measure (SSIM) measured local image fidelity. Human readability would require a separate evaluation.

## Results

**Multi-panel memes had the highest median minimum rank at all three SSIM targets.** At the primary target of 0.90, their median minimum rank was about 42% higher than for reaction memes and 46% higher than for text-heavy memes.

| Category | Median rank at SSIM 0.80 | At 0.90 | At 0.95 | Median storage savings at 0.90 |
| --- | ---: | ---: | ---: | ---: |
| Reaction | 24.5 | 50.5 | 73 | 80.25% |
| Multi-panel | 40.5 | 71.5 | 100 | 72.04% |
| Text-heavy | 16 | 49 | 75 | 80.84% |

*Ranks are medians of each image’s first qualifying rank. Storage savings count equal-precision scalars relative to the full grayscale matrix.*

- **High retained energy often came before high structural similarity.** At the first rank retaining at least 99% of squared singular-value energy, 80 of 90 images still scored below SSIM 0.90.
- **Bilinear resampling led on SSIM at smaller budgets.** It scored higher on 78 of 90 images at the rank-25 budget. Rank 100 was the first tested budget where SVD won a majority (51 of 90). At rank 200, SVD won all 90 comparisons.

![Standardized reaction, multi-panel, and text-heavy memes alongside SVD reconstructions at ranks 5, 25, 50, and 100, with SSIM scores](output/06_experimental_results/figures/representative_reconstructions.png)

*Each example has a minimum rank at SSIM 0.90 close to its category median.* [Comparison grids for all 90 images](SVD_Comparisons/)

[Category results](output/06_experimental_results/figures/paper_figure_1_reconstruction.png) · [Energy and baseline comparisons](output/06_experimental_results/figures/paper_figure_2_comparison.png) · [Summary tables](output/06_experimental_results/tables/) · [Per-image data](output/06_experimental_results/data/)

## Reproduce the experiment

Use Python 3.12.14 with the pinned dependencies to reuse the included experiment cache. From the repository root on macOS or Linux, run the following commands.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-jupyter.txt
python -m ipykernel install --sys-prefix --name math176-memesvd --display-name "Python 3.12 (MATH 176)"
jupyter lab
```

On Windows PowerShell, create the environment with `py -3.12 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`, then continue with the installation and launch commands.

Open [MemeSVD.ipynb](MemeSVD.ipynb), select **Python 3.12 (MATH 176)**, and run all cells. The notebook prepares the images and validates the cached metrics by default. To recalculate all metrics, set `RUN_FULL_EXPERIMENT = True` in Part 8, restart the kernel, and run all cells.

## Authors

- Brian Benedict de Castro (3-BSDS)
- Maryselle Sales (3-BS AMAT)
- Allexus Angello Gulleban (3-BSDS)
