FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    bash \
    && rm -rf /var/lib/apt/lists/*

COPY server/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY hospital.proto .

COPY server/devices.py .
COPY server/services.py .
COPY server/server.py .
COPY server/generate_proto.sh .

RUN chmod +x generate_proto.sh

RUN ./generate_proto.sh

EXPOSE 50051

ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "server.py"]
CMD ["--floor", "ground", "--port", "50051"]