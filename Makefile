PYTHON  := python3
PIP     := $(PYTHON) -m pip
CONFIG  := config.txt
MAIN    := a_maze_ing.py
VENV := venv

.PHONY: install run debug clean lint lint-strict build venv

install:
	$(PIP) install -e . flake8 mypy build

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache dist build *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	flake8 . --exclude venv
	mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs --exclude venv

lint-strict:
	flake8 . --exclude venv
	mypy . --strict --exclude venv

build:
	$(PYTHON) -m build
	mv dist/mazegen-*.whl .
	rm -rf dist

venv:
	$(PYTHON) -m venv $(VENV)
	@echo "Venv created. Activate with:"
	@echo "		source $(VENV)/bin/activate"
	@echo "		source $(VENV)/bin/activate.fish [For fish terminal]"
