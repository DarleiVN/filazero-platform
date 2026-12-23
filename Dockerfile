# ===== Estágio 1: builder =====
FROM python:3.12-slim AS builder

RUN python -m venv /opt/venv

COPY app/requirements.txt .

RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt


# ===== Estágio 2: final =====
FROM python:3.12-slim

COPY --from=builder /opt/venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"

RUN useradd --create-home appuser

WORKDIR /app

COPY --chown=appuser:appuser app/ .

USER appuser

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
