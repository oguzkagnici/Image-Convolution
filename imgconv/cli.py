"""Command line interface: read a file name and an operation number from stdin."""

import sys

from .kernel import read_kernel
from .operations import convolve, grayscale, normalize, quantize, scale
from .ppm import print_image, read_ppm


def _scale(image):
    return scale(image, int(input()), int(input()))


def _normalize(image):
    return normalize(image)


def _grayscale(image):
    return grayscale(image)


def _convolve(image):
    kernel = read_kernel(input())
    return convolve(image, kernel, int(input()), padded=False)


def _convolve_padded(image):
    kernel = read_kernel(input())
    return convolve(image, kernel, int(input()), padded=True)


def _quantize_pixels(image):
    return quantize(image, float(input()), per_channel=False)


def _quantize_channels(image):
    return quantize(image, float(input()), per_channel=True)


OPERATIONS = {
    1: _scale,
    2: _normalize,
    3: _grayscale,
    4: _convolve,
    5: _convolve_padded,
    6: _quantize_pixels,
    7: _quantize_channels,
}


def main() -> int:
    filename = input()
    operation = int(input())

    handler = OPERATIONS.get(operation)
    if handler is None:
        print(f"Unknown operation {operation}, expected one of {sorted(OPERATIONS)}", file=sys.stderr)
        return 1

    print_image(handler(read_ppm(filename)))
    return 0
