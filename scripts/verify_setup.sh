#!/bin/bash
# FinResearchOS Setup Verification Script

set -e

echo "=== FinResearchOS Setup Verification ==="
echo ""

# Check Python
echo "1. Checking Python..."
if command -v python3 &> /dev/null; then
    python3 --version
    echo "✓ Python found"
else
    echo "✗ Python not found"
    exit 1
fi

# Check Node.js
echo ""
echo "2. Checking Node.js..."
if command -v node &> /dev/null; then
    node --version
    echo "✓ Node.js found"
else
    echo "✗ Node.js not found"
    exit 1
fi

# Check Docker
echo ""
echo "3. Checking Docker..."
if command -v docker &> /dev/null; then
    docker --version
    echo "✓ Docker found"
else
    echo "⚠ Docker not found (optional for manual setup)"
fi

# Check backend structure
echo ""
echo "4. Checking backend structure..."
BACKEND_FILES=(
    "backend/app/main.py"
    "backend/app/core/config.py"
    "backend/app/services/asset_analysis.py"
    "backend/app/providers/csv_provider.py"
    "backend/requirements.txt"
    "backend/data/samples/sample_ohlcv.csv"
)

for file in "${BACKEND_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "✓ $file"
    else
        echo "✗ $file missing"
        exit 1
    fi
done

# Check frontend structure
echo ""
echo "5. Checking frontend structure..."
FRONTEND_FILES=(
    "frontend/package.json"
    "frontend/src/app/page.tsx"
    "frontend/src/app/asset-terminal/page.tsx"
    "frontend/src/lib/api.ts"
)

for file in "${FRONTEND_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "✓ $file"
    else
        echo "✗ $file missing"
        exit 1
    fi
done

# Check sample data
echo ""
echo "6. Checking sample data..."
SAMPLE_ROWS=$(wc -l < "backend/data/samples/sample_ohlcv.csv")
if [ "$SAMPLE_ROWS" -ge 300 ]; then
    echo "✓ Sample data has $SAMPLE_ROWS rows"
else
    echo "✗ Sample data has only $SAMPLE_ROWS rows (expected >= 300)"
    exit 1
fi

# Check environment file
echo ""
echo "7. Checking environment configuration..."
if [ -f ".env.example" ]; then
    echo "✓ .env.example exists"
else
    echo "✗ .env.example missing"
    exit 1
fi

if [ -f ".gitignore" ]; then
    echo "✓ .gitignore exists"
else
    echo "✗ .gitignore missing"
    exit 1
fi

echo ""
echo "=== Verification Complete ==="
echo ""
echo "To start the application:"
echo ""
echo "Option 1: Docker Compose (recommended)"
echo "  cp .env.example .env"
echo "  # Edit .env with your TUSHARE_TOKEN (optional)"
echo "  docker compose up --build"
echo ""
echo "Option 2: Manual setup"
echo "  # Terminal 1 - Backend"
echo "  cd backend"
echo "  python3 -m venv venv"
echo "  source venv/bin/activate"
echo "  pip install -r requirements.txt"
echo "  uvicorn app.main:app --reload"
echo ""
echo "  # Terminal 2 - Frontend"
echo "  cd frontend"
echo "  npm install"
echo "  npm run dev"
echo ""
echo "Access points:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
