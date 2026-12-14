
# MATH 176 Mini Project

Two numerical analysis notebooks with saved outputs and the source images for the meme study.

- [MATH176_Python_Pilots.ipynb](MATH176_Python_Pilots.ipynb) explores interpolation for a ball bounce, low-rank approximations for rotated pixel art, and curve fitting for coffee cooling. The notebook generates its own inputs.
- [MemeSVD.ipynb](MemeSVD.ipynb) compares truncated SVD and bilinear resizing across 90 meme images. The saved outputs show the study results. Rerunning its cells requires `experiment.py` and the full `results/` directory. Its rebuild option also requires `run.py`. Those companion files are absent from this checkout.

## Set up the environment

From the project root, create a Python 3.12 environment and install the dependencies.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name math176-python-pilots --display-name "Python 3.12 (MATH 176)"
```

Open the pilots notebook in a notebook editor and select `.venv/bin/python` as the kernel. For a local browser interface, install JupyterLab in the active environment with `python -m pip install jupyterlab`, then run `jupyter lab` and choose **Python 3.12 (MATH 176)**.

## Prepare the meme images

The three `*_memes/` directories contain the source images. Run the preprocessing script from the project root.

```sh
python prepare.py --data . --out results
```

The script selects the 30 closest-to-square images per category and writes 512 × 512 grayscale PNGs to `results/squares/` and the selection manifest to `results/selection.csv`.
