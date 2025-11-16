# AgriAssist Quick Launch Script for PowerShell
# Run: .\run_agriassist.ps1

Write-Host ""
Write-Host "========================================"  -ForegroundColor Green
Write-Host "  AgriAssist - Agricultural AI System"    -ForegroundColor Green
Write-Host "========================================"  -ForegroundColor Green
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Check if virtual environment exists
if (-not (Test-Path ".agri-venv\Scripts\python.exe")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\.agri-venv\Scripts\Activate.ps1

Write-Host ""
Write-Host "Running AgriAssist Examples..." -ForegroundColor Cyan
Write-Host ""

python examples.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Run other commands:" -ForegroundColor Yellow
Write-Host "  python test_agents.py         - Test all agents" -ForegroundColor White
Write-Host "  python view_logs.py --summary - View logs" -ForegroundColor White
Write-Host "  python demo_orchestrator.py   - Multi-agent demo" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Read-Host "Press Enter to exit"
