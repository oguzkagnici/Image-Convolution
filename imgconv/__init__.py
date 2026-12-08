"""A small toolkit for PPM images: scaling, normalisation, convolution and quantisation."""

from .ppm import Image, read_ppm
from .convolution import correlate
from .operations import (
    convolve,
    grayscale,
    normalize,
    quantize_channels,
    quantize_pixels,
    scale,
)

__all__ = [
    "Image",
    "convolve",
    "correlate",
    "grayscale",
    "normalize",
    "quantize_channels",
    "quantize_pixels",
    "read_ppm",
    "scale",
]
