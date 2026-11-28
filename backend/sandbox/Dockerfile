
FROM python:3.12-slim

RUN pip install --no-cache-dir "pytest>=8,<10" \
    && useradd --uid 10001 --create-home runner

WORKDIR /workspace

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1

USER 10001:10001

CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
