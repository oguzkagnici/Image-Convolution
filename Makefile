PYTHON ?= python3

.RECIPEPREFIX = >
.PHONY: all test clean

all:
> @echo "Nothing to build. Example: printf 'images/input1.ppm\\n3\\n' | $(PYTHON) main.py"

test:
> $(PYTHON) -m unittest discover -s tests

clean:
> find . -name __pycache__ -type d -prune -exec rm -rf {} +
