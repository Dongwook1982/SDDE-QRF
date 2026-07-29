FROM python:3.11-slim

LABEL maintainer="Dongwook Kim <clearup7@nate.com>"
LABEL description="SDDE-QRF: Standardized Digital Data Exchange and Quality Review Framework"
LABEL version="1.0.0"

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libgdal-dev \
    libproj-dev \
    curl \
    default-jdk-headless \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    python -m spacy download en_core_web_sm

# Copy source code
COPY src/ ./src/
COPY scripts/ ./scripts/
COPY shacl_library/ ./shacl_library/
COPY swrl_rules/ ./swrl_rules/
COPY ontology/ ./ontology/
COPY config/ ./config/

# Create output directory
RUN mkdir -p /app/results /app/data

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

CMD ["python", "scripts/run_full_pipeline.py", "--config", "config/pipeline_config.yaml"]
