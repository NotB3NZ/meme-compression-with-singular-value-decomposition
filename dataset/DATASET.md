# Meme image dataset

The study uses 95 third-party internet images collected for a MATH 176 numerical analysis project. The three categories were assigned manually according to dominant characteristics.

| Category | Original images | Collected | Selected |
| --- | --- | ---: | ---: |
| Reaction | [reaction_memes](../reaction_memes/) | 32 | 30 |
| Multi-panel | [multipanel_memes](../multipanel_memes/) | 31 | 30 |
| Text-heavy | [text_memes](../text_memes/) | 32 | 30 |
| Total | | 95 | 90 |

## Selection and preprocessing

[prepare.py](../prepare.py) applies EXIF orientation and composites transparency over white to produce RGB images. For an oriented image of width `w` and height `h`, the square crop removes the fraction `abs(w - h) / max(w, h)` of the area. Within each category, the script orders candidates by this exact fraction, then by filename, and selects the first 30.

Selected images receive IDs `R01`–`R30`, `M01`–`M30`, or `T01`–`T30` in selection order. The script center-crops each selected image to a square of side `min(w, h)`, converts it to Pillow grayscale mode `L`, and resizes it to 512 × 512 with Lanczos resampling. The original files remain in the three source folders. Part 2 of [MemeSVD.ipynb](../MemeSVD.ipynb) writes the [selection manifest](../results/phase1/selection.csv) and regenerates the processed PNGs in `results/phase1/squares/`. The notebook uses those 90 grayscale images as the reference matrices for the experiment.

## Source records

The UTF-8 [dataset source manifest](dataset_sources.csv) covers all 95 originals. `original_path` is relative to the repository root and distinguishes identical filenames in different folders. `selected` is 1 for the analytical sample. `image_id` is blank for the five excluded originals.

- `source_url` records a direct download location, including two Google Images thumbnail locations.
- `source_page_url` is reserved for a verified image-specific page and is blank throughout this collection. `source_referrer_url` holds the recorded site homepage where available.
- `attribution_status` records whether a download location was recovered. Creator attribution has not been verified. The missing source record is `M06` (`multipanel_memes/download.png`).

Of the 95 originals, 94 have a recorded download URL. Of the 90 selected images, 89 have one. The manifest preserves public download locations and recorded homepage references from the originals’ macOS download metadata. It omits unrelated query parameters and local metadata. Notebook execution uses the original image files and relative project paths, so it works independently of the download metadata.

The collected images are third-party materials. Download locations do not establish creator identity or redistribution permission. The project grants no license for these images.
