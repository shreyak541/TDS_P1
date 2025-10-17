#!/bin/bash

# LLM Code Deployment - Setup Script
# This script helps set up the development environment

set -e  # Exit on any error

echo "🚀 Setting up LLM Code Deployment Project"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your actual credentials:"
    echo "   - SECRET_KEY: Your application secret"
    echo "   - GITHUB_TOKEN: Your GitHub personal access token"
    echo "   - GITHUB_USERNAME: Your GitHub username"
    echo "   - LLM_API_KEY: Your OpenAI API key"
fi

# Create logs directory
mkdir -p logs

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your credentials"
echo "2. Run tests: python -m pytest tests/"
echo "3. Start server: python src/main.py"
echo "4. Check health: python cli.py health"
echo "5. Test sample task: python cli.py test-task --task sum-of-sales --email your@email.com --secret your_secret"