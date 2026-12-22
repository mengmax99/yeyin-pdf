ARG BASE_IMAGE=python:3.13-slim
FROM ${BASE_IMAGE}

ARG PIP_INDEX_URL=https://pypi.org/simple

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -i ${PIP_INDEX_URL} -r requirements.txt

COPY app.py update_check.py .
COPY LICENSE THIRD_PARTY_NOTICES.md ./
COPY templates ./templates
COPY assets ./assets

RUN useradd --system --uid 10001 --create-home --home-dir /home/appuser \
        --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app /home/appuser
USER appuser

EXPOSE 8760
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:8760", "--access-logfile", "-", "app:app"]
