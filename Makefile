USER_NAME ?= hgnulb
USER_EMAIL ?= hgnulb@163.com
COMMIT_COUNT ?= 10
PYTHON := .venv/bin/python

.PHONY: install config push green check

install:
	python3 -m venv .venv
	$(PYTHON) -m pip install --disable-pip-version-check -r requirements.txt

config:
	bash git_config.sh "$(USER_NAME)" "$(USER_EMAIL)"

push: config
	bash git_push.sh "$(COMMIT_COUNT)"

green: config
	$(PYTHON) daily_commits.py

check:
	$(PYTHON) daily_commits.py --check
