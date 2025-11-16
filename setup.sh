#!/bin/bash
# Setup script for Ontario Restaurant Scraper

echo "================================"
echo "Ontario Restaurant Scraper Setup"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies."
    exit 1
fi

echo ""
echo "Checking for Google Chrome..."
if command -v google-chrome &> /dev/null || command -v chrome &> /dev/null || [ -d "/Applications/Google Chrome.app" ]; then
    echo "✓ Chrome found"
else
    echo "⚠️  Chrome not found. Please install from: https://www.google.com/chrome/"
fi

echo ""
echo "================================"
echo "✅ Setup complete!"
echo "================================"
echo ""
echo "To run the scraper, use:"
echo "  python3 restaurant_scraper.py"
echo ""
