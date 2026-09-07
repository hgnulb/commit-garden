USER_NAME ?= hgnulb
USER_EMAIL ?= hgnulb@163.com
COMMIT_COUNT ?= 10
PYTHON := .venv/bin/python
VENV_READY := .venv/.installed

.PHONY: install config push green check

$(VENV_READY): requirements.txt
	python3 -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt
	touch $(VENV_READY)

install: $(VENV_READY)

config:
	bash git_config.sh "$(USER_NAME)" "$(USER_EMAIL)"

push: config
	bash git_push.sh "$(COMMIT_COUNT)"

green: config install
	$(PYTHON) daily_commits.py

check: install
	$(PYTHON) daily_commits.py --check
