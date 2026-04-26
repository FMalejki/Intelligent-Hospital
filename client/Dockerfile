FROM maven:3.9-eclipse-temurin-11 AS builder

# Set working directory
WORKDIR /app

# Install protoc and grpc plugin (detect architecture)
RUN apt-get update && \
    apt-get install -y wget unzip && \
    ARCH=$(uname -m) && \
    if [ "$ARCH" = "aarch64" ]; then \
        PROTOC_ARCH="aarch_64"; \
        GRPC_ARCH="linux-aarch_64"; \
    else \
        PROTOC_ARCH="x86_64"; \
        GRPC_ARCH="linux-x86_64"; \
    fi && \
    wget https://github.com/protocolbuffers/protobuf/releases/download/v25.1/protoc-25.1-linux-${PROTOC_ARCH}.zip && \
    unzip protoc-25.1-linux-${PROTOC_ARCH}.zip -d /usr/local && \
    rm protoc-25.1-linux-${PROTOC_ARCH}.zip && \
    wget https://repo1.maven.org/maven2/io/grpc/protoc-gen-grpc-java/1.60.0/protoc-gen-grpc-java-1.60.0-${GRPC_ARCH}.exe -O /usr/local/bin/protoc-gen-grpc-java && \
    chmod +x /usr/local/bin/protoc-gen-grpc-java

# Copy proto file
COPY hospital.proto .

# Generate Java code manually
RUN mkdir -p src/main/java && \
    protoc --java_out=src/main/java \
           --grpc-java_out=src/main/java \
           --plugin=protoc-gen-grpc-java=/usr/local/bin/protoc-gen-grpc-java \
           hospital.proto

# Copy pom.xml (with Shade plugin for service file merging)
COPY client/pom.xml .

# Copy client source code
COPY client/src ./src

# Build with Maven (Shade plugin will merge META-INF/services files)
RUN mvn clean package -DskipTests

# Runtime stage
FROM eclipse-temurin:11-jre

WORKDIR /app

# Copy the shaded JAR from builder (Shade plugin creates JAR without -jar-with-dependencies suffix)
COPY --from=builder /app/target/intelligent-hospital-client-1.0-SNAPSHOT.jar /app/client.jar

# Set environment variables for server addresses
ENV GROUND_FLOOR_HOST=server_ground_floor
ENV GROUND_FLOOR_PORT=50051
ENV FIRST_FLOOR_HOST=server_first_floor
ENV FIRST_FLOOR_PORT=50051

# Run the client
ENTRYPOINT ["java", "-jar", "client.jar"]