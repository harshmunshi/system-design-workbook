#!/bin/bash
# Quick installation script for System Design Workbook

set -e

echo "🎓 System Design Workbook - Quick Install"
echo "=========================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv (fast Python package installer)..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo ""
    echo "✅ uv installed successfully!"
    echo ""
    
    # Add to PATH for current session
    export PATH="$HOME/.cargo/bin:$PATH"
else
    echo "✅ uv is already installed"
    echo ""
fi

# Create virtual environment
echo "🔧 Creating virtual environment..."
uv venv
echo ""

# Get the activation command based on OS
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ACTIVATE_CMD=".venv\\Scripts\\activate"
else
    ACTIVATE_CMD="source .venv/bin/activate"
fi

echo "📚 Installing dependencies..."
uv pip install -e ".[docs]"
echo ""

echo "✅ Installation complete!"
echo ""
echo "📖 Next steps:"
echo "   1. Activate the virtual environment:"
echo "      $ACTIVATE_CMD"
echo ""
echo "   2. Start the documentation server:"
echo "      mkdocs serve"
echo ""
echo "   3. Open http://127.0.0.1:8000 in your browser"
echo ""
echo "🚀 Happy learning!"

