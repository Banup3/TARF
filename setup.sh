#!/bin/bash

echo "========================================"
echo "eCourts Fetcher - Setup Script"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.7+ from https://www.python.org/"
    exit 1
fi

echo "Python found!"
python3 --version
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip is not installed"
    echo "Please install pip"
    exit 1
fi

echo "Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "========================================"
echo "Setup completed successfully!"
echo "========================================"
echo ""
echo "You can now use the tool:"
echo "  python3 ecourts_fetcher.py --help"
echo ""
echo "To start the web API:"
echo "  python3 web_api.py"
echo ""
echo "See QUICKSTART.md for usage examples."
echo ""
