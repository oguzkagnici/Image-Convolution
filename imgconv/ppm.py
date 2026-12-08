"""Reading PPM images and rendering them on standard output."""

from dataclasses import dataclass

CHANNELS = 3


@dataclass
class Image:
    """A colour image: ``pixels[row][column]`` is an ``[r, g, b]`` triple."""

    pixels: list[list[list[int]]]
    max_value: int


def read_ppm(path: str) -> Image:
    """Read an ASCII (P3) PPM file."""
    with open(path, encoding="ascii") as handle:
        tokens = handle.read().split()

    if len(tokens) < 4 or tokens[0] != "P3":
        raise ValueError(f"{path}: expected an ASCII PPM file starting with 'P3'")

    width, height, max_value = (int(token) for token in tokens[1:4])
    values = [int(token) for token in tokens[4:]]
    expected = width * height * CHANNELS
    if len(values) < expected:
        raise ValueError(f"{path}: expected {expected} colour values, found {len(values)}")

    pixels = [
        [values[offset : offset + CHANNELS] for offset in range(row * width * CHANNELS, (row + 1) * width * CHANNELS, CHANNELS)]
        for row in range(height)
    ]
    return Image(pixels, max_value)


def format_row(row: list[list[int]]) -> str:
    parts = []
    for pixel in row:
        parts.extend(f"{channel} " for channel in pixel)
        parts.append("\t| ")
    return "".join(parts)


def print_image(image: Image) -> None:
    for row in image.pixels:
        print(format_row(row))
