#!/usr/bin/env python3
"""
QUICK TASK PRINTER - ENHANCED VERSION
Multiple optimizations and refinements for better performance and functionality
"""
import subprocess
import os
import sys
import time
import datetime
from pathlib import Path
from typing import Optional, Dict, List

# Add virtual environment - use absolute path
script_dir = Path(__file__).parent
venv_path = script_dir / "printer_env/lib/python3.12/site-packages"
if venv_path.exists():
    sys.path.insert(0, str(venv_path))
else:
    # Fallback: try from home directory
    home_venv = Path.home() / "organizer/printer_env/lib/python3.12/site-packages"
    if home_venv.exists():
        sys.path.insert(0, str(home_venv))

import serial

# Configuration
PRINTER_CONFIG = {
    'mac_address': '20:2C:B7:81:BB:9D',
    'baud_rate': 115200,  # Increased from 9600 for faster printing
    'timeout': 2,         # Reduced timeout for faster response
    'paper_width': 32,    # Characters per line for 58mm paper
    'max_task_lines': 4,  # Increased from 3 for longer tasks
}

# Enhanced ESC/POS commands for better performance
class ESCPOSCommands:
    INIT = b'\x1B\x40'                    # Initialize printer
    BOLD_ON = b'\x1B\x45\x01'             # Bold text on
    BOLD_OFF = b'\x1B\x45\x00'            # Bold text off
    DOUBLE_SIZE = b'\x1D\x21\x11'         # Double height and width
    DOUBLE_HEIGHT = b'\x1D\x21\x01'       # Double height only
    NORMAL_SIZE = b'\x1D\x21\x00'         # Normal size
    CUT_PAPER = b'\x1D\x56\x42\x00'       # Cut paper (full cut)
    PARTIAL_CUT = b'\x1D\x56\x01'         # Partial cut (easier to tear)
    FEED_LINES = b'\x1B\x64'              # Feed n lines command prefix
    ALIGN_CENTER = b'\x1B\x61\x01'        # Center alignment
    ALIGN_LEFT = b'\x1B\x61\x00'          # Left alignment
    DENSITY_HIGH = b'\x1D\x7C\x00'        # High density printing
    PRINT_SPEED_HIGH = b'\x1B\x73'        # High speed printing

def find_printer_optimized() -> Optional[str]:
    """Optimized printer discovery with caching and faster connection"""
    # Cache file to remember last working device
    cache_file = Path.home() / '.qt_printer_cache'
    
    # Try cached device first
    if cache_file.exists():
        try:
            cached_device = cache_file.read_text().strip()
            if os.path.exists(cached_device):
                # Quick test of cached device
                try:
                    test_port = serial.Serial(cached_device, PRINTER_CONFIG['baud_rate'], timeout=1)
                    test_port.close()
                    return cached_device
                except:
                    # Cached device failed, remove cache
                    cache_file.unlink()
        except:
            pass
    
    # Check for existing rfcomm devices
    for device_num in range(0, 4):
        device_path = f'/dev/rfcomm{device_num}'
        if os.path.exists(device_path):
            subprocess.run(['sudo', 'chmod', '666', device_path], capture_output=True)
            try:
                # Test the device
                test_port = serial.Serial(device_path, PRINTER_CONFIG['baud_rate'], timeout=1)
                test_port.close()
                # Cache working device
                cache_file.write_text(device_path)
                return device_path
            except:
                continue
    
    # Try to setup Bluetooth connection
    print("🔗 Setting up Bluetooth connection...")
    
    for device_num in range(0, 4):
        device_path = f'/dev/rfcomm{device_num}'
        result = subprocess.run([
            'sudo', 'rfcomm', 'bind', device_path, PRINTER_CONFIG['mac_address'], '1'
        ], capture_output=True, text=True, timeout=8)  # Reduced timeout
        
        if result.returncode == 0:
            subprocess.run(['sudo', 'chmod', '666', device_path], capture_output=True)
            # Cache the new device
            cache_file.write_text(device_path)
            print(f"✅ Connected to printer at {device_path}")
            return device_path
    
    return None

def get_enhanced_task_style(priority: str) -> Dict[str, str]:
    """Enhanced styling with better visual hierarchy"""
    styles = {
        'now': {
            'icon': '[!!!]',
            'border': '!!!',
            'frame': '#',
            'title': 'URGENT NOW',
            'msg': 'DO IMMEDIATELY!',
            'spacing': 3,
            'density': 'high'
        },
        'today': {
            'icon': '[**]',
            'border': '***',
            'frame': '*',
            'title': 'TODAY',
            'msg': 'Important - Do Today!',
            'spacing': 2,
            'density': 'medium'
        },
        'soon': {
            'icon': '[--]',
            'border': '---',
            'frame': '-',
            'title': 'THIS WEEK',
            'msg': 'Get it done soon!',
            'spacing': 2,
            'density': 'medium'
        },
        'later': {
            'icon': '[..]',
            'border': '...',
            'frame': '.',
            'title': 'LATER',
            'msg': 'When you have time',
            'spacing': 1,
            'density': 'low'
        }
    }
    return styles.get(priority, styles['today'])

def smart_text_wrap(text: str, width: int) -> List[str]:
    """Intelligent text wrapping that preserves word boundaries and handles punctuation"""
    if len(text) <= width:
        return [text]
    
    words = text.split()
    lines = []
    current_line = ""
    
    for word in words:
        # Handle long words by breaking them
        if len(word) > width:
            if current_line:
                lines.append(current_line.strip())
                current_line = ""
            # Break long word into chunks
            for i in range(0, len(word), width - 1):
                chunk = word[i:i + width - 1]
                if i + width - 1 < len(word):
                    chunk += "-"
                lines.append(chunk)
            continue
        
        # Check if adding this word exceeds width
        test_line = current_line + (" " if current_line else "") + word
        if len(test_line) <= width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    
    if current_line:
        lines.append(current_line)
    
    return lines

def generate_task_id() -> str:
    """Generate a more meaningful task ID with date context"""
    now = datetime.datetime.now()
    # Format: DayOfYear + HourMinute + RandomDigits
    day_of_year = now.timetuple().tm_yday
    time_part = now.strftime("%H%M")
    return f"{day_of_year:03d}{time_part}"

def print_enhanced_task(task_text: str, priority: str = 'today', context: str = None) -> bool:
    """Enhanced task printing with optimizations and new features"""
    port = find_printer_optimized()
    if not port:
        print("❌ Printer not found. Check connection and try again.")
        return False

    try:
        style = get_enhanced_task_style(priority)
        
        # Connect with optimized settings
        printer = serial.Serial(
            port, 
            PRINTER_CONFIG['baud_rate'], 
            timeout=PRINTER_CONFIG['timeout']
        )
        
        # Build optimized receipt
        data = ESCPOSCommands.INIT
        
        # Optimize print density and speed based on priority
        if style['density'] == 'high':
            data += ESCPOSCommands.DENSITY_HIGH
        
        # Header section
        data += b"\n"
        data += ESCPOSCommands.ALIGN_CENTER
        
        # Top border - optimized length for 58mm paper
        border = style['frame'] * PRINTER_CONFIG['paper_width']
        data += f"{border}\n".encode('ascii', errors='ignore')
        
        # Priority header with enhanced styling
        data += ESCPOSCommands.BOLD_ON + ESCPOSCommands.DOUBLE_SIZE
        header = f"{style['icon']} {style['title']} {style['icon']}"
        data += f"{header}\n".encode('ascii', errors='ignore')
        data += ESCPOSCommands.NORMAL_SIZE + ESCPOSCommands.BOLD_OFF
        
        # Separator
        separator = style['border'] * PRINTER_CONFIG['paper_width']
        data += f"{separator}\n".encode('ascii', errors='ignore')
        
        # Task content with smart wrapping
        data += ESCPOSCommands.BOLD_ON + ESCPOSCommands.DOUBLE_HEIGHT
        
        # Enhanced text wrapping for larger paper width
        lines = smart_text_wrap(task_text, 16)  # Account for double-width text
        
        for line in lines[:PRINTER_CONFIG['max_task_lines']]:
            # Center the text properly
            padding = (16 - len(line)) // 2
            formatted_line = f"{' ' * padding}{line}{' ' * padding}\n"
            data += formatted_line.encode('ascii', errors='ignore')
        
        data += ESCPOSCommands.NORMAL_SIZE + ESCPOSCommands.BOLD_OFF
        data += ESCPOSCommands.ALIGN_LEFT
        
        # Context section (new feature)
        if context:
            data += f"\nContext: {context}\n".encode('ascii', errors='ignore')
        
        # Spacing based on priority
        data += b"\n" * style['spacing']
        
        # Enhanced metadata section
        data += f"{separator}\n".encode('ascii', errors='ignore')
        
        task_id = generate_task_id()
        now = datetime.datetime.now()
        
        # More detailed metadata
        data += f"ID: {task_id}  Time: {now.strftime('%H:%M')}\n".encode('ascii')
        data += f"Date: {now.strftime('%a %m/%d')}  Pri: {priority.upper()}\n".encode('ascii')
        
        # Day context
        day_context = now.strftime("%A")
        data += f"Day: {day_context}  Week: {now.isocalendar()[1]}\n".encode('ascii')
        
        # Footer
        data += f"{border}\n".encode('ascii', errors='ignore')
        
        # Enhanced motivational messages
        messages = {
            'now': ["CRITICAL - ACT NOW!", "URGENT PRIORITY!", "TIME SENSITIVE!"],
            'today': ["Make it happen today!", "You've got this!", "Important task!"],
            'soon': ["Plan and execute!", "This week's goal!", "Steady progress!"],
            'later': ["Future planning!", "When ready!", "No rush!"]
        }
        
        import random
        msg = random.choice(messages[priority])
        data += ESCPOSCommands.BOLD_ON
        data += f"{msg}\n".encode('ascii', errors='ignore')
        data += ESCPOSCommands.BOLD_OFF
        
        data += f"{border}\n".encode('ascii', errors='ignore')
        
        # Optimized cutting - use partial cut for easier handling
        data += b"\n"
        data += ESCPOSCommands.PARTIAL_CUT
        
        # Send to printer with optimized timing
        printer.write(data)
        printer.flush()
        
        # Reduced wait time for faster operation
        time.sleep(0.5)
        printer.close()
        
        # Enhanced success message
        context_str = f" (Context: {context})" if context else ""
        print(f"🎯 Printed {priority.upper()} task: \"{task_text[:25]}...\"{context_str}")
        return True
        
    except Exception as e:
        print(f"❌ Print failed: {e}")
        print("💡 Try: Check printer power, Bluetooth connection, or paper")
        return False

def batch_print_tasks(tasks: List[Dict[str, str]]) -> int:
    """New feature: Batch print multiple tasks efficiently"""
    if not tasks:
        return 0
    
    print(f"📋 Batch printing {len(tasks)} tasks...")
    
    port = find_printer_optimized()
    if not port:
        print("❌ Printer not found for batch printing")
        return 0
    
    successful = 0
    
    try:
        printer = serial.Serial(port, PRINTER_CONFIG['baud_rate'], timeout=PRINTER_CONFIG['timeout'])
        
        # Build combined data for all tasks
        combined_data = ESCPOSCommands.INIT
        
        for i, task in enumerate(tasks):
            task_text = task.get('text', '')
            priority = task.get('priority', 'today')
            context = task.get('context', None)
            
            if i > 0:
                combined_data += b"\n" + b"=" * 32 + b"\n"  # Task separator
            
            # Build task data (simplified version for batch)
            style = get_enhanced_task_style(priority)
            combined_data += f"\n{style['icon']} {priority.upper()}: {task_text}\n".encode('ascii', errors='ignore')
            if context:
                combined_data += f"Context: {context}\n".encode('ascii', errors='ignore')
            
            successful += 1
        
        combined_data += b"\n\n"
        combined_data += ESCPOSCommands.PARTIAL_CUT
        
        # Send all at once
        printer.write(combined_data)
        printer.flush()
        time.sleep(1)
        printer.close()
        
        print(f"✅ Successfully batch printed {successful} tasks")
        
    except Exception as e:
        print(f"❌ Batch print failed: {e}")
    
    return successful

def quick_note(note_text: str) -> bool:
    """New feature: Quick note printing (minimal formatting for speed)"""
    port = find_printer_optimized()
    if not port:
        return False
    
    try:
        printer = serial.Serial(port, PRINTER_CONFIG['baud_rate'], timeout=1)
        
        data = ESCPOSCommands.INIT
        data += f"\n--- QUICK NOTE ---\n{note_text}\n{datetime.datetime.now().strftime('%H:%M %m/%d')}\n\n".encode('ascii')
        data += ESCPOSCommands.PARTIAL_CUT
        
        printer.write(data)
        printer.flush()
        printer.close()
        
        print(f"📝 Quick note printed: \"{note_text[:30]}...\"")
        return True
        
    except Exception as e:
        print(f"❌ Quick note failed: {e}")
        return False

def show_enhanced_help():
    """Enhanced help with new features"""
    print("""
🖨️  QUICK TASK PRINTER - ENHANCED EDITION
========================================

BASIC USAGE:
  qt "your task here"                    → Print normal priority task
  qt "urgent task" now                   → Print urgent task
  qt "important task" today              → Print today task  
  qt "weekly task" soon                  → Print this-week task
  qt "someday task" later                → Print low-priority task

NEW ENHANCED FEATURES:
  qt "task" priority "context"           → Add context to task
  qt --note "quick reminder"             → Print quick note
  qt --batch file.txt                    → Batch print from file
  qt --status                            → Show printer status

PRIORITY LEVELS:
  now    [!!!] → URGENT NOW     (High density, immediate action)
  today  [**]  → TODAY          (Medium density, important)
  soon   [--]  → THIS WEEK      (Medium density, normal)
  later  [..]  → LATER          (Low density, when you have time)

OPTIMIZATIONS:
  • Faster printing (115200 baud vs 9600)
  • Intelligent text wrapping
  • Partial cuts for easier handling
  • Device caching for faster connection
  • Enhanced metadata with week numbers
  • Better error messages and troubleshooting

EXAMPLES:
  qt "Call dentist" today "health"
  qt "Emergency fix" now "production server"
  qt --note "Remember to buy milk"
  
BATCH FILE FORMAT:
  task_text|priority|context
  Call dentist|today|health
  Fix bug|now|urgent
""")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_enhanced_help()
        sys.exit(1)
    
    # Parse enhanced arguments
    if sys.argv[1] == "--note":
        if len(sys.argv) > 2:
            note_text = " ".join(sys.argv[2:])
            quick_note(note_text)
        else:
            print("❌ Please provide note text")
        sys.exit(0)
    
    if sys.argv[1] == "--batch":
        if len(sys.argv) > 2:
            batch_file = sys.argv[2]
            if os.path.exists(batch_file):
                tasks = []
                with open(batch_file, 'r') as f:
                    for line in f:
                        parts = line.strip().split('|')
                        if len(parts) >= 2:
                            task = {
                                'text': parts[0],
                                'priority': parts[1],
                                'context': parts[2] if len(parts) > 2 else None
                            }
                            tasks.append(task)
                batch_print_tasks(tasks)
            else:
                print(f"❌ Batch file not found: {batch_file}")
        else:
            print("❌ Please provide batch file path")
        sys.exit(0)
    
    if sys.argv[1] == "--status":
        port = find_printer_optimized()
        if port:
            print(f"✅ Printer ready at {port}")
        else:
            print("❌ Printer not connected")
        sys.exit(0)
    
    if sys.argv[1].lower() in ['help', '--help', '-h']:
        show_enhanced_help()
        sys.exit(0)
    
    # Standard task printing with enhancements
    task_text = sys.argv[1]
    priority = 'today'
    context = None
    
    if len(sys.argv) > 2:
        if sys.argv[2] in ['now', 'today', 'soon', 'later']:
            priority = sys.argv[2]
            if len(sys.argv) > 3:
                context = sys.argv[3]
        else:
            # If second arg isn't priority, treat it as context
            context = sys.argv[2]
    
    success = print_enhanced_task(task_text, priority, context)
    
    if not success:
        print("\n🔧 TROUBLESHOOTING:")
        print("  - Ensure printer is ON and paper loaded")
        print("  - Check Bluetooth pairing")
        print("  - Try: sudo rfcomm release /dev/rfcomm*")
        print("  - Run: qt --status")