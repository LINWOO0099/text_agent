#!/usr/bin/env bash
# Text Agent - Setup Script
# Automates initial setup and installation

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "======================================"
echo "🤖 Text Agent Setup"
echo "======================================"
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    OS="windows"
else
    OS="unknown"
fi

echo "Detected OS: $OS"
echo ""

# Check Python
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo -e "${RED}Python not found! Please install Python 3.11+${NC}"
    exit 1
fi

$PYTHON --version
echo -e "${GREEN}✓ Python found${NC}"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
$PYTHON -m venv venv
echo -e "${GREEN}✓ Virtual environment created${NC}"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OS" == "windows" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo -e "${GREEN}✓ Pip upgraded${NC}"
echo ""

# Ask which mode to install
echo "Select installation mode:"
echo "1) Core (CLI only)"
echo "2) Server (Flask API)"
echo "3) Scheduled (Cron tasks)"
echo "4) Full (All features)"
echo "5) Development (All + testing tools)"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo "Installing core dependencies..."
        pip install -r requirements.txt
        ;;
    2)
        echo "Installing server dependencies..."
        pip install -r requirements-server.txt
        ;;
    3)
        echo "Installing scheduled task dependencies..."
        pip install -r requirements-scheduled.txt
        ;;
    4)
        echo "Installing all dependencies..."
        pip install -r requirements-server.txt
        pip install -r requirements-scheduled.txt
        ;;
    5)
        echo "Installing development dependencies..."
        pip install -r requirements-dev.txt
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create .env file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠ Remember to change SECRET_KEY in production!${NC}"
fi
echo ""

# Create logs directory
mkdir -p logs
echo -e "${GREEN}✓ Logs directory created${NC}"
echo ""

# Summary
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Activate virtual environment:"
if [[ "$OS" == "windows" ]]; then
    echo "   venv\\Scripts\\activate"
else
    echo "   source venv/bin/activate"
fi
echo ""
echo "2. Run the agent:"
echo "   CLI mode:    python text_agent.py"
echo "   Server mode: python server_agent.py"
echo "   Scheduled:   python scheduled_agent.py"
echo ""
echo "3. Test the API:"
echo "   curl http://localhost:5000/health"
echo ""
echo "======================================"
