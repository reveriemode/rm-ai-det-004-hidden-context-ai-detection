.PHONY: setup test lint sanity audit assets paper verify-paper

setup:
	uv sync --extra dev

test:
	uv run pytest -q

lint:
	uv run ruff check src scripts tests

sanity:
	uv run python scripts/00_sanity.py

audit:
	uv run python scripts/audit_tex_numbers_004.py

assets:
	uv run python scripts/make_assets.py

paper:
	cd paper && tectonic -X compile main.tex --keep-intermediates --keep-logs

verify-paper:
	uv run python scripts/verify_and_package_gate6_004.py
