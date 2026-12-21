#!/bin/bash

# 🜀 SCADA System - Quick Start

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║   🜀 SCADA System - Multi-speed Architecture              🜀   ║"
echo "║   Quick Start Installation                                   ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

echo "✓ Docker found"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker Compose found"
echo ""

# Build and run
echo "📦 Building SCADA System..."
echo ""

docker-compose build --no-cache

if [ $? -eq 0 ]; then
    echo ""
    echo "🚀 Starting SCADA System..."
    echo ""
    
    docker-compose up -d
    
    echo ""
    echo "✓ System started!"
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║   📡 API Server                                              ║"
    echo "║   URL: http://localhost:3000                                 ║"
    echo "║   Docs: http://localhost:3000/api/docs                       ║"
    echo "║                                                              ║"
    echo "║   🖥️ Frontend (via Nginx)                                     ║"
    echo "║   URL: http://localhost                                      ║"
    echo "║                                                              ║"
    echo "║   🗄️ Database                                                 ║"
    echo "║   Host: localhost:5432                                       ║"
    echo "║   User: scada_user                                           ║"
    echo "║   Pass: scada_password                                       ║"
    echo "║                                                              ║"
    echo "║   📍 Redis Cache                                              ║"
    echo "║   Host: localhost:6379                                       ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo "💡 Useful commands:"
    echo ""
    echo "  View logs:        docker-compose logs -f scada-backend"
    echo "  Stop system:      docker-compose down"
    echo "  Restart system:   docker-compose restart"
    echo "  Shell access:     docker-compose exec scada-backend sh"
    echo ""
    echo "📚 Documentation: Check README.md for full details"
    echo ""
else
    echo "❌ Build failed. Check error messages above."
    exit 1
fi
