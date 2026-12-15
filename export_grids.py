"""From the project root, run python export_grids.py (after notebook preprocessing).
Optional flags: --project PATH --out PATH --workers 3. No notebook files are edited.
"""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import io
import os
from pathlib import Path

for var in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

RANKS = (1, 5, 10, 15, 25, 50, 75, 100, 150, 200)
FOLDERS = {"R": "Reaction", "M": "Multi-panel", "T": "Text-heavy"}
plt.rcParams.update({"figure.dpi": 105, "font.size": 10, "axes.titlesize": 10})


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ssim_metric(x):
    """Match the experiment's 7 by 7 valid-window sample moments."""
    def mean(v):
        return uniform_filter(v, 7)[3:-3, 3:-3]
    mu = mean(x)
    var = (49/48) * (mean(x*x) - mu**2)
    c1, c2 = (0.01*255)**2, (0.03*255)**2

    def score(y):
        nu = mean(y)
        vy = (49/48) * (mean(y*y)-nu**2)
        cov = (49/48) * (mean(x*y)-mu*nu)
        return np.mean((2*mu*nu+c1)/(mu**2+nu**2+c1) * ((2*cov+c2)/(var+vy+c2)))
    return score


def grid(task):
    root, out, row, ref = task
    code = row['id']
    with Image.open(root / 'results' / 'phase1' / 'squares' / f'{code}.png') as source:
        if source.mode != 'L' or source.size != (512,512) or sha256(source.tobytes()).hexdigest()!=row['gray_sha256']:
            raise ValueError(f'{code} does not match the selection manifest')
        a = np.asarray(source,dtype=np.float64)
    u,s,vt = np.linalg.svd(a,full_matrices=False)
    norm = np.linalg.norm(a)
    score = ssim_metric(a)
    images = [('Original',a)]
    differences = []
    for k in RANKS:
        raw = (u[:,:k]*s[:k]) @ vt[:k,:]
        pixels = np.clip(raw,0,255)
        err = np.linalg.norm(raw-a)/norm
        sim = score(pixels)
        expected = ref[k]
        np.testing.assert_allclose([err,sim],expected,atol=1e-10,rtol=0,
                                   err_msg=f'{code} at rank {k}')
        differences.append(np.abs(np.array([err,sim])-expected))
        images.append((f'Rank {k}',pixels))
    fig, axes = plt.subplots(3,4,figsize=(10.3,8.0),layout='constrained')
    try:
        for ax,(title,pixels) in zip(axes.flat,images):
            ax.imshow(pixels,cmap='gray',vmin=0,vmax=255,interpolation='nearest',aspect='equal')
            ax.set_title(title)
            ax.set_axis_off()
        axes.flat[-1].set_visible(False)
        buf = io.BytesIO()
        fig.savefig(buf,dpi=300,bbox_inches='tight',facecolor='white',transparent=False,format='png',
                    pil_kwargs={'compress_level':1})
    finally:
        plt.close(fig)
    buf.seek(0)
    relative = f'{FOLDERS[code[0]]}/{code}.png'
    # Store the rendered grayscale figure once per pixel instead of repeating RGB channels.
    with Image.open(buf) as rendered:
        rendered.convert("L").save(out/relative,dpi=(300,300),compress_level=4)
    return [code,row['category'],row['source'],relative], np.max(differences,axis=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',type=Path,default=Path('.'))
    parser.add_argument('--out',type=Path,default=Path('output/07_reconstruction_grids'))
    parser.add_argument('--workers',type=int,default=3)
    options=parser.parse_args()
    root,out = options.project,options.out
    for name in FOLDERS.values():
        (out/name).mkdir(parents=True,exist_ok=True)
    rows = read_csv(root/'results/phase1/selection.csv')
    chosen = {r['id']:r for r in rows if int(r['selected'])}
    codes = [f'{prefix}{i:02d}' for prefix in FOLDERS for i in range(1,31)]
    if set(chosen)!=set(codes):
        raise ValueError('Expected the published selection of 30 images per category.')
    refs = {key:{} for key in codes}
    for row in read_csv(root/'output/06_experimental_results/data/reconstruction_metrics.csv'):
        k=int(row['rank'])
        if k in RANKS:
            refs[row['image_id']][k] = [float(row['relative_frobenius_error']),float(row['ssim'])]
    tasks = [(root,out,chosen[code],refs[code]) for code in codes]
    records, checks = [], []
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        for i,(record,diff) in enumerate(pool.map(grid,tasks),1):
            records.append(record)
            checks.append(diff)
            if i%10==0:
                print(f'{i}/{len(codes)} grids validated',flush=True)
    with (out/'index.csv').open('w',encoding='utf-8',newline='') as f:
        output=csv.writer(f)
        output.writerow(['image_id','category','source','grid'])
        output.writerows(records)
    print('Maximum absolute differences in relative error and SSIM:',np.max(checks,axis=0))

if __name__=='__main__':
    main()
