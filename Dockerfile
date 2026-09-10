FROM python:3.10-slim

WORKDIR /app

# Install system dependencies needed for scientific libraries
RUN apt-get update && apt-get install -y \
    build-essential \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Ensure the model and roadmaps_json directories exist
RUN mkdir -p /app/model /app/roadmaps_json

EXPOSE 5000

ENV FLASK_APP=backend.run.py
ENV FLASK_ENV=production

# Use gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "--timeout", "120", "backend.run:app"]
