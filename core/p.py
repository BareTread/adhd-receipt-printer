# -*- coding: ascii -*-
# Simple image / QR printer for 58mm ESC/POS over Serial (works with Jolimark TP510)
import sys, os, argparse, time
from typing import Optional
from PIL import Image
import serial, serial.tools.list_ports

try:
    import qrcode
except ImportError:
    qrcode = None  # only needed for "qr" mode

MAX_WIDTH = 384  # dots for most 58mm heads
BAUD = 9600      # typical for BT SPP; raise if your device supports it

def find_port(preferred: Optional[str] = None) -> Optional[str]:
    if preferred:
        return preferred
    ports = list(serial.tools.list_ports.comports())
    # Prefer COM3/COM4 if present (your logs showed these), else first serial-like
    for p in ports:
        if p.device.upper() in ("COM3", "COM4"):
            return p.device
    return ports[0].device if ports else None

def to_monochrome(img: Image.Image, max_width=MAX_WIDTH) -> Image.Image:
    # Resize to fit width, keep aspect
    if img.width > max_width:
        ratio = max_width / float(img.width)
        h = int(img.height * ratio)
        img = img.resize((max_width, max(1, h)), Image.LANCZOS)
    # Dither to 1-bit for best detail on thermal
    return img.convert("L").convert("1", dither=Image.FLOYDSTEINBERG)

def img_to_raster_bytes(img_1bit: Image.Image) -> bytes:
    # ESC/POS raster format: GS v 0
    w, h = img_1bit.width, img_1bit.height
    width_bytes = (w + 7) // 8
    xL = width_bytes & 0xFF
    xH = (width_bytes >> 8) & 0xFF
    yL = h & 0xFF
    yH = (h >> 8) & 0xFF

    data = bytearray()
    px = img_1bit.load()

    for y in range(h):
        for xb in range(width_bytes):
            b = 0
            for bit in range(8):
                x = xb * 8 + bit
                if x < w:
                    # PIL '1' mode: 0 = black, 255 = white. ESC/POS wants 1=black.
                    is_black = (px[x, y] == 0)
                    if is_black:
                        b |= (1 << (7 - bit))
            data.append(b)

    # GS v 0 m xL xH yL yH data
    header = bytes([0x1D, 0x76, 0x30, 0x00, xL, xH, yL, yH])
    return header + bytes(data)

def print_raster(port_name: str, raster: bytes, top_lines=1, bottom_lines=2, align="center"):
    with serial.Serial(port_name, BAUD, timeout=2) as s:
        # Init
        s.write(b"\x1B\x40")  # ESC @
        # Align
        if align == "center":
            s.write(b"\x1B\x61\x01")  # ESC a 1
        elif align == "right":
            s.write(b"\x1B\x61\x02")
        else:
            s.write(b"\x1B\x61\x00")
        # Minimal top feed
        s.write(b"\n" * max(0, top_lines))
        # Send image
        s.write(raster)
        # Restore left align and default line spacing
        s.write(b"\x1B\x61\x00\x1B\x32")  # ESC a 0 + ESC 2
        # Bottom feed and (optional) cut
        s.write(b"\n" * max(0, bottom_lines))
        s.write(b"\x1D\x56\x42\x00")  # GS V B 0 (cut; ignored if no cutter)

def load_image(path: str) -> Image.Image:
    img = Image.open(path)
    # If transparent PNG, flatten onto white
    if img.mode in ("RGBA", "LA"):
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        img = bg.convert("RGB")
    return img

def print_image(path: str, port: Optional[str]):
    if not os.path.exists(path):
        print("[ERROR] File not found:", path)
        sys.exit(1)
    img = load_image(path)
    img1 = to_monochrome(img)
    raster = img_to_raster_bytes(img1)
    port_name = find_port(port)
    if not port_name:
        print("[ERROR] No serial ports available")
        sys.exit(2)
    print("[INFO] Printing image on", port_name)
    print_raster(port_name, raster, top_lines=1, bottom_lines=2, align="center")
    print("[OK] Printed.")

def render_qr_matrix_professional(text, scale_x=3, scale_y=2, border=4):
    """Professional QR rendering with integer scaling - prevents artifacts"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=1,  # We control scaling
        border=0     # We handle border
    )
    qr.add_data(text)
    qr.make(fit=True)
    mat = qr.get_matrix()
    
    modules = len(mat)
    w = (modules + 2*border) * scale_x
    h = (modules + 2*border) * scale_y
    
    img = Image.new('1', (w, h), 1)  # White
    
    # Draw each module as perfect rectangle
    for r, row in enumerate(mat):
        for c, module_on in enumerate(row):
            if module_on:
                x0 = (c + border) * scale_x
                y0 = (r + border) * scale_y
                for y in range(y0, y0 + scale_y):
                    for x in range(x0, x0 + scale_x):
                        if x < w and y < h:
                            img.putpixel((x, y), 0)
    return img

def print_qr_professional(text: str, port: Optional[str]):
    """Professional QR printing with thermal printer optimizations"""
    if qrcode is None:
        print("[ERROR] qrcode not installed. Run: pip install qrcode[pil]")
        sys.exit(3)
    
    port_name = find_port(port) or "/dev/rfcomm0"
    if not port_name:
        print("[ERROR] No serial ports available")
        sys.exit(2)
    
    print("[INFO] Printing PROFESSIONAL QR on", port_name)
    
    try:
        with serial.Serial(port_name, BAUD, timeout=5) as s:
            # Reset printer
            s.write(b"\x1B\x40")  # ESC @
            time.sleep(0.2)
            
            # Generate QR with integer scaling
            qr_img = render_qr_matrix_professional(text, scale_x=3, scale_y=2, border=4)
            
            # Header
            s.write(b"\n\x1B\x61\x01")  # Center align
            s.write(b"SCANNABLE QR CODE:\n\n")
            
            # Set 8-dot line spacing (critical fix)
            s.write(b"\x1B\x33\x08")  # ESC 3 8
            
            width, height = qr_img.width, qr_img.height
            
            # Print using ESC * with proper spacing
            for y in range(0, height, 8):
                bitmap_data = bytearray()
                for x in range(width):
                    byte_val = 0
                    for bit in range(8):
                        pixel_y = y + bit
                        if pixel_y < height and qr_img.getpixel((x, pixel_y)) == 0:
                            byte_val |= (1 << (7 - bit))
                    bitmap_data.append(byte_val)
                
                # ESC * 0 with width in pixels
                cmd = b"\x1B\x2A\x00" + (width & 0xFF).to_bytes(1,'little') + ((width >> 8) & 0xFF).to_bytes(1,'little') + bitmap_data
                s.write(cmd)
                s.write(b"\n")
                time.sleep(0.015)  # Prevent thermal saturation
            
            # Reset spacing and alignment
            s.write(b"\x1B\x32\x1B\x61\x00")  # ESC 2 + ESC a 0
            s.write(b"\nSCANNABLE QR PRINTED!\n\n")
            s.write(b"\x1D\x56\x42\x00")  # Cut
            
        print("[OK] Professional QR printed - should scan perfectly!")
        
    except Exception as e:
        print(f"[ERROR] QR printing failed: {e}")
        sys.exit(2)

def print_qr(text: str, port: Optional[str], box=6, border=2):
    """QR printing - now uses professional method by default"""
    print_qr_professional(text, port)

def print_text_banner(text: str, port: Optional[str], double=True):
    # Simple large text (double width/height) + frame made from ASCII
    port_name = find_port(port)
    if not port_name:
        print("[ERROR] No serial ports available")
        sys.exit(2)
    with serial.Serial(port_name, BAUD, timeout=2) as s:
        s.write(b"\x1B\x40")           # init
        s.write(b"\x1B\x61\x01")       # center
        s.write(b"\n")
        s.write(b"="*32 + b"\n")
        if double:
            s.write(b"\x1D\x21\x11")   # GS ! 0x11 (double width + height)
        s.write(text[:24].encode("ascii", "ignore") + b"\n")
        if double:
            s.write(b"\x1D\x21\x00")   # reset size
        s.write(b"="*32 + b"\n\n\n")
        s.write(b"\x1D\x56\x42\x00")   # cut
    print("[OK] Printed banner.")

def main():
    ap = argparse.ArgumentParser(description="Print image/QR/text to 58mm ESC/POS over serial")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pimg = sub.add_parser("image", help="Print a PNG/JPG")
    pimg.add_argument("path")
    pimg.add_argument("--port")

    pqr = sub.add_parser("qr", help="Print a QR code with given text/URL")
    pqr.add_argument("text")
    pqr.add_argument("--port")

    ptxt = sub.add_parser("banner", help="Print big text banner")
    ptxt.add_argument("text")
    ptxt.add_argument("--port")
    ptxt.add_argument("--normal", action="store_true", help="normal size instead of double")

    args = ap.parse_args()

    if args.cmd == "image":
        print_image(args.path, args.port)
    elif args.cmd == "qr":
        print_qr(args.text, args.port)
    elif args.cmd == "banner":
        print_text_banner(args.text, args.port, double=(not args.normal))

if __name__ == "__main__":
    main()
