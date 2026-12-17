"""Reusable local image processing package."""

from pathlib import Path

from PIL import Image, ImageOps


def transform(source, destination, size=512, grayscale=False):
    if type(size) is not int or not 1 <= size <= 4096:
        raise ValueError("Tamanho inválido")
    with Image.open(source) as opened:
        if opened.width * opened.height > 16_000_000:
            raise ValueError("Imagem excede 16 milhões de pixels")
        image = ImageOps.exif_transpose(opened).convert("L" if grayscale else "RGB")
        image.thumbnail((size, size), Image.Resampling.LANCZOS)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        image.save(destination)
        return {
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "histogram_total": sum(image.convert("L").histogram()),
        }
