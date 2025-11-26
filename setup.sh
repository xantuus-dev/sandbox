#!/bin/bash

# LinkedIn AI Business Scraper - Setup Script

echo "=========================================="
echo "LinkedIn AI Business Scraper Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.8"

if (( $(echo "$python_version < $required_version" | bc -l) )); then
    echo "❌ Error: Python 3.8 or higher required (found $python_version)"
    exit 1
fi

echo "✅ Python $python_version found"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✅ pip upgraded"
echo ""

# Install requirements
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your LinkedIn credentials"
    echo "   nano .env"
else
    echo "✅ .env file already exists"
fi
echo ""

# Check Chrome installation
echo "Checking for Google Chrome..."
if command -v google-chrome &> /dev/null || command -v chromium-browser &> /dev/null; then
    echo "✅ Chrome/Chromium found"
else
    echo "⚠️  Warning: Chrome/Chromium not found"
    echo "   Please install Google Chrome for full functionality"
fi
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your LinkedIn credentials:"
echo "   nano .env"
echo ""
echo "2. Activate the virtual environment (if not already active):"
echo "   source venv/bin/activate"
echo ""
echo "3. Run the scraper:"
echo "   python src/linkedin_scraper.py"
echo ""
echo "4. Or try the examples:"
echo "   python src/example_usage.py"
echo ""
echo "⚠️  Remember: This is for educational purposes only!"
echo "   Review README.md for legal and ethical considerations."
echo ""
