"""The image operations offered by the command line interface."""

from .convolution import correlate
from .ppm import CHANNELS, Image
from .quantize import quantize_channels, quantize_pixels


def scale(image: Image, new_min: int, new_max: int) -> Image:
    """Linearly map the colour range ``[0, max_value]`` onto ``[new_min, new_max]``."""
    max_value = image.max_value
    pixels = [
        [[round((channel / max_value) * (new_max - new_min) + new_min, 4) for channel in pixel] for pixel in row]
        for row in image.pixels
    ]
    return Image(pixels, max_value)


def normalize(image: Image) -> Image:
    """Standardise every channel to zero mean and unit variance."""
    pixels = image.pixels
    pixel_count = len(pixels) * len(pixels[0])

    means = []
    for channel in range(CHANNELS):
        total = 0.0
        for row in pixels:
            for pixel in row:
                total += pixel[channel] / pixel_count
        means.append(total)

    deviations = []
    for channel in range(CHANNELS):
        variance = 0.0
        for row in pixels:
            for pixel in row:
                variance += ((pixel[channel] - means[channel]) ** 2) / pixel_count
        deviations.append(variance**0.5 + 10**-6)

    return Image(
        [
            [[round((pixel[channel] - means[channel]) / deviations[channel], 4) for channel in range(CHANNELS)] for pixel in row]
            for row in pixels
        ],
        image.max_value,
    )


def grayscale(image: Image) -> Image:
    """Replace every pixel with the average of its channels."""
    return Image(
        [[[int(sum(pixel) / CHANNELS)] * CHANNELS for pixel in row] for row in image.pixels],
        image.max_value,
    )


def convolve(image: Image, kernel: list[list[float]], stride: int, padded: bool) -> Image:
    """Correlate the image with ``kernel``, optionally padding the borders."""
    padding = (len(kernel) - 1) // 2 if padded else 0
    return correlate(image, kernel, stride, padding)


def quantize(image: Image, color_range: float, per_channel: bool) -> Image:
    """Flood fill the image, quantising whole pixels or single channels."""
    if per_channel:
        pixels = quantize_channels(image.pixels, color_range)
    else:
        pixels = quantize_pixels(image.pixels, color_range)
    return Image(pixels, image.max_value)
