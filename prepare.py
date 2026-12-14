"""Select the 30 closest-to-square images per class and save lossless study inputs."""
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageOps

GROUPS = {"Reaction": "reaction_memes", "Multi-panel": "multipanel_memes",
          "Text-heavy": "text_memes"}
SIZE = 512
PER_GROUP = 30
FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def square_box(width, height):
    """Pillow uses exclusive right and bottom bounds. Extra odd pixel goes there."""
    side = min(width, height)
    left, top = (width - side) // 2, (height - side) // 2
    return (left, top, left + side, top + side)


def load_original(path):
    with Image.open(path) as image:
        oriented = ImageOps.exif_transpose(image).convert("RGBA")
        background = Image.new("RGBA", oriented.size, "white")
        return Image.alpha_composite(background, oriented).convert("RGB")


def candidates(folder):
    if not folder.is_dir():
        raise FileNotFoundError(f"Missing input directory: {folder}")
    items = []
    for path in folder.iterdir():
        if path.name.startswith(".") or path.suffix.lower() not in FORMATS:
            continue
        w, h = load_original(path).size
        # This fraction is the share of original pixels a square crop removes.
        loss = Fraction(abs(w - h), max(w, h))
        items.append((loss, path.name, w, h))
    if len(items) < PER_GROUP:
        raise ValueError(f"Found {len(items)} files in {folder}, need {PER_GROUP}.")
    return sorted(items)  # exact ratio, then filename for ties


def prepare(data, out):
    data, out = Path(data), Path(out)
    directory = out / "squares"
    directory.mkdir(parents=True, exist_ok=True)
    seen, records = {}, []
    for group, folder in GROUPS.items():
        for order, (loss, name, w, h) in enumerate(candidates(data / folder), 1):
            path = data / folder / name
            selected = order <= PER_GROUP
            code = f"{group[0]}{order:02}" if selected else ""
            box = square_box(w, h)
            digest = ""
            if selected:
                cropped = load_original(path).crop(box)
                gray = cropped.convert("L").resize((SIZE, SIZE), Image.Resampling.LANCZOS)
                digest = sha256(gray.tobytes()).hexdigest()
                if digest in seen:
                    raise ValueError(f"Duplicate inputs after processing: {seen[digest]} and {path}")
                seen[digest] = str(path)
                gray.save(directory / f"{code}.png")
            records.append(dict(id=code, category=group, source=f"{folder}/{name}",
                                selected=int(selected), order=order, width=w, height=h,
                                left=box[0], top=box[1], right=box[2], bottom=box[3],
                                crop_loss_pct=float(loss)*100, upscale=int(min(w,h)<SIZE),
                                file_sha256=sha256(path.read_bytes()).hexdigest(),
                                gray_sha256=digest))
    write_table(out / "selection.csv", records)
    return [row for row in records if row["selected"]]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    selected = prepare(args.data, args.out)
    print(f"Prepared {len(selected)} grayscale square images in {args.out / 'squares'}")
