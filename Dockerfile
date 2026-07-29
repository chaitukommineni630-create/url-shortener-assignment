FROM python:3.11-slim

WORKDIR /app

# Ensure output is sent straight to terminal without buffering
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

# Install dependencies globally into system site-packages
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Create non-root user and grant ownership of the /app directory
RUN useradd -m myuser && chown -R myuser:myuser /app
USER myuser

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]