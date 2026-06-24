#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0;39m' # No Color

echo -e "${CYAN}======================================================================${NC}"
echo -e "${CYAN}Bharat Heritage platform: Local Backend Environment Bootstrap Script${NC}"
echo -e "${CYAN}======================================================================${NC}"

# 1. Verify Python Version (Enforce 3.12.x)
echo -e "${BLUE}[1/5] Verifying Python installation...${NC}"
PYTHON_CMD=""

if command -v python3.12 &> /dev/null; then
    PYTHON_CMD="python3.12"
elif command -v python3 &> /dev/null; then
    VER=$(python3 --version)
    if [[ $VER == *"Python 3.12"* ]]; then
        PYTHON_CMD="python3"
    else
        echo -e "${YELLOW}Found default python3 version $VER, but Python 3.12.x is required.${NC}"
    fi
fi

if [ -z "$PYTHON_CMD" ]; then
    echo -e "${RED}ERROR: Python 3.12.x was not found.${NC}"
    echo -e "${YELLOW}Please install Python 3.12 using your package manager (e.g. brew install python@3.12 or apt-get install python3.12).${NC}"
    exit 1
fi
echo -e "${GREEN}Using: $PYTHON_CMD ($($PYTHON_CMD --version))${NC}"

# 2. Setup Virtual Environment
echo -e "${BLUE}[2/5] Setting up virtual environment...${NC}"
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}Creating virtual environment in .venv using $PYTHON_CMD...${NC}"
    $PYTHON_CMD -m venv .venv
    echo -e "${GREEN}Virtual environment created.${NC}"
else
    echo -e "${GREEN}Virtual environment already exists in .venv.${NC}"
fi

# 3. Install Dependencies
echo -e "${BLUE}[3/5] Installing backend dependencies...${NC}"
echo -e "${YELLOW}Upgrading pip...${NC}"
.venv/bin/pip install --upgrade pip

if [ -f "apps/backend/requirements.txt" ]; then
    echo -e "${YELLOW}Installing packages from apps/backend/requirements.txt...${NC}"
    .venv/bin/pip install -r apps/backend/requirements.txt
    echo -e "${GREEN}Dependencies installed successfully.${NC}"
else
    echo -e "${RED}ERROR: requirements.txt not found at apps/backend/requirements.txt!${NC}"
    exit 1
fi

# 4. Configure local environment variables
echo -e "${BLUE}[4/5] Configuring environment variables...${NC}"
if [ ! -f "apps/backend/.env" ]; then
    if [ -f "apps/backend/.env.example" ]; then
        echo -e "${YELLOW}Copying apps/backend/.env.example to apps/backend/.env...${NC}"
        cp apps/backend/.env.example apps/backend/.env
        echo -e "${GREEN}Created backend .env config file. Please check its contents and customize secrets if needed.${NC}"
    else
        echo -e "${YELLOW}WARNING: .env.example template not found at apps/backend/.env.example. Skipping.${NC}"
    fi
else
    echo -e "${GREEN}Backend .env file already exists.${NC}"
fi

# 5. DB Migration Instructions
echo -e "${BLUE}[5/5] Checking database setup and running migrations...${NC}"
echo -e "${YELLOW}Database status check:${NC}"
echo -e "${CYAN}Make sure your PostgreSQL and Redis instances are running (e.g. via 'docker-compose up -d postgres redis').${NC}"
echo -e "${CYAN}To run migrations manually:${NC}"
echo -e "${CYAN}  1. Activate virtual environment: source .venv/bin/activate${NC}"
echo -e "${CYAN}  2. Go to backend app: cd apps/backend${NC}"
echo -e "${CYAN}  3. Run: alembic upgrade head${NC}"
echo -e "${CYAN}${NC}"
echo -e "${CYAN}To start the development server:${NC}"
echo -e "${CYAN}  uvicorn app.main:app --reload --port 8000${NC}"
echo -e "${CYAN}======================================================================${NC}"
echo -e "${GREEN}Bootstrap completed. Happy coding!${NC}"
