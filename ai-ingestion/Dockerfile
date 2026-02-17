FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY worker ./worker

# Run as module so imports work correctly
CMD ["python", "-u", "-m", "worker.main"]
