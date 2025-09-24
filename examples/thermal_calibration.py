#!/usr/bin/env python3
"""
THERMAL PRINTER CALIBRATION TOOL
Creates precise measurement grids to determine exact distortion factor
"""

import serial
import time
import sys
import glob
from PIL import Image, ImageDraw, ImageFont

def find_port():
    """Find thermal printer port"""
    for pat in ("/dev/rfcomm*", "/dev/ttyUSB*", "/dev/ttyACM*"):
        m = sorted(glob.glob(pat))
        if m: return m[0]
    return "/dev/rfcomm0"

def create_calibration_grid(size=100, grid_spacing=10):
    """Create a perfect square calibration grid"""
    
    # Create white background
    img = Image.new('1', (size, size), 1)  # 1 = white
    draw = ImageDraw.Draw(img)
    
    # Draw checkerboard pattern
    for x in range(0, size, grid_spacing):
        for y in range(0, size, grid_spacing):
            # Alternating pattern
            if (x//grid_spacing + y//grid_spacing) % 2 == 0:
                draw.rectangle([x, y, x+grid_spacing-1, y+grid_spacing-1], fill=0)  # Black
    
    # Add corner markers for precise measurement
    corner_size = 5
    # Top-left corner
    draw.rectangle([0, 0, corner_size, corner_size], fill=0)
    # Top-right corner  
    draw.rectangle([size-corner_size, 0, size-1, corner_size], fill=0)
    # Bottom-left corner
    draw.rectangle([0, size-corner_size, corner_size, size-1], fill=0)
    # Bottom-right corner
    draw.rectangle([size-corner_size, size-corner_size, size-1, size-1], fill=0)
    
    return img

def create_ruler_marks(width=200, height=50):
    """Create ruler with mm markings for measurement"""
    
    img = Image.new('1', (width, height), 1)  # White background
    draw = ImageDraw.Draw(img)
    
    # Assume 8 pixels per mm (approximate for thermal printers)
    pixels_per_mm = 8
    
    for mm in range(0, width//pixels_per_mm):
        x = mm * pixels_per_mm
        if mm % 10 == 0:  # Every 10mm - long mark
            draw.line([x, 0, x, height//2], fill=0, width=2)
        elif mm % 5 == 0:  # Every 5mm - medium mark
            draw.line([x, 0, x, height//3], fill=0, width=1)
        else:  # Every 1mm - short mark
            draw.line([x, 0, x, height//4], fill=0, width=1)
    
    return img

def print_calibration_test():
    """Print comprehensive calibration test"""
    
    port = find_port()
    print(f"🔌 Connecting to {port} for CALIBRATION...")
    
    try:
        ser = serial.Serial(port, 9600, timeout=5)
        
        # Reset printer
        ser.write(b'\x1B\x40')  # ESC @
        time.sleep(0.1)
        
        print("✅ Connected! Generating calibration patterns...")
        
        # Print header
        ser.write(b'\n' + b'='*32 + b'\n')
        ser.write(b'THERMAL PRINTER CALIBRATION\n')
        ser.write(b'Jolimark TP510 Distortion Test\n')
        ser.write(b'='*32 + b'\n\n')
        
        # Test 1: Perfect 100x100 square grid
        print("📐 Creating 100x100 calibration grid...")
        grid_img = create_calibration_grid(100, 10)
        
        ser.write(b'TEST 1: 100x100 PIXEL SQUARE\n')
        ser.write(b'Expected: Perfect square\n')
        ser.write(b'Measure: Width vs Height\n\n')
        
        # Print the calibration grid
        print_bitmap_image(ser, grid_img, "CALIBRATION GRID")
        
        # Test 2: Ruler for measurement
        print("📏 Creating measurement ruler...")
        ruler_img = create_ruler_marks(160, 30)
        
        ser.write(b'\nTEST 2: MEASUREMENT RULER\n')
        ser.write(b'Marks every 1mm (approx)\n')
        ser.write(b'Use for precise measurement\n\n')
        
        print_bitmap_image(ser, ruler_img, "RULER")
        
        # Test 3: Different grid sizes
        print("📊 Creating multiple test grids...")
        for size in [50, 75, 125]:
            test_grid = create_calibration_grid(size, max(5, size//10))
            ser.write(f'\nTEST GRID: {size}x{size} pixels\n'.encode())
            print_bitmap_image(ser, test_grid, f"{size}x{size}")
        
        # Instructions
        ser.write(b'\n' + b'='*32 + b'\n')
        ser.write(b'MEASUREMENT INSTRUCTIONS:\n')
        ser.write(b'1. Use ruler to measure 100x100 grid\n')
        ser.write(b'2. Calculate: stretch = width/height\n')
        ser.write(b'3. Apply stretch to QR codes\n')
        ser.write(b'4. Test with smaller grids for verification\n')
        ser.write(b'='*32 + b'\n\n')
        
        ser.flush()
        ser.close()
        
        print("✅ CALIBRATION TEST PRINTED!")
        print("📏 Measure the 100x100 grid with a ruler:")
        print("   1. Measure width (horizontal)")
        print("   2. Measure height (vertical)")
        print("   3. Calculate: stretch_factor = measured_width / measured_height")
        print("   4. Use this factor for QR code compensation")
        
        return True
        
    except Exception as e:
        print(f"❌ Calibration failed: {e}")
        return False

def print_bitmap_image(ser, img, label="IMAGE"):
    """Print bitmap image using ESC/POS 8-dot vertical packing"""
    
    width_bytes = (img.width + 7) // 8
    height = img.height
    
    print(f"🖨️ Printing {label}: {img.width}x{img.height}")
    
    # Process image in 8-pixel vertical strips
    for y in range(0, height, 8):
        strip_height = min(8, height - y)
        
        # Create bitmap data for this 8-pixel vertical strip
        bitmap_data = bytearray()
        
        for x in range(img.width):
            # Pack 8 vertical pixels into one byte
            byte_val = 0
            for bit in range(8):
                pixel_y = y + bit
                if pixel_y < height:
                    pixel = img.getpixel((x, pixel_y))
                    if pixel == 0:  # Black pixel
                        byte_val |= (1 << (7 - bit))  # MSB first
            
            bitmap_data.append(byte_val)
        
        # Pad to byte boundary if needed
        while len(bitmap_data) % width_bytes != 0:
            bitmap_data.append(0)
        
        # Send ESC * command for this strip
        cmd = b'\x1B\x2A\x00'  # ESC * 0 - 8-dot single density
        cmd += len(bitmap_data).to_bytes(2, 'little')
        cmd += bitmap_data
        
        ser.write(cmd)
        ser.write(b'\n')  # Line feed to print the strip
        
        time.sleep(0.05)
    
    ser.write(b'\n')  # Extra line after image

def print_test_qr_with_factor(stretch_factor):
    """Test QR with user-measured stretch factor"""
    
    port = find_port()
    
    try:
        ser = serial.Serial(port, 9600, timeout=5)
        ser.write(b'\x1B\x40')  # Reset
        
        print(f"🧪 Testing QR with stretch factor: {stretch_factor}")
        
        import qrcode
        
        # Generate test QR
        qr = qrcode.QRCode(version=1, box_size=3, border=2, error_correction=qrcode.constants.ERROR_CORRECT_L)
        qr.add_data("CALIBRATED-QR")
        qr.make(fit=True)
        
        # Create and stretch image
        original_img = qr.make_image(fill_color="black", back_color="white").convert('1')
        new_width = int(original_img.width * stretch_factor)
        stretched_img = original_img.resize((new_width, original_img.height), Image.NEAREST)
        
        ser.write(f'\nCALIBRATED QR CODE:\n'.encode())
        ser.write(f'Stretch Factor: {stretch_factor:.3f}\n'.encode())
        ser.write(f'Size: {original_img.width}x{original_img.height} -> {stretched_img.width}x{stretched_img.height}\n\n'.encode())
        
        print_bitmap_image(ser, stretched_img, f"QR-{stretch_factor}")
        
        ser.write(b'Should appear SQUARE!\n')
        ser.write(b'Test scanning now!\n\n')
        
        ser.flush()
        ser.close()
        
        print(f"✅ Calibrated QR printed with factor {stretch_factor}")
        return True
        
    except Exception as e:
        print(f"❌ QR test failed: {e}")
        return False

def main():
    print("🖨️ THERMAL PRINTER CALIBRATION TOOL")
    print("=" * 60)
    print("Purpose: Determine exact distortion factor for Jolimark TP510")
    print("Method: Print calibration grids, measure, calculate compensation\n")
    
    if len(sys.argv) > 1:
        try:
            # User provided stretch factor to test
            stretch = float(sys.argv[1])
            print(f"🧪 Testing provided stretch factor: {stretch}")
            print_test_qr_with_factor(stretch)
        except ValueError:
            print("❌ Invalid stretch factor. Use: python thermal_calibration.py 1.75")
    else:
        # Print calibration patterns
        print("📐 Printing calibration patterns...")
        print_calibration_test()
        print("\n🔍 NEXT STEPS:")
        print("1. Measure the 100x100 grid with a ruler")
        print("2. Calculate stretch_factor = width / height") 
        print("3. Run: python thermal_calibration.py [your_factor]")
        print("4. Example: python thermal_calibration.py 1.75")

if __name__ == "__main__":
    main()