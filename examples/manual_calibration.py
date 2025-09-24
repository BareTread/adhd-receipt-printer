#!/usr/bin/env python3
"""
MANUAL CALIBRATION - Create calibration image and use p.py to print it
"""

import sys
import os
from PIL import Image, ImageDraw

def create_calibration_image():
    """Create a 100x100 calibration square image"""
    
    # Create 100x100 image
    img = Image.new('RGB', (100, 100), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw checkerboard pattern for easy measurement
    for x in range(0, 100, 10):
        for y in range(0, 100, 10):
            if (x//10 + y//10) % 2 == 0:
                draw.rectangle([x, y, x+9, y+9], fill='black')
    
    # Add corner markers for precise measurement
    draw.rectangle([0, 0, 5, 5], fill='black')      # Top-left
    draw.rectangle([95, 0, 99, 5], fill='black')    # Top-right  
    draw.rectangle([0, 95, 5, 99], fill='black')    # Bottom-left
    draw.rectangle([95, 95, 99, 99], fill='black')  # Bottom-right
    
    # Add center cross for reference
    draw.line([45, 50, 55, 50], fill='black', width=2)  # Horizontal
    draw.line([50, 45, 50, 55], fill='black', width=2)  # Vertical
    
    return img

def create_test_qr_with_stretch(stretch_factor, box_size=4, border=3):
    """Create QR code with stretch factor applied"""
    
    try:
        import qrcode
    except ImportError:
        print("❌ qrcode module not available")
        return None
    
    # Generate QR with larger box and border to fix cramming
    qr = qrcode.QRCode(version=1, box_size=box_size, border=border, error_correction=qrcode.constants.ERROR_CORRECT_L)
    qr.add_data(f"CALIBRATED-{stretch_factor}")
    qr.make(fit=True)
    
    # Create image
    original = qr.make_image(fill_color="black", back_color="white").convert('RGB')
    
    # Apply stretch
    new_width = int(original.width * stretch_factor)
    stretched = original.resize((new_width, original.height), Image.NEAREST)
    
    return stretched

def main():
    print("🖨️ MANUAL CALIBRATION TOOL")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        # Test QR with stretch factor
        try:
            stretch = float(sys.argv[1])
            print(f"🧪 Creating calibrated QR with stretch factor: {stretch}")
            
            qr_img = create_test_qr_with_stretch(stretch)
            if qr_img:
                qr_path = "/home/alin/organizer/calibrated_qr.png"
                qr_img.save(qr_path)
                print(f"💾 Saved calibrated QR: {qr_path}")
                print(f"🖨️ Now run: source printer_env/bin/activate && python3 p.py image {qr_path} --port /dev/rfcomm0")
            else:
                print("❌ Failed to create QR image")
                
        except ValueError:
            print("❌ Invalid stretch factor. Example: python3 manual_calibration.py 1.75")
    else:
        # Create calibration square
        print("📐 Creating 100x100 calibration square...")
        
        cal_img = create_calibration_image()
        cal_path = "/home/alin/organizer/calibration_square.png"
        cal_img.save(cal_path)
        
        print(f"💾 Saved calibration image: {cal_path}")
        print(f"🖨️ Print command: source printer_env/bin/activate && python3 p.py image {cal_path} --port /dev/rfcomm0")
        print()
        print("📏 AFTER PRINTING:")
        print("1. Measure the printed square with a ruler")
        print("2. Width = _____ mm, Height = _____ mm")
        print("3. Calculate: stretch_factor = width ÷ height")
        print("4. Test: python3 manual_calibration.py [your_factor]")

if __name__ == "__main__":
    main()