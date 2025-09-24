#!/usr/bin/env python3
"""
PROFESSIONAL QR PRINTER - All Three Critical Fixes Applied
Based on expert technical analysis of thermal printer QR issues
"""

import serial
import time
import sys
import glob
import qrcode
from PIL import Image

def find_port():
    """Find thermal printer port"""
    for pat in ("/dev/rfcomm*", "/dev/ttyUSB*", "/dev/ttyACM*"):
        m = sorted(glob.glob(pat))
        if m: return m[0]
    return "/dev/rfcomm0"

def render_qr_matrix(text, scale_x=3, scale_y=2, border=4):
    """
    FIX #2: Render QR with INTEGER module scaling 
    No resampling artifacts - perfect rectangular modules
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,  # More robust
        box_size=1,  # We control scaling ourselves
        border=0     # We handle border manually
    )
    qr.add_data(text)
    qr.make(fit=True)
    mat = qr.get_matrix()  # Boolean matrix
    
    modules = len(mat)
    w = (modules + 2*border) * scale_x
    h = (modules + 2*border) * scale_y
    
    print(f"📐 QR Matrix: {modules}x{modules} modules")
    print(f"🔧 Scaling: {scale_x}x horizontal, {scale_y}x vertical = {scale_x/scale_y:.2f} aspect")
    print(f"📏 Final size: {w}x{h} pixels")
    
    img = Image.new('1', (w, h), 1)  # White background
    
    # Draw each module as perfect rectangle
    for r, row in enumerate(mat):
        for c, module_on in enumerate(row):
            if module_on:
                x0 = (c + border) * scale_x
                y0 = (r + border) * scale_y
                # Fill rectangle with exact pixel boundaries
                for y in range(y0, y0 + scale_y):
                    for x in range(x0, x0 + scale_x):
                        if x < w and y < h:  # Bounds check
                            img.putpixel((x, y), 0)  # Black
    
    return img

def print_professional_qr(text, scale_x=3, scale_y=2):
    """
    Print QR with all three critical fixes applied
    """
    port = find_port()
    print(f"🔌 Connecting to {port}...")
    
    try:
        ser = serial.Serial(port, 9600, timeout=5)
        
        # Reset printer
        ser.write(b'\x1B\x40')  # ESC @
        time.sleep(0.2)
        
        print("✅ Connected! Generating PROFESSIONAL QR...")
        
        # FIX #2: Integer-scaled QR matrix (no resampling)
        qr_img = render_qr_matrix(text, scale_x, scale_y, border=4)
        
        # Print header
        ser.write(b'\nPROFESSIONAL QR CODE:\n')
        ser.write(f'{text}\n'.encode('ascii', 'ignore'))
        ser.write(f'Scale: {scale_x}x{scale_y} = {scale_x/scale_y:.2f} aspect\n'.encode())
        ser.write(f'Size: {qr_img.width}x{qr_img.height}\n\n'.encode())
        
        # FIX #1: Set line spacing to exactly 8 dots (no gaps)
        ser.write(b'\x1B\x33\x08')  # ESC 3 8 - Set line spacing to 8 dots
        
        width = qr_img.width
        height = qr_img.height
        
        print(f"🖨️ Printing with fixed line spacing and integer scaling...")
        
        # Process in 8-pixel vertical strips
        for y in range(0, height, 8):
            bitmap_data = bytearray()
            
            for x in range(width):
                byte_val = 0
                for bit in range(8):
                    pixel_y = y + bit
                    if pixel_y < height:
                        pixel = qr_img.getpixel((x, pixel_y))
                        if pixel == 0:  # Black pixel
                            byte_val |= (1 << (7 - bit))
                
                bitmap_data.append(byte_val)
            
            # FIX #1: ESC * with correct width (number of columns, not bytes)
            # ESC * mode nL nH [data...] where nL+nH*256 = width in pixels
            cmd = b'\x1B\x2A\x00'  # ESC * 0 (8-dot single density)
            cmd += (width & 0xFF).to_bytes(1, 'little')      # nL
            cmd += ((width >> 8) & 0xFF).to_bytes(1, 'little')  # nH  
            cmd += bitmap_data
            
            ser.write(cmd)
            ser.write(b'\n')  # Single line feed using 8-dot spacing
            
            # FIX #3: Minimal delay to prevent thermal saturation
            time.sleep(0.015)  # 15ms - enough to prevent overheating
            
            print(f"  📤 Band {y//8 + 1}/{(height + 7)//8}")
        
        # FIX #1: Reset line spacing to default
        ser.write(b'\x1B\x32')  # ESC 2 - Reset to default line spacing
        
        # Footer
        ser.write(b'\nPROFESSIONAL QR - ALL FIXES APPLIED!\n')
        ser.write(b'- No row gaps (8-dot line spacing)\n')
        ser.write(b'- Integer module scaling\n') 
        ser.write(b'- Controlled thermal timing\n')
        ser.write(b'Should scan perfectly!\n\n')
        
        ser.flush()
        ser.close()
        
        print("✅ PROFESSIONAL QR printed with all fixes!")
        print("🎯 Should have: No gaps, crisp modules, perfect scanning!")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def test_aspect_ratios(text):
    """Test multiple integer scale combinations"""
    
    # Integer scale pairs: (horizontal, vertical) = aspect ratio
    test_ratios = [
        (3, 2),   # 1.50 aspect
        (8, 5),   # 1.60 aspect  
        (5, 3),   # 1.67 aspect
        (2, 1),   # 2.00 aspect
    ]
    
    print("🧪 TESTING INTEGER SCALE RATIOS")
    print("=" * 50)
    
    for i, (scale_x, scale_y) in enumerate(test_ratios):
        aspect = scale_x / scale_y
        print(f"\n🔬 Test {i+1}/4: Scale {scale_x}×{scale_y} (aspect {aspect:.2f})")
        print("-" * 40)
        
        if print_professional_qr(text, scale_x, scale_y):
            print(f"✅ Scale {scale_x}×{scale_y} printed successfully")
        else:
            print(f"❌ Scale {scale_x}×{scale_y} failed")
        
        if i < len(test_ratios) - 1:
            print("\n⏳ Waiting 3 seconds for next test...")
            time.sleep(3)

def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "PROFESSIONAL-QR"
    
    print("🖨️ PROFESSIONAL QR PRINTER - All Critical Fixes")
    print("=" * 60)
    print("Fixes Applied:")
    print("1. ✅ 8-dot line spacing (no row gaps)")
    print("2. ✅ Integer module scaling (no resampling artifacts)")  
    print("3. ✅ Controlled thermal timing (crisp modules)")
    print()
    
    if len(sys.argv) > 2 and sys.argv[2] == "test":
        # Test multiple aspect ratios
        test_aspect_ratios(text)
    else:
        # Single optimal test (based on calibration analysis)
        print("🎯 Printing with optimal 3×2 scaling (1.5 aspect)...")
        print_professional_qr(text, scale_x=3, scale_y=2)

if __name__ == "__main__":
    main()