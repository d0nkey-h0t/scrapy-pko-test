# Use Python slim image for smaller container size
FROM python:3.14-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libxml2-dev \
    libxslt-dev \
    libffi-dev \
    libssl-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create non-root user for security
RUN useradd -m scrapy_user && chown -R scrapy_user:scrapy_user /app
USER scrapy_user

# Default command to run spider
#CMD ["python", "-m", "scrapy", "crawl", "fedresurs"]
ENTRYPOINT ["./entrypoint.sh"]
