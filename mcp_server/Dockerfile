FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir mcp

EXPOSE 8001

CMD ["python", "server.py"]