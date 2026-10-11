FROM python:3.11-slim

WORKDIR /app

# Ensure non-buffered stdout and clean python environment
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8765

# Install curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all application code
COPY . .

# Expose server port
EXPOSE 8765

# Start Solara server
CMD ["sh", "-c", "solara run app.py --host 0.0.0.0 --port ${PORT:-8765} --no-open"]
