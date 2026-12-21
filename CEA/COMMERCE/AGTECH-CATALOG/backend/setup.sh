#!/bin/bash
# AgTech Platform — Quick Start Script

echo "🚀 AgTech Platform Quick Start"
echo "=============================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.11+"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Navigate to backend
cd backend || exit 1

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python -c "from database import init_db; init_db()"

# Load sample data
echo "📝 Loading sample data..."
python load_samples.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Starting API server..."
echo "   → http://localhost:8000"
echo "   → Docs: http://localhost:8000/docs"
echo ""
echo "💻 Frontend:"
echo "   → Catalog: Open frontend/index.html in browser"
echo "   → Admin: Open admin/index.html in browser"
echo ""
echo "🚀 Run: python -m uvicorn main:app --reload"
