"""Two-dimensional correlation of an image with a kernel."""

from .ppm import CHANNELS, Image


def pad(pixels: list[list[list[int]]], size: int) -> list[list[list[int]]]:
    """Surround the image with ``size`` rows and columns of black pixels."""
    width = len(pixels[0]) + 2 * size
    blank_row = [[0, 0, 0] for _ in range(width)]
    padded = [[list(pixel) for pixel in blank_row] for _ in range(size)]

    for row in pixels:
        padding = [[0, 0, 0] for _ in range(size)]
        padded.append([list(pixel) for pixel in padding] + [list(pixel) for pixel in row] + [list(pixel) for pixel in padding])

    padded.extend([list(pixel) for pixel in blank_row] for _ in range(size))
    return padded


def _weighted_sum(pixels, kernel, top, left, channel):
    total = 0.0
    for row_offset, kernel_row in enumerate(kernel):
        for col_offset, weight in enumerate(kernel_row):
            total += pixels[top + row_offset][left + col_offset][channel] * weight
    return total


def correlate(image: Image, kernel: list[list[float]], stride: int, padding: int = 0) -> Image:
    """Slide ``kernel`` over the image and clamp every result to the colour range.

    The kernel is applied at every ``stride``-th position where it fits inside the
    image. Results are truncated to integers, as the original implementation did.
    """
    size = len(kernel)
    pixels = pad(image.pixels, padding) if padding else image.pixels
    height = len(pixels)

    output = []
    for top in range(0, height, stride):
        if top + size > height:
            break

        width = len(pixels[top])
        output_row = []
        for left in range(0, width, stride):
            if left + size > width:
                break
            output_row.append([
                _clamp(_weighted_sum(pixels, kernel, top, left, channel), image.max_value)
                for channel in range(CHANNELS)
            ])
        output.append(output_row)

    return Image(output, image.max_value)


def _clamp(value: float, max_value: int) -> int:
    if value > max_value:
        return max_value
    if value < 0:
        return 0
    return int(value)
