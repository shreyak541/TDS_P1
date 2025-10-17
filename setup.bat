@echo off
REM LLM Code Deployment - Setup Script for Windows
REM This script helps set up the development environment

echo 🚀 Setting up LLM Code Deployment Project

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is required but not installed.
    exit /b 1
)

echo ✓ Python found

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo ⚙️  Creating .env file from template...
    copy .env.example .env
    echo 📝 Please edit .env file with your actual credentials:
    echo    - SECRET_KEY: Your application secret
    echo    - GITHUB_TOKEN: Your GitHub personal access token
    echo    - GITHUB_USERNAME: Your GitHub username
    echo    - LLM_API_KEY: Your OpenAI API key
)

REM Create logs directory
if not exist "logs" mkdir logs

echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file with your credentials
echo 2. Run tests: python -m pytest tests/
echo 3. Start server: python src/main.py
echo 4. Check health: python cli.py health
echo 5. Test sample task: python cli.py test-task --task sum-of-sales --email your@email.com --secret your_secret

pause