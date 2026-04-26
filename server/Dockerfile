FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    bash \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY server/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto file
COPY hospital.proto .

# Copy server code
COPY server/devices.py .
COPY server/services.py .
COPY server/server.py .
COPY server/generate_proto.sh .

# Make script executable
RUN chmod +x generate_proto.sh

# Generate gRPC code
RUN ./generate_proto.sh

# Expose port
EXPOSE 50051

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run server
ENTRYPOINT ["python", "server.py"]
CMD ["--floor", "ground", "--port", "50051"]