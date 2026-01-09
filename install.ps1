# Quick installation script for System Design Workbook (Windows)

Write-Host "🎓 System Design Workbook - Quick Install" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if uv is installed
$uvExists = Get-Command uv -ErrorAction SilentlyContinue

if (-not $uvExists) {
    Write-Host "📦 Installing uv (fast Python package installer)..." -ForegroundColor Yellow
    Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression
    Write-Host ""
    Write-Host "✅ uv installed successfully!" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "✅ uv is already installed" -ForegroundColor Green
    Write-Host ""
}

# Create virtual environment
Write-Host "🔧 Creating virtual environment..." -ForegroundColor Yellow
uv venv
Write-Host ""

# Install dependencies
Write-Host "📚 Installing dependencies..." -ForegroundColor Yellow
uv pip install -e ".[docs]"
Write-Host ""

Write-Host "✅ Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📖 Next steps:" -ForegroundColor Cyan
Write-Host "   1. Activate the virtual environment:" -ForegroundColor White
Write-Host "      .venv\Scripts\activate" -ForegroundColor Yellow
Write-Host ""
Write-Host "   2. Start the documentation server:" -ForegroundColor White
Write-Host "      mkdocs serve" -ForegroundColor Yellow
Write-Host ""
Write-Host "   3. Open http://127.0.0.1:8000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "🚀 Happy learning!" -ForegroundColor Cyan

