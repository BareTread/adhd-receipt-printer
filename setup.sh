#!/bin/bash
# 🚀 ADHD Thermal Printer System Setup

echo "🖨️ ADHD Thermal Printer System Setup"
echo "====================================="
echo

# Check if we're in the right directory
if [ ! -f "README.md" ]; then
    echo "❌ Please run this from the project root directory"
    exit 1
fi

# Create virtual environment
echo "🐍 Setting up Python virtual environment..."
cd core
python3 -m venv printer_env || python -m venv printer_env

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source printer_env/bin/activate || . printer_env/Scripts/activate

# Install requirements
echo "📦 Installing Python packages..."
pip install -r requirements.txt

echo
echo "✅ Setup complete!"
echo
echo "🚀 NEXT STEPS:"
echo "1. Connect your Bluetooth thermal printer"
echo "2. Start mobile server: ./start_mobile"
echo "3. Open browser: http://your-ip:5000"
echo
echo "🖨️ Test printing:"
echo "   python p.py banner 'HELLO WORLD' --port /dev/rfcomm0"
echo
echo "🎯 QR codes:"
echo "   python p.py qr 'https://example.com' --port /dev/rfcomm0"
echo
echo "📱 Mobile interface will be available at:"
echo "   http://localhost:5000 (local)"
echo "   http://your-ip:5000 (mobile devices)"
echo
echo "📚 Read docs/ for detailed instructions"
echo "🔥 Happy productivity printing!"