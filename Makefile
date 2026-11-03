PYTHON ?= python

.PHONY: all test reproduce final-check paper
all:
	PYTHON=$(PYTHON) sh scripts/final_check.sh --fast

test:
	$(PYTHON) -m pytest -q --cov=msr_lab --cov-report=term-missing --cov-report=json:.qa/coverage.json --cov-fail-under=90
	$(PYTHON) -m ruff check src tests scripts tools --select E9,F
	$(PYTHON) tools/verify_pilot.py

reproduce:
	$(PYTHON) scripts/reproduce.py --out .qa/reproduced
	$(PYTHON) scripts/analyze_order_validation.py --out .qa/order-validation
	$(PYTHON) scripts/compare_reproduction.py

final-check:
	PYTHON=$(PYTHON) sh scripts/final_check.sh

paper:
	$(PYTHON) scripts/v3/build_paper.py $(if $(PAPER_OUT),--out $(PAPER_OUT),)
	$(PYTHON) scripts/v3/check_paper.py
