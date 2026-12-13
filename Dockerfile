FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GRADIO_SERVER_NAME=0.0.0.0 \
    GRADIO_ANALYTICS_ENABLED=False

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY samples ./samples
RUN pip install --no-cache-dir ".[demo]"

# The 4B tuned extractor is not bundled: it needs Apple Silicon/MLX or a GPU.
EXPOSE 7860
CMD ["python", "-m", "payhaq.demo.app"]
