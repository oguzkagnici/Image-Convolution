# Image Convolution

A small command line toolkit for colour images stored in the ASCII PPM (`P3`)
format. It offers seven operations: rescaling, normalisation, greyscale
conversion, convolution with a kernel (with and without border padding), and two
flood-fill colour quantisers.

The program was originally written as a university course project and took a
file name plus an operation number on standard input. That interface is
preserved, so existing input scripts keep working, but the implementation is now
split into a package of small, testable modules.

## Operations

| # | Operation | Extra input |
|---|-----------|-------------|
| 1 | Rescale the colour range to `[new_min, new_max]` | `new_min`, `new_max` |
| 2 | Normalise each channel to zero mean and unit variance | - |
| 3 | Convert to greyscale (average of the three channels) | - |
| 4 | Convolve with a kernel, no padding | kernel file, stride |
| 5 | Convolve with a kernel, zero padding at the borders | kernel file, stride |
| 6 | Quantise whole pixels with a flood fill | colour range |
| 7 | Quantise each channel independently with a flood fill | colour range |

Convolution output is truncated to integers and clamped to `[0, max_value]`.

## Project layout

```
.
├── Makefile
├── README.md
├── filters                  # 3x3 edge kernels and a 5x5 Gaussian kernel
├── images                   # sample PPM images
├── imgconv
│   ├── cli.py               # stdin protocol and operation dispatch
│   ├── convolution.py       # padding and kernel application
│   ├── kernel.py            # kernel file parser
│   ├── operations.py        # the seven image operations
│   ├── ppm.py               # Image type, PPM reader, renderer
│   └── quantize.py          # flood-fill quantisers
├── main.py                  # entry point
└── tests
    └── test_imgconv.py      # unittest suite
```

## Requirements

Python 3.9 or newer. No third-party packages are needed.

## Running

The program reads its arguments from standard input, one per line:

1. the path of the PPM file,
2. the operation number,
3. the operation-specific arguments.

```sh
printf 'images/input1.ppm\n3\n' | python3 main.py
```

Convolution needs a kernel file and a stride:

```sh
printf 'images/input1.ppm\n5\nfilters/filter_gaussian.txt\n1\n' | python3 main.py
```

Quantisation needs a colour range; pixels whose channels differ from the
reference pixel by less than that range are merged:

```sh
printf 'images/input7.ppm\n6\n30\n' | python3 main.py
```

The processed image is written to standard output, one text row per line, with
`|` separators between pixels.

## How it works

`imgconv.ppm` parses the `P3` header (`width`, `height`, `max_value`) and returns
an `Image` holding `pixels[row][column] = [r, g, b]` plus the colour range. All
operations are pure functions that take an `Image` and return a new one.

Convolution is a direct correlation: for every position where the kernel fits,
the kernel weights multiply the covered pixels, the products are summed per
channel, and the sum is clamped. Using `(kernel_size - 1) // 2` rows and columns
of padding keeps the output the same size as the input.

The quantisers are flood fills. The original implementation was recursive and
hit Python's recursion limit on images larger than roughly 30x30; this version
walks the image with an explicit stack instead. The traversal order is unchanged,
so the resulting images match the recursive version for every image it could
process.

## Tests

```sh
make test          # or: python3 -m unittest discover -s tests
```

The suite covers PPM parsing, output formatting, each operation and the command
line dispatch.
