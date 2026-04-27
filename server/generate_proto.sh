#!/bin/bash

echo "Generowanie kodu Python gRPC..."

mkdir -p generated

python -m grpc_tools.protoc \
    -I. \
    --python_out=./generated \
    --grpc_python_out=./generated \
    hospital.proto

if [ $? -eq 0 ]; then
    touch generated/__init__.py
    echo "✓ Wygenerowano kod gRPC"
else
    echo "✗ Blad generowania"
    exit 1
fi