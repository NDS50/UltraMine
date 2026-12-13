# Common tasks. Real data files: data/devices.csv, data/price_list.csv
DEVICES ?= data/devices.csv
PRICES  ?= data/price_list.csv
PARAMS  ?= config/params_calibrated.json
SURVEY  ?= data/asis_survey.csv

.PHONY: install test demo demo-streamlit splits calibrate evaluate sensitivity figures all synthetic-check cards reference

install:
	pip install -r requirements.txt

test:
	python -m pytest -q

# The screen: http://localhost:8000 (works offline)
demo:
	python server.py

# The earlier Streamlit screen, kept as a fallback: http://localhost:8501
demo-streamlit:
	streamlit run app.py

splits:
	python scripts/assign_splits.py $(DEVICES)

calibrate:
	python scripts/calibrate.py --devices $(DEVICES) --prices $(PRICES) $(if $(wildcard $(SURVEY)),--asis-survey $(SURVEY))

evaluate:
	python scripts/evaluate.py --devices $(DEVICES) --prices $(PRICES) --params $(PARAMS) --split test

sensitivity:
	python scripts/sensitivity.py --devices $(DEVICES) --prices $(PRICES) --params $(PARAMS)

figures:
	python scripts/figures.py --results results

# Printable scenario cards and an empty rating sheet (results/cards/)
cards:
	python scripts/make_cards.py print

# Published brand and chain prices as price-list rows to append to $(PRICES)
reference:
	python scripts/reference_to_price_list.py

# Full analysis in the order fixed by docs/05_ANALYSIS_PLAN.md
all: splits calibrate evaluate sensitivity figures

# Pipeline check on invented data (results are meaningless)
synthetic-check:
	python scripts/calibrate.py --devices data/sample_synthetic_devices.csv --prices data/price_list_placeholder.csv --out /tmp/um_cal.json
	python scripts/evaluate.py --devices data/sample_synthetic_devices.csv --prices data/price_list_placeholder.csv --params /tmp/um_cal.json --out /tmp/um_results
	python scripts/sensitivity.py --devices data/sample_synthetic_devices.csv --prices data/price_list_placeholder.csv --params /tmp/um_cal.json --out /tmp/um_results/sensitivity.csv
	python scripts/figures.py --results /tmp/um_results
