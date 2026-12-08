"""Colour quantisation by flood filling the image with the first pixel's colour."""

PIXEL_NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))
CHANNEL_NEIGHBOURS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
CHANNELS = 3


def _within_range(value: int, reference: int, color_range: float) -> bool:
    return -color_range < value - reference < color_range


def quantize_pixels(pixels: list[list[list[int]]], color_range: float) -> list[list[list[int]]]:
    """Replace every pixel that is close enough to the pixel it was reached from.

    The fill starts at the top-left pixel and visits pixels depth first, so a pixel
    is compared against the value of the neighbour that reached it.
    """
    height, width = len(pixels), len(pixels[0])
    visited: set[tuple[int, int]] = set()
    stack: list[tuple[tuple[int, int], tuple[int, int, int]]] = [((0, 0), tuple(pixels[0][0]))]

    while stack:
        (row, column), reference = stack.pop()
        if not (0 <= row < height and 0 <= column < width) or (row, column) in visited:
            continue
        visited.add((row, column))

        pixel = pixels[row][column]
        if all(_within_range(pixel[channel], reference[channel], color_range) for channel in range(CHANNELS)):
            pixel[:] = reference

        reference = tuple(pixel)
        for row_offset, column_offset in reversed(PIXEL_NEIGHBOURS):
            stack.append(((row + row_offset, column + column_offset), reference))

    return pixels


def quantize_channels(pixels: list[list[list[int]]], color_range: float) -> list[list[list[int]]]:
    """Quantise every colour channel independently with a six-connected flood fill."""
    height, width = len(pixels), len(pixels[0])
    visited: set[tuple[int, int, int]] = set()
    stack: list[tuple[tuple[int, int, int], int]] = [((0, 0, 0), pixels[0][0][0])]

    while stack:
        (row, column, channel), reference = stack.pop()
        if not (0 <= row < height and 0 <= column < width and 0 <= channel < CHANNELS):
            continue
        if (row, column, channel) in visited:
            continue
        visited.add((row, column, channel))

        if _within_range(pixels[row][column][channel], reference, color_range):
            pixels[row][column][channel] = reference

        reference = pixels[row][column][channel]
        for row_offset, column_offset, channel_offset in reversed(CHANNEL_NEIGHBOURS):
            stack.append(((row + row_offset, column + column_offset, channel + channel_offset), reference))

    return pixels
