FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates && \
    pip install --no-cache-dir \
        pylint==3.3.1 \
        ruff==0.7.0 \
        bandit==1.7.10 \
        radon==6.0.1 \
        mypy==1.13.0 \
        semgrep==1.92.0 && \
    curl -sSfL "https://github.com/google/osv-scanner/releases/download/v1.9.1/osv-scanner_linux_$(dpkg --print-architecture)" -o /usr/local/bin/osv-scanner && \
    chmod +x /usr/local/bin/osv-scanner && \
    apt-get remove -y curl && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

RUN printf '#!/bin/sh\nfor m in raw cc mi hal; do echo "===$m==="; radon $m -j . 2>/dev/null || echo "{}"; done\n' > /run_radon.sh && \
    chmod +x /run_radon.sh

WORKDIR /code
ENTRYPOINT []
