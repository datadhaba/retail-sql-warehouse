SEED ?= $(or $(GITHUB_USER),datadhaba)
export DBT_PROFILES_DIR := .

.PHONY: setup data build check all clean
setup:            ## install the tools
	pip install -r requirements.txt
data:             ## make your raw files (seed = your GitHub username)
	python data/generate.py --seed $(SEED)
build:            ## run dbt: seeds, models and dbt tests
	dbt build
check:            ## run the checks GitHub runs
	pytest -q checks
all: data build check
clean:
	rm -rf target dbt_packages logs warehouse.duckdb data/raw
