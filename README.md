
# MATH 176 Mini Project

Two numerical analysis notebooks with saved outputs and the source images for the meme study. The original meme study notebook is archived separately.

- [MATH176_Python_Pilots.ipynb](MATH176_Python_Pilots.ipynb) explores interpolation for a ball bounce, low-rank approximations for rotated pixel art, and curve fitting for coffee cooling. The notebook generates its own inputs.
- [MemeSVD.ipynb](MemeSVD.ipynb) develops the meme study in phases. It prepares the balanced 90-image dataset, demonstrates SVD by hand on a small matrix, and verifies a full SVD of one standardized meme.
- [MemeSVD_prototype.ipynb](MemeSVD_prototype.ipynb) preserves the original experiment and its saved outputs. Rerunning the prototype requires `experiment.py` and the full `results/` directory. Its rebuild option also requires `run.py`. Those companion files are absent from this checkout.

## Set up the environment

From the project root, create a Python 3.12 environment and install the dependencies.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name math176-python-pilots --display-name "Python 3.12 (MATH 176)"
```

Open the notebooks from the project root and select `.venv/bin/python` as the kernel. For a local browser interface, install JupyterLab in the active environment with `python -m pip install jupyterlab`, then run `jupyter lab` and choose **Python 3.12 (MATH 176)**.

## Prepare the meme images

The three `*_memes/` directories contain the source images. Running `MemeSVD.ipynb` from a fresh kernel generates the selection manifest and lossless PNGs in `results/phase1/`. To generate the preprocessing outputs independently, run this command from the project root.

```sh
python prepare.py --data . --out results/phase1
```

The script selects the 30 closest-to-square images per category and writes 512 × 512 grayscale PNGs to `results/phase1/squares/` and the selection manifest to `results/phase1/selection.csv`. The notebook also records the original filename and format as separate manifest columns.
