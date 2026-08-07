USER_NAME ?= hgnulb
USER_EMAIL ?= hgnulb@163.com
COMMIT_COUNT ?= 10

.PHONY: config push

config:
	bash git_config.sh "$(USER_NAME)" "$(USER_EMAIL)"

push: config
	bash git_push.sh "$(COMMIT_COUNT)"
