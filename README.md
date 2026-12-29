# 🖨️ ADHD Thermal Printer Productivity System

A Bluetooth thermal receipt printer system designed for ADHD productivity, featuring mobile task printing and perfect QR code generation.

## ✨ Features

- **📱 Mobile Web Interface** - Print tasks from any smartphone
- **🎯 QR Code Printing** - Reliable, scannable QR codes with aspect ratio correction
- **⚡ Quick Task Entry** - Simple Qt-based desktop interface
- **🔄 ADHD-Optimized** - Instant physical feedback through printed receipts

## 🚀 Quick Start

### 1. Setup Environment
```bash
cd core
python -m venv printer_env
source printer_env/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 2. Start Mobile Server
```bash
./start_mobile
# Opens web interface on http://your-ip:5000
```

### 3. Desktop Quick Tasks
```bash
# Requires Qt setup (see docs)
python qt_enhanced.py
```

## 📱 Mobile Interface

Access from any smartphone browser:
- **Add tasks** with priority levels (NOW, TODAY, LATER)
- **Print instantly** to thermal printer
- **Track completion** with printed receipts

## 🖨️ Printer Commands

### QR Code Printing
```bash
python p.py qr "https://example.com" --port /dev/rfcomm0
```

### Text Banners
```bash
python p.py banner "TASK COMPLETE!" --port /dev/rfcomm0
```

### Image Printing
```bash
python p.py image photo.png --port /dev/rfcomm0
```

## 🎯 QR Code Breakthrough

This system includes a **professional QR printing solution** that fixes common thermal printer issues:

- ✅ **Perfect aspect ratio** (3×2 integer scaling)
- ✅ **No horizontal gaps** (8-dot line spacing fix)  
- ✅ **Reliable scanning** (controlled thermal timing)

See `examples/professional_qr_fixed.py` for the technical implementation.

## 📂 Directory Structure

```
core/                   # Main application files
├── mobile_web_server.py   # Flask web interface
├── qt_enhanced.py         # Desktop Qt interface  
├── p.py                   # Command-line printer
├── start_mobile           # Mobile server launcher
├── data/                  # Task storage
└── printer_env/           # Python virtual environment

examples/               # QR calibration and examples
├── professional_qr_fixed.py  # Perfect QR printing
├── manual_calibration.py     # Printer calibration
└── thermal_calibration.py    # Aspect ratio testing

docs/                   # Documentation
└── COMPREHENSIVE_HANDOVER_REPORT.md  # Full technical details
```

## 🛠️ Hardware Requirements

- **Thermal Printer**: 57-58mm Bluetooth receipt printer
- **Paper**: Standard thermal receipt paper (57mm)
- **Connection**: Bluetooth SPP (appears as serial port)
- **Tested**: Jolimark TP510 (but works with most ESC/POS printers)

## 🧠 ADHD Design Principles

- **Instant Gratification**: Immediate physical output
- **Micro-Tasks**: 2-5 minute task breakdown
- **External Memory**: Reduces cognitive load
- **Tactile Feedback**: Physical receipts provide dopamine rewards

## 📋 Task Management

The system supports three priority levels:
- **🚨 NOW**: Immediate action required
- **📅 TODAY**: Complete today
- **⏳ LATER**: Future tasks

All tasks are stored in JSON format and can be printed instantly from mobile or desktop interfaces.

## 🔧 Technical Features

### QR Code Innovation
- **Integer scaling** prevents resampling artifacts
- **Aspect ratio correction** for thermal printer distortion
- **8-dot line spacing** eliminates horizontal gaps
- **Controlled timing** prevents thermal saturation

### Web Interface
- **Responsive design** works on all devices
- **Real-time printing** with immediate feedback
- **Task persistence** with JSON storage
- **Mobile-optimized** touch interface

## 🚀 Getting Started

1. **Connect your thermal printer** via Bluetooth
2. **Run the mobile server**: `./start_mobile`
3. **Open browser** on phone: `http://your-ip:5000`
4. **Start printing tasks** and boost productivity!

## 📊 Success Stories

This system has successfully processed hundreds of tasks as evidenced by the mobile server logs showing consistent daily usage for:
- Task tracking and completion
- Habit formation through physical rewards  
- ADHD-focused productivity workflows
- Reliable QR code generation for external systems

## 🤝 Contributing

This system represents a breakthrough in thermal printer QR reliability. The QR printing solution alone solves issues that have plagued thermal printing for years.

## 📄 License

[MIT + No Capture 1.1 with a permanent Anthropic exclusion](LICENSE).

---

**🎯 Ready to revolutionize your productivity with physical task printing!**