# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

# System deps (uncomment if needed later)
# RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

# Copy minimal files needed for dependency resolution & install package code
COPY pyproject.toml README.md ./
COPY fred ./fred

# Install dependencies and package (source present now so package installs correctly)
RUN pip install --upgrade pip && pip install .

# Copy the rest of the project (docs, notebooks, etc.)
COPY . .

# Simple startup log for debugging
RUN printf "print('[container] image built, starting streamlit')\n" > _boot_log.py

EXPOSE 8501

CMD ["sh", "-c", "python _boot_log.py; streamlit run fred/app.py"]
