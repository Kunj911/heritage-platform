# bootstrap.ps1 - Windows PowerShell environment bootstrapper
$ErrorActionPreference = "Stop"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "Bharat Heritage platform: Local Backend Environment Bootstrap Script" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

# 1. Verify Python Version (Enforce 3.12.x)
Write-Host "[1/5] Verifying Python installation..." -ForegroundColor Blue
$pythonCmd = "python"
$has312 = $false

# Try py launcher first for 3.12
try {
    $pyVersion = & py -3.12 --version 2>&1
    if ($pyVersion -match "Python 3.12") {
        $pythonCmd = "py -3.12"
        $has312 = $true
        Write-Host "Found Python 3.12 via launcher: $pyVersion" -ForegroundColor Green
    }
} catch {}

if (-not $has312) {
    try {
        $pyVersion = & python --version 2>&1
        if ($pyVersion -match "Python 3.12") {
            $has312 = $true
            Write-Host "Found Python: $pyVersion" -ForegroundColor Green
        } else {
            Write-Host "Found default Python version $pyVersion, but Python 3.12.x is required." -ForegroundColor Yellow
        }
    } catch {}
}

if (-not $has312) {
    Write-Host "ERROR: Python 3.12.x is not installed or not in PATH." -ForegroundColor Red
    Write-Host "Please download and install Python 3.12.x from https://www.python.org/downloads/release/python-3123/" -ForegroundColor Yellow
    Exit 1
}

# 2. Setup Virtual Environment
Write-Host "[2/5] Setting up virtual environment..." -ForegroundColor Blue
$venvDir = Join-Path (Get-Location) ".venv"
if (-not (Test-Path $venvDir)) {
    Write-Host "Creating virtual environment in $venvDir using $pythonCmd..." -ForegroundColor Yellow
    if ($pythonCmd -eq "py -3.12") {
        & py -3.12 -m venv .venv
    } else {
        & python -m venv .venv
    }
    Write-Host "Virtual environment created." -ForegroundColor Green
} else {
    Write-Host "Virtual environment already exists in $venvDir." -ForegroundColor Green
}

# Activate virtual environment in local process scope for installation
$venvPip = Join-Path $venvDir "Scripts\pip.exe"
$venvPython = Join-Path $venvDir "Scripts\python.exe"

# 3. Install Dependencies
Write-Host "[3/5] Installing backend dependencies..." -ForegroundColor Blue
Write-Host "Upgrading pip..." -ForegroundColor Yellow
& $venvPython -m pip install --upgrade pip

$reqPath = Join-Path (Get-Location) "apps\backend\requirements.txt"
if (Test-Path $reqPath) {
    Write-Host "Installing packages from $reqPath..." -ForegroundColor Yellow
    & $venvPip install -r $reqPath
    Write-Host "Dependencies installed successfully." -ForegroundColor Green
} else {
    Write-Host "ERROR: requirements.txt not found at $reqPath!" -ForegroundColor Red
    Exit 1
}

# 4. Configure local environment variables
Write-Host "[4/5] Configuring environment variables..." -ForegroundColor Blue
$backendEnv = Join-Path (Get-Location) "apps\backend\.env"
$backendEnvExample = Join-Path (Get-Location) "apps\backend\.env.example"
if (-not (Test-Path $backendEnv)) {
    if (Test-Path $backendEnvExample) {
        Write-Host "Copying $backendEnvExample to $backendEnv..." -ForegroundColor Yellow
        Copy-Item $backendEnvExample $backendEnv
        Write-Host "Created backend .env config file. Please check its contents and customize secrets if needed." -ForegroundColor Green
    } else {
        Write-Host "WARNING: .env.example template not found at $backendEnvExample. Skipping." -ForegroundColor Yellow
    }
} else {
    Write-Host "Backend .env file already exists." -ForegroundColor Green
}

# 5. DB Migration Instructions
Write-Host "[5/5] Checking database setup and running migrations..." -ForegroundColor Blue
Write-Host "Database status check:" -ForegroundColor Yellow
Write-Host "Make sure your PostgreSQL and Redis instances are running (e.g. via 'docker-compose up -d postgres redis')." -ForegroundColor Cyan
Write-Host "To run migrations manually:" -ForegroundColor Cyan
Write-Host "  1. Activate virtual environment: .\.venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "  2. Go to backend app: cd apps\backend" -ForegroundColor Cyan
Write-Host "  3. Run: alembic upgrade head" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start the development server:" -ForegroundColor Cyan
Write-Host "  uvicorn app.main:app --reload --port 8000" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "Bootstrap completed. Happy coding!" -ForegroundColor Green
