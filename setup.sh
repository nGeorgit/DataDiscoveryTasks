#!/bin/bash

# Exit on error
set -e

echo "🚀 Initializing Project Setup..."

# 1. Python Setup
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists."
fi

source venv/bin/activate

if [ -f "requirements.txt" ]; then
    echo "⬇️ Installing Python dependencies..."
    pip install -r requirements.txt
else
    echo "⚠️ requirements.txt not found!"
fi

# 2. Frontend Setup
if [ -d "VisualApp/frontend" ]; then
    echo "🎨 Setting up Frontend..."
    cd VisualApp/frontend
    if [ ! -d "node_modules" ]; then
        echo "⬇️ Installing Node modules..."
        npm install
    else
        echo "✅ Node modules already installed."
    fi
    cd ../..
else
    echo "⚠️ VisualApp/frontend directory not found!"
fi

# 3. Permissions
chmod +x VisualApp/run.sh

echo "✨ Setup complete! You can now run the app with:"
echo "   ./VisualApp/run.sh"
