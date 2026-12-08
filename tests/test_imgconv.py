"""Unit tests for the imgconv package. Run with: python3 -m unittest discover tests"""

import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from imgconv.cli import main  # noqa: E402
from imgconv.convolution import correlate  # noqa: E402
from imgconv.operations import convolve, grayscale, normalize, quantize, scale  # noqa: E402
from imgconv.ppm import Image, format_row, read_ppm  # noqa: E402
from imgconv.quantize import quantize_channels, quantize_pixels  # noqa: E402

IMAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images")


def image(pixels, max_value=255):
    return Image(pixels, max_value)


class PpmTest(unittest.TestCase):
    def test_reads_dimensions_and_channels(self):
        picture = read_ppm(os.path.join(IMAGE, "input7.ppm"))
        self.assertEqual(len(picture.pixels), 16)
        self.assertEqual(len(picture.pixels[0]), 16)
        self.assertEqual(len(picture.pixels[0][0]), 3)
        self.assertEqual(picture.max_value, 255)

    def test_rejects_non_ppm_header(self):
        with self.assertRaises(ValueError):
            read_ppm_from_text("P6\n1 1\n255\n")

    def test_row_layout_matches_the_original_printer(self):
        self.assertEqual(format_row([[1, 2, 3], [4, 5, 6]]), "1 2 3 \t| 4 5 6 \t| ")


def read_ppm_from_text(text):
    with open("/tmp/_imgconv_test.ppm", "w", encoding="ascii") as handle:
        handle.write(text)
    try:
        return read_ppm("/tmp/_imgconv_test.ppm")
    finally:
        os.remove("/tmp/_imgconv_test.ppm")


class ScaleTest(unittest.TestCase):
    def test_maps_each_channel_onto_the_new_range(self):
        picture = image([[[0, 127, 255]]])
        result = scale(picture, 10, 200)
        self.assertEqual(result.pixels[0][0][0], 10.0)
        self.assertEqual(result.pixels[0][0][2], 200.0)
        self.assertAlmostEqual(result.pixels[0][0][1], 104.6275, places=4)


class GrayscaleTest(unittest.TestCase):
    def test_averages_the_channels(self):
        result = grayscale(image([[[1, 2, 3], [30, 30, 31]]]))
        self.assertEqual(result.pixels[0][0], [2, 2, 2])
        self.assertEqual(result.pixels[0][1], [30, 30, 30])


class NormalizeTest(unittest.TestCase):
    def test_output_has_zero_mean(self):
        picture = image([[[0, 0, 0], [255, 255, 255]]])
        result = normalize(picture)
        values = [channel for pixel in result.pixels[0] for channel in pixel]
        self.assertAlmostEqual(sum(values) / len(values), 0.0, places=3)


class ConvolutionTest(unittest.TestCase):
    IDENTITY = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]

    def test_identity_kernel_keeps_the_centre_pixel(self):
        picture = image([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]] * 3)
        result = correlate(picture, self.IDENTITY, stride=1)
        self.assertEqual(result.pixels, [[[4, 5, 6]]])

    def test_kernel_larger_than_the_image_produces_nothing(self):
        picture = image([[[1, 2, 3], [4, 5, 6]]])
        self.assertEqual(correlate(picture, self.IDENTITY, stride=1).pixels, [])

    def test_padding_keeps_the_image_size(self):
        picture = image([[[1, 2, 3], [4, 5, 6]], [[7, 8, 9], [10, 11, 12]]])
        result = convolve(picture, self.IDENTITY, stride=1, padded=True)
        self.assertEqual(len(result.pixels), 2)
        self.assertEqual(len(result.pixels[0]), 2)
        self.assertEqual(result.pixels, picture.pixels)

    def test_stride_skips_positions(self):
        picture = image([[[10, 10, 10]] * 4] * 4)
        result = correlate(picture, self.IDENTITY, stride=2)
        self.assertEqual(len(result.pixels), 1)
        self.assertEqual(len(result.pixels[0]), 1)

    def test_results_are_clamped_to_the_colour_range(self):
        picture = image([[[255, 255, 255]] * 3] * 3)
        kernel = [[0, 0, 0], [0, 2, 0], [0, 0, 0]]
        result = correlate(picture, kernel, stride=1)
        self.assertEqual(result.pixels[0][0], [255, 255, 255])


class QuantizeTest(unittest.TestCase):
    def test_uniform_image_is_unchanged(self):
        pixels = [[[5, 5, 5], [5, 5, 5]], [[5, 5, 5], [5, 5, 5]]]
        self.assertEqual(quantize_pixels(pixels, 10), [[[5, 5, 5], [5, 5, 5]], [[5, 5, 5], [5, 5, 5]]])

    def test_close_pixels_adopt_the_reference_colour(self):
        pixels = [[[0, 0, 0], [1, 2, 3]], [[4, 5, 6], [7, 8, 9]]]
        self.assertEqual(quantize_pixels(pixels, 10), [[[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]]])

    def test_channels_are_quantised_independently(self):
        pixels = [[[0, 0, 0], [1, 2, 3]], [[4, 5, 6], [7, 8, 9]]]
        result = quantize_channels(pixels, 10)
        self.assertEqual(result, [[[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]]])

    def test_quantize_dispatches_on_the_flag(self):
        picture = image([[[0, 9, 9], [1, 9, 9]]])
        self.assertEqual(quantize(picture, 5, per_channel=True).pixels[0][1], [0, 9, 9])


class CommandLineTest(unittest.TestCase):
    def run_cli(self, script):
        stdin = sys.stdin
        sys.stdin = io.StringIO(script)
        buffer = io.StringIO()
        try:
            with redirect_stdout(buffer), redirect_stderr(io.StringIO()):
                status = main()
        finally:
            sys.stdin = stdin
        return status, buffer.getvalue()

    def test_grayscale_prints_one_line_per_row(self):
        status, output = self.run_cli(f"{os.path.join(IMAGE, 'input7.ppm')}\n3\n")
        self.assertEqual(status, 0)
        self.assertEqual(len(output.splitlines()), 16)
        self.assertIn("\t| ", output)

    def test_unknown_operation_reports_an_error(self):
        status, _ = self.run_cli(f"{os.path.join(IMAGE, 'input7.ppm')}\n42\n")
        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()
