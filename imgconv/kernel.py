"""Loading convolution kernels from text files."""

def read_kernel(path: str) -> list[list[float]]:
    """Read a whitespace-separated matrix of weights."""
    with open(path, encoding="ascii") as handle:
        kernel = [[float(value) for value in line.split()] for line in handle if line.split()]

    if not kernel or any(len(row) != len(kernel) for row in kernel):
        raise ValueError(f"{path}: the kernel must be a non-empty square matrix")
    return kernel
