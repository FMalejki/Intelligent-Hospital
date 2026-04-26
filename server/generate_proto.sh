#!/bin/bash

# Script to generate Python gRPC code from proto file

echo "Generating Python gRPC code from hospital.proto..."

# Create generated directory if it doesn't exist
mkdir -p generated

# Generate Python code
python -m grpc_tools.protoc \
    -I. \
    --python_out=./generated \
    --grpc_python_out=./generated \
    hospital.proto

# Check if generation was successful
if [ $? -eq 0 ]; then
    echo "✓ Successfully generated Python gRPC code"
    echo "  - generated/hospital_pb2.py"
    echo "  - generated/hospital_pb2_grpc.py"
    
    # Create __init__.py to make it a package
    touch generated/__init__.py
    
    echo "✓ Created generated/__init__.py"
else
    echo "✗ Failed to generate Python gRPC code"
    exit 1
fi

# Made with Bob
