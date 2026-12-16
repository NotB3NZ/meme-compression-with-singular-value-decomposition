# Can You Still Read the Meme?

**A Comparative Analysis of Reaction, Multi-Panel, and Text-Heavy Memes Using Truncated Singular Value Decomposition**

**MATH 176 — Numerical Analysis I**<br>
University of the Philippines Mindanao<br>
First Semester, Academic Year 2026–2027

This project compares how reaction, multi-panel, and text-heavy memes respond to low-rank approximation. It measures how many singular components are needed to preserve image structure and compares truncated SVD with bilinear resampling at comparable storage budgets.

[Complete Notebook](MemeSVD.ipynb) · [Dataset Documentation](dataset/DATASET.md) · [Experimental Results](#key-experimental-findings) · [Installation Instructions](#installation-and-reproducibility) · [Final Report](#MemeSVD_FINAL_REPORT.pdf)

![Standardized examples R12, M02, and T19 with SVD reconstructions at ranks 5, 25, 50, and 100 and a labeled SSIM score for each reconstruction](output/06_experimental_results/figures/representative_reconstructions.png)

*Each row shows one standardized meme and four reconstructions. The example in each category was selected because its minimum rank at SSIM 0.90 was closest to its category median.*

## Overview

A grayscale image is a matrix of pixel intensities. A low-rank representation can use fewer numbers than that matrix by retaining only the leading components of its singular value decomposition (SVD). Reaction memes emphasize expressions or gestures, multi-panel memes divide the frame into distinct regions, and text-heavy memes often rely on lettering. These structures can place different demands on an approximation. Global pixel error and local structural similarity offer two ways to judge what the reconstruction preserves.

> How does the compressibility of reaction, multi-panel, and text-heavy memes differ under Truncated Singular Value Decomposition?

## Research Objectives

1. Analyze the singular value decay patterns of the three meme categories.
2. Compare their reconstruction accuracy at varying approximation ranks.
3. Determine the minimum rank required to achieve predefined image quality thresholds.
4. Evaluate their compression efficiency against a baseline method.

## Dataset

The collection was assembled manually and grouped by dominant visual characteristics. A multi-panel image may also contain substantial text, so category labels describe the emphasis of an image.

| Category | Collected | Selected |
| --- | ---: | ---: |
| Reaction | 32 | 30 |
| Multi-panel | 31 | 30 |
| Text-heavy | 32 | 30 |
| **Total** | **95** | **90** |

Preprocessing validates the source files, corrects orientation, and composites transparency over white. Within each category, it selects the 30 images that would lose the smallest proportion of area in a square center crop, breaking ties by filename. Each selected image is center-cropped, converted to grayscale, resized to 512 × 512 with Lanczos resampling, and converted to a `float64` matrix for computation.

![M28 shown as a 736 by 835 original, a square center crop, a grayscale crop, and a standardized 512 by 512 image](output/01_dataset_preparation/preprocessing_pipeline.png)

*Preprocessing for M28, from the original image to the standardized grayscale reference. The lowest caption line falls outside the center crop.*

The [dataset notes](dataset/DATASET.md), [source manifest](dataset/dataset_sources.csv), and [selection manifest](results/phase1/selection.csv) record provenance and preprocessing. Download URLs are available for 94 of 95 collected images and 89 of 90 selected images. `M06` has no recorded download source. These third-party images were collected for the study. Creator identity and redistribution permission remain unverified.

## Mathematical Methodology

For an image matrix $A\in\mathbb{R}^{m\times n}$, the SVD is $A=U\Sigma V^{\mathsf T}$. The columns of $U$ and $V$ are the left and right singular vectors. The diagonal of $\Sigma$ contains the nonnegative singular values in descending order. Keeping the leading $k$ components gives

$$
A_k=U_k\Sigma_kV_k^{\mathsf T}=\sum_{i=1}^{k}\sigma_i u_i v_i^{\mathsf T}.
$$

The Eckart–Young–Mirsky theorem gives the best approximation of rank at most $k$ in the Frobenius norm. For $r=\operatorname{rank}(A)$, the error comes from the discarded singular values.

$$
\min_{\operatorname{rank}(B)\le k}\lVert A-B\rVert_F
=\lVert A-A_k\rVert_F
=\left(\sum_{i=k+1}^{r}\sigma_i^2\right)^{1/2}.
$$

This guarantee applies to Frobenius error under a rank constraint. Structural similarity and comparisons with a different representation at a comparable storage budget require separate evaluation.

The dense matrix stores $S_{\mathrm{original}}=mn$ scalars. The retained factors store $S_{\mathrm{SVD}}=mk+k+kn=k(m+n+1)$, using only the diagonal entries of $\Sigma_k$. For a 512 × 512 image, strict storage savings require $1025k<262{,}144$, so the study evaluates ranks 1 through 255. This model assumes equal precision per scalar and excludes encoding overhead. The [complete notebook](MemeSVD.ipynb) gives the derivations and numerical checks.

## Experimental Design and Evaluation

The experiment treats each image as the observational unit. Reconstructions at different ranks are repeated evaluations of that image. The method comparison pairs SVD and bilinear results for the same image at each tested budget.

| Setting | Value |
| --- | --- |
| Dataset size and categories | 90 images, 3 categories |
| Dimensions and computation | 512 × 512, `float64` |
| Complete approximation ranks | 1 through 255 |
| Selected comparison ranks | 1, 5, 10, 15, 25, 50, 75, 100, 150, 200 |
| SSIM thresholds | 0.80, **0.90 (primary)**, 0.95 |
| Baseline | Bilinear downsampling and reconstruction |
| SVD reconstruction evaluations | 22,950 |
| Paired baseline comparisons | 900 |

| Metric | What it measures | Desired direction |
| --- | --- | --- |
| Relative Frobenius error $E_k$ | Global reconstruction error divided by the original matrix norm | Lower |
| Retained energy $\eta_k$ | Fraction of squared singular-value energy retained | Higher |
| Structural Similarity Index Measure (SSIM) | Agreement of luminance, contrast, and structure across local windows | Higher |
| Compression ratio | Original scalar count divided by retained scalar count | Higher |
| Theoretical storage reduction | Percentage of original scalars saved | Higher |

For truncated SVD, $\eta_k=1-E_k^2$, so the energy and error metrics describe the same squared matrix magnitude from complementary perspectives. The experiment computes Frobenius error on raw reconstructions and SSIM after clipping intensities to $[0,255]$. It uses uniform 7 × 7 windows and averages across valid window positions.

$$
k^*(\tau)=\min\left\{k\in\{1,\ldots,255\}:\operatorname{SSIM}\bigl(A,\operatorname{clip}(A_k,0,255)\bigr)\ge\tau\right\}.
$$

The notebook searches every integer rank because SSIM can decrease between consecutive ranks. For the bilinear baseline, the largest square thumbnail within the SVD budget has side $d=\lfloor\sqrt{k(m+n+1)}\rfloor$. Bilinear interpolation downsamples to $d\times d$ and restores the original dimensions. The stored thumbnail uses $d^2$ scalars, which can leave some budget unused.

## Key Experimental Findings

### Compressibility Across Meme Categories

| Category | Median minimum rank at SSIM 0.80 | At 0.90 | At 0.95 | Median storage reduction at SSIM 0.90 |
| --- | ---: | ---: | ---: | ---: |
| Reaction | 24.5 | 50.5 | 73 | 80.25% |
| Multi-panel | 40.5 | 71.5 | 100 | 72.04% |
| Text-heavy | 16 | 49 | 75 | 80.84% |

Multi-panel memes had the highest median minimum rank at all three targets. At SSIM 0.90, their median rank was 41.6% higher than the reaction median and 45.9% higher than the text-heavy median, using each comparison category’s median as the denominator. Multi-panel memes also had the largest median normalized singular values at component indices 10–100 and the highest median relative Frobenius error across all evaluated ranks. The rank distributions overlap. The reaction and text-heavy median ordering reversed in the restricted preprocessing subsets, so that ordering is sensitive to the images included.

![Four panels showing category-level singular-value decay, relative Frobenius error, SSIM by rank, and boxplots of minimum rank at SSIM 0.90](output/06_experimental_results/figures/paper_figure_1_reconstruction.png)

*Curves show category medians and interquartile bands. The boxplots and points show each image’s first qualifying rank at SSIM 0.90.* [PDF](output/06_experimental_results/figures/paper_figure_1_reconstruction.pdf)

### Retained Energy and Structural Similarity

**80 of 90 images (88.89%)** were below SSIM 0.90 at their first rank retaining at least 99% of squared singular-value energy. That energy target guarantees $E_k\le 0.10$. Meeting an SSIM target depends on local image statistics. A global measure of squared intensity can give relatively little weight to a small edge or lettering detail that affects local structure.

| Category | Median 99% energy rank | Median SSIM at each image’s energy rank | Images at SSIM ≥ 0.90 |
| --- | ---: | ---: | ---: |
| Reaction | 19.5 | 0.77439 | 1 of 30 |
| Multi-panel | 27.5 | 0.77353 | 0 of 30 |
| Text-heavy | 11.5 | 0.78289 | 9 of 30 |

### Truncated SVD Versus Bilinear Interpolation

Bilinear resampling won more SSIM comparisons at the smallest tested budgets. Rank 100 was the first tested budget where SVD won for a majority of all images. At that budget the median of the per-image differences, SVD SSIM minus bilinear SSIM, was about **+0.00242**. The tested ranks locate the change in majority between sampled budgets.

| SVD-equivalent rank | SVD SSIM wins | Bilinear SSIM wins |
| ---: | ---: | ---: |
| 1 | 7 | 83 |
| 25 | 12 | 78 |
| 50 | 13 | 77 |
| 75 | 27 | 63 |
| 100 | 51 | 39 |
| 150 | 76 | 14 |
| 200 | 90 | 0 |

![Four panels showing SSIM at 99 percent retained energy, paired SSIM and relative-error differences, and metric agreement at each tested budget](output/06_experimental_results/figures/paper_figure_2_comparison.png)

*The paired differences show category medians and interquartile bands. Positive differences favor SVD. Agreement means that both metrics favor the same method for an image.* [PDF](output/06_experimental_results/figures/paper_figure_2_comparison.pdf)

### Numerical Accuracy and Structural Quality

At rank 50, relative error and SSIM favored different methods for 68 of 90 images. At rank 75, SVD had lower relative error for all 90, while bilinear resampling had higher SSIM for 63. SSIM also decreased by more than $10^{-12}$ at least once in 36 images. In `M16`, SSIM fell by about 0.06161 from rank 4 to rank 5 even as relative Frobenius error decreased. These observations make the choice of metric important when setting a quality target.

[All result figures](output/06_experimental_results/figures/) · [Aggregate tables](output/06_experimental_results/tables/)

## Repository Structure

```text
MemeSVD.ipynb                         # Main executed notebook
prepare.py                            # Dataset selection and preprocessing
requirements.txt
requirements-jupyter.txt
dataset/
├── DATASET.md
└── dataset_sources.csv
reaction_memes/
multipanel_memes/
text_memes/
results/phase1/
├── selection.csv                     # Tracked selection manifest
└── squares/                          # Generated locally and ignored by Git
output/
├── 01_dataset_preparation/
├── 02_singular_value_decomposition/
├── 03_truncated_svd/
├── 04_evaluation_metrics/
├── 05_baseline_comparison/
└── 06_experimental_results/
    ├── data/
    ├── figures/
    └── tables/
```

<details>
<summary>Historical notebooks</summary>

[Python Pilots](MATH176_Python_Pilots.ipynb) contains earlier exercises on interpolation, low-rank approximation, and curve fitting. The [archived prototype](MemeSVD_prototype.ipynb) retains its original outputs. Its runner scripts `experiment.py` and `run.py` and its original result files are absent from this checkout. Use `MemeSVD.ipynb` for the completed study.

</details>

## Installation and Reproducibility

### Prerequisites and clone

Use Git, **Python 3.12.14**, the pinned numerical dependencies, and a compatible Jupyter interface. The included cache checks the exact Python version, the NumPy, SciPy, and Pillow versions, and fingerprints of the inputs, preprocessing, and numerical methods. An independent clean-clone test on another platform is pending.

Clone from the configured GitHub origin. If GitHub requires authentication, use an account with access.

```sh
git clone https://github.com/NotB3NZ/meme-compression-with-singular-value-decomposition.git
cd meme-compression-with-singular-value-decomposition
```

### Create a virtual environment

**macOS/Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python --version
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

For cached execution, the final command should report `Python 3.12.14`. If you already have Python 3.12.14 installed alongside another 3.12 release, create the environment with the specific 3.12.14 interpreter.

### Install and run

With the environment active, choose [requirements.txt](requirements.txt) for an existing Jupyter-compatible interface, or [requirements-jupyter.txt](requirements-jupyter.txt) for a standalone local JupyterLab installation. The latter includes the core requirements.

```sh
# Core dependencies for an existing notebook interface
python -m pip install -r requirements.txt

# Alternatively, install the core dependencies and JupyterLab together
python -m pip install -r requirements-jupyter.txt
```

If you installed JupyterLab in this environment, register the kernel and launch it from the repository root.

```sh
python -m ipykernel install --sys-prefix --name math176-memesvd --display-name "Python 3.12 (MATH 176)"
jupyter lab
```

Open [MemeSVD.ipynb](MemeSVD.ipynb), select **Python 3.12 (MATH 176)**, and run all cells from a fresh kernel. In an existing interface, select the interpreter inside `.venv`. Part 2 calls [prepare.py](prepare.py) and generates the standardized images before evaluation. A separate preprocessing command is optional.

### Cached or full execution

- **Cached execution** uses the default `RUN_FULL_EXPERIMENT = False` in Part 8. It loads the five experimental CSVs and validates their structure, checksums, and configuration against the current data and settings. The notebook still runs its preprocessing, checks, summaries, and figure cells.
- **Full execution** uses `RUN_FULL_EXPERIMENT = True` in Part 8. Restart the kernel and run all cells to repeat the 90-image batch and regenerate the validated CSVs and configuration. The recorded batch took approximately 187 seconds in the original environment. Runtime depends on the hardware and software environment.

<details>
<summary>Troubleshooting</summary>

- **Version or import error.** Check `python --version` in the activated environment and install from the pinned requirements file.
- **Incorrect kernel.** Verify the notebook’s interpreter is the one in `.venv`, then restart it and rerun the notebook.
- **Invalid or stale cache.** Restore the recorded versions and inputs, or intentionally regenerate the cache in full mode.
- **Missing generated PNGs.** Start from the repository root and rerun Part 2 or run all cells.
- **Slow GitHub preview.** Open the downloaded notebook in a local Jupyter interface.

</details>

## Experimental Outputs

| File | Rows | Contents |
| --- | ---: | --- |
| [singular_values.csv](output/06_experimental_results/data/singular_values.csv) | 46,080 | Singular values, normalized values, and cumulative energy per image |
| [reconstruction_metrics.csv](output/06_experimental_results/data/reconstruction_metrics.csv) | 22,950 | Error, energy, SSIM, and theoretical storage by image and rank |
| [minimum_ranks.csv](output/06_experimental_results/data/minimum_ranks.csv) | 270 | First qualifying rank and metrics for each SSIM target |
| [baseline_comparison.csv](output/06_experimental_results/data/baseline_comparison.csv) | 900 | Paired metrics, thumbnail sizes, budget gaps, and method preferences |
| [image_summary.csv](output/06_experimental_results/data/image_summary.csv) | 90 | Source dimensions, preprocessing, numerical rank, and threshold ranks |

[Complete datasets](output/06_experimental_results/data/) · [Aggregate tables](output/06_experimental_results/tables/) · [Publication figures](output/06_experimental_results/figures/) · [Experimental configuration](output/06_experimental_results/data/experiment_config.json)

## Limitations

The study describes a small, manually selected dataset with overlapping category characteristics. Center cropping can remove captions, grayscale conversion discards color, and resizing can remove detail or introduce interpolated pixels. Evaluation uses the standardized images as references. The equal-precision storage model counts scalars. Measuring encoded file sizes would require a codec and a serialization scheme. Bilinear resampling is the sole baseline. Despite the title’s question, the measured outcome is structural preservation with SSIM. Human readability and comprehension were outside the scope of the study. Category summaries are descriptive. The [notebook](MemeSVD.ipynb) discusses these limitations in full.

## References and Acknowledgments

- Eckart, C., & Young, G. (1936). The approximation of one matrix by another of lower rank. *Psychometrika, 1*, 211–218. [DOI](https://doi.org/10.1007/BF02288367)
- Mirsky, L. (1960). Symmetric gauge functions and unitarily invariant norms. *The Quarterly Journal of Mathematics, 11*, 50–59. [DOI](https://doi.org/10.1093/qmath/11.1.50)
- Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). Image quality assessment: From error visibility to structural similarity. *IEEE Transactions on Image Processing, 13*, 600–612. [DOI](https://doi.org/10.1109/TIP.2003.819861)

The experiment uses Python, NumPy, SciPy, Pillow, Matplotlib, and Jupyter. See Part 11 of the [notebook](MemeSVD.ipynb) for the complete academic and software bibliography. The meme images are third-party materials, with available download records documented in the [source manifest](dataset/dataset_sources.csv).

## Authors

(1) Brian Benedict de Castro [3-BSDS]
(2) Maryselle Sales [3-BS AMAT]
(3) Allexus Angello Gulleban  [3-BSDS]
