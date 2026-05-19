VENV := .venv
PY := $(VENV)/bin/python

.PHONY: build install run test clean clean-docker stop-docker

build:
	@for f in docker/*.Dockerfile; do \
	  name=$$(basename $$f .Dockerfile); \
	  echo "==> building emg-$$name:latest"; \
	  docker build -t emg-$$name:latest -f $$f . || exit 1; \
	done

$(PY):
	python3 -m venv $(VENV)
	$(PY) -m pip install --quiet --upgrade pip
	$(PY) -m pip install --quiet pandas pyyaml click

install: $(PY)

run: $(PY)
	@if [ -z "$(CODEBASE)" ] || [ -z "$(AUTHOR)" ]; then \
	  echo "usage: make run CODEBASE=<path> AUTHOR=<name>"; exit 1; \
	fi
	$(PY) -m src.cli --codebase $(CODEBASE) --author $(AUTHOR)

test:
	pytest tests/

clean:
	rm -rf out/* results/*
	touch out/.gitkeep results/.gitkeep

clean-docker:
	@echo "==> removing emg-* containers ONLY (label=app=emg)"
	docker ps -aq --filter label=app=emg | xargs -r docker rm -f
	@echo "==> done. system-wide containers/images untouched."

stop-docker:
	@echo "==> quitting Docker Desktop to free VM memory"
	osascript -e 'quit app "Docker"' || true
