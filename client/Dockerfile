FROM maven:3.9-eclipse-temurin-11 AS builder

WORKDIR /app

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

COPY hospital.proto .

RUN mkdir -p src/main/java && \
    protoc --java_out=src/main/java \
           --grpc-java_out=src/main/java \
           --plugin=protoc-gen-grpc-java=/usr/local/bin/protoc-gen-grpc-java \
           hospital.proto

COPY client/pom.xml .

COPY client/src ./src

RUN mvn clean package -DskipTests

FROM eclipse-temurin:11-jre

WORKDIR /app

COPY --from=builder /app/target/intelligent-hospital-client-1.0-SNAPSHOT.jar /app/client.jar

ENV GROUND_FLOOR_HOST=server_ground_floor
ENV GROUND_FLOOR_PORT=50051
ENV FIRST_FLOOR_HOST=server_first_floor
ENV FIRST_FLOOR_PORT=50051

ENTRYPOINT ["java", "-jar", "client.jar"]