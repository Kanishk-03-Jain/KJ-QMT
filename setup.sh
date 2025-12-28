#!/bin/bash
# Setup script for KJ-QMT

cd "$(dirname "$0")"

echo "Setting up KJ-QMT..."
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo ""
echo "Setup complete!"
echo ""
echo "To run the backend:"
echo "  ./run_backend.sh"
echo ""
echo "To run the frontend (in a new terminal):"
echo "  ./run_frontend.sh"
echo ""

