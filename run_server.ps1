# PowerShell script to run HobbyHub Django server

$projectPath = "C:\Users\aksha\OneDrive\Desktop\hobbyhub_clean"
Set-Location $projectPath

# Activate virtual environment
& '.\.venv\Scripts\Activate.ps1'

Write-Host "Starting HobbyHub Django Server..." -ForegroundColor Green
Write-Host "Server will be available at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host ""

# Run Django development server
python manage.py runserver 127.0.0.1:8000
