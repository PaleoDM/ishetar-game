"""The Home Screen icon (D-270): the user's title painting, "option 2, the logo trimmed", on black.

    python3 -I tools/app-icon/make.py      # writes public/icons/*.png

The painting is the original game's title art (Archive/Ishetar Web Game/ishetar-game/public/assets/title_screen.png, 1536x1024,
read only). The user's pick is a square crop 1080 px wide centred at (790, 495). Written from it, with Lanczos:
  icon-192.png, icon-512.png   the crop as it is ("any" in the manifest)
  maskable-512.png             the crop at 80% on black, so the circle Android trims an icon to shows what the user picked
  apple-touch-icon.png         180x180 for iPhones, which round the corners themselves
Needs Pillow.
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
PAINTING = os.path.join(REPO, "..", "Archive", "Ishetar Web Game", "ishetar-game", "public", "assets", "title_screen.png")
OUT = os.path.join(REPO, "public", "icons")

CENTRE, SIZE = (790, 495), 1080  # the user's pick (D-270)


def crop(art: Image.Image) -> Image.Image:
    """The square crop, padded with black where it runs off the painting."""
    w, h = art.size
    left, top = CENTRE[0] - SIZE // 2, CENTRE[1] - SIZE // 2
    box = (max(0, left), max(0, top), min(w, left + SIZE), min(h, top + SIZE))
    tile = Image.new("RGB", (SIZE, SIZE), (0, 0, 0))
    tile.paste(art.crop(box), (box[0] - left, box[1] - top))
    return tile


def main() -> None:
    icon = crop(Image.open(PAINTING).convert("RGB"))
    os.makedirs(OUT, exist_ok=True)
    for size in (192, 512):
        icon.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f"icon-{size}.png"), optimize=True)
    maskable = Image.new("RGB", (512, 512), (0, 0, 0))
    inner = round(512 * 0.8)
    maskable.paste(icon.resize((inner, inner), Image.LANCZOS), ((512 - inner) // 2, (512 - inner) // 2))
    maskable.save(os.path.join(OUT, "maskable-512.png"), optimize=True)
    icon.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, "apple-touch-icon.png"), optimize=True)
    print("wrote", ", ".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()
