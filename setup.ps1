# Setup Rombo Voyage (Windows)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) {
  Write-Host "Creating virtual environment (.venv)..."
  python -m venv .venv
}

Write-Host "Installing dependencies from requirements.txt..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\pip.exe install -r requirements.txt

Write-Host "Running migrations + demo seed..."
Push-Location backend
& ..\.venv\Scripts\python.exe manage.py migrate
& ..\.venv\Scripts\python.exe manage.py seed_demo
Pop-Location

Write-Host ""
Write-Host "Ready."
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  cd backend"
Write-Host "  python manage.py runserver"
