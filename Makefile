PYTHON  := python3
PIP     := $(PYTHON) -m pip
CONFIG  := config.txt
MAIN    := a_maze_ing.py
VENV := .venv

.PHONY: install run debug clean lint lint-strict build venv

install:
	$(PIP) install -e .

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache dist build *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

build:
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

venv:
	$(PYTHON) -m venv $(VENV)
	@echo "Venv created. Activate with:"
	@echo "		source $(VENV)/bin/activate"