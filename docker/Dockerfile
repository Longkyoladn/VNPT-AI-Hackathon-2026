# Image vòng 2: Harbor + harness bengbeng. Dựng từ gốc repo: docker build -f docker/Dockerfile -t bengbeng-track2:3.0.0 .
FROM python:3.13-slim-bookworm

# Harbor gọi `docker compose` để dựng container của từng task, nên image cần docker CLI; daemon là của máy chạy, nối qua /var/run/docker.sock
RUN set -eux; apt-get update; apt-get install -y --no-install-recommends ca-certificates curl git tini; \
    install -m 0755 -d /etc/apt/keyrings; curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc; \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian bookworm stable" > /etc/apt/sources.list.d/docker.list; \
    apt-get update; apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin docker-compose-plugin; rm -rf /var/lib/apt/lists/*

ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PYTHONPATH=/opt/harness
COPY harness/requirements.lock /opt/requirements.lock
RUN pip install --no-deps -r /opt/requirements.lock && pip check

COPY harness/bengbeng /opt/harness/bengbeng
COPY harness/tests/__init__.py harness/tests/gateway.py harness/tests/test_llm.py harness/tests/test_agent.py harness/tests/test_verdict.py harness/tests/test_v3.py /opt/harness/tests/
COPY harness/README.md /opt/harness/docs/HARNESS.md
COPY docker/README.md /opt/harness/docs/README.md
COPY docker/entrypoint.sh /usr/local/bin/bengbeng
RUN chmod 0755 /usr/local/bin/bengbeng && mkdir -p /work

WORKDIR /work
ENTRYPOINT ["tini", "--", "bengbeng"]
CMD ["selftest"]
