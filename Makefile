PYTHON ?= python

.PHONY: test reproduce final-check
test:
	$(PYTHON) -m pytest -q --cov=msr_lab --cov-report=term-missing --cov-report=json:.qa/coverage.json --cov-fail-under=80
	$(PYTHON) -m ruff check src tests scripts tools --select E9,F
	$(PYTHON) tools/verify_pilot.py

reproduce:
	$(PYTHON) scripts/reproduce.py --out .qa/reproduced
	$(PYTHON) scripts/analyze_order_validation.py --out .qa/order-validation
	$(PYTHON) scripts/compare_reproduction.py

final-check:
	PYTHON=$(PYTHON) sh scripts/final_check.sh
