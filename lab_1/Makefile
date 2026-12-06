.PHONY: lint format typecheck fullcheck test fulltest precommit

lint:
	ruff check .

format:
	ruff format .

typecheck:
	pyright .

fullcheck: lint format typecheck

test:
	pytest -v

fulltest: fullcheck test

precommit:
	pre-commit install
	pre-commit install --hook-type pre-push