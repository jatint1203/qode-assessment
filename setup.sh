#!/bin/bash

# Setup script for Market Intelligence System

echo "Setting up Market Intelligence System..."
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p logs storage analysis/plots utils

# Download ChromeDriver info
echo ""
echo "IMPORTANT: Please ensure ChromeDriver is installed and in your PATH"
echo "Download from: https://chromedriver.chromium.org/"
echo ""
echo "Setup complete!"
echo ""
echo "To activate the virtual environment in the future, run:"
echo "source venv/bin/activate"
echo ""
echo "Then run the system with:"
echo "python main.py"



