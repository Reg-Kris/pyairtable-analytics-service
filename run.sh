#!/bin/bash
# Simple script to run the analytics service

echo "🚀 Starting Analytics Service..."

# Install dependencies
pip install -r requirements.txt

# Run the service
python3 main.py

echo "✨ Service started on http://localhost:8000"
echo "📖 API documentation: http://localhost:8000/docs"