FROM python:3.11-slim

WORKDIR /app

COPY . /app

RUN pip install --no-cache-dir flask prometheus_client requests

EXPOSE 5000

CMD ["python", "app.py"]