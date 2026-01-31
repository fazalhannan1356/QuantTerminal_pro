#!/bin/bash

echo ""
echo "=========================================="
echo "  Quant Trading Terminal - Quick Start"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install/upgrade dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""

# Launch Streamlit app
echo "=========================================="
echo "  Starting Quant Trading Terminal..."
echo "=========================================="
echo ""
echo "Opening browser at http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""
streamlit run app.py
