#!/usr/bin/env python3
"""
MOBILE WEB INTERFACE FOR TASK PRINTING
Simple web server that allows smartphones to print tasks via browser
"""
import subprocess
import sys
from pathlib import Path
from flask import Flask, render_template_string, request, jsonify
import threading
import time

# Add virtual environment path
script_dir = Path(__file__).parent
venv_path = script_dir / "printer_env/lib/python3.12/site-packages"
if venv_path.exists():
    sys.path.insert(0, str(venv_path))
else:
    home_venv = Path.home() / "organizer/printer_env/lib/python3.12/site-packages"
    if home_venv.exists():
        sys.path.insert(0, str(home_venv))

# Import our existing printer functionality
try:
    from qt_enhanced import print_enhanced_task, quick_note, find_printer_optimized
except ImportError:
    from quick_task import print_task as print_enhanced_task, find_printer
    quick_note = lambda x: print(f"Quick note: {x}")
    find_printer_optimized = find_printer

app = Flask(__name__)

# Mobile-optimized HTML template
MOBILE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>📱 Quick Task Printer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(45deg, #ff6b6b, #ee5a24);
            color: white;
            padding: 30px 20px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 24px;
            margin-bottom: 10px;
        }
        
        .form-section {
            padding: 30px 20px;
        }
        
        .input-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            font-weight: 600;
            margin-bottom: 8px;
            color: #333;
        }
        
        input[type="text"], textarea, select {
            width: 100%;
            padding: 15px;
            border: 2px solid #e1e8ed;
            border-radius: 12px;
            font-size: 16px;
            transition: border-color 0.3s ease;
            -webkit-appearance: none;
        }
        
        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        textarea {
            resize: none;
            min-height: 100px;
        }
        
        .priority-buttons {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        .priority-btn {
            padding: 15px;
            border: 2px solid #e1e8ed;
            background: white;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
        }
        
        .priority-btn.active {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
        
        .priority-btn.now { border-color: #ff3838; }
        .priority-btn.now.active { background: #ff3838; }
        
        .priority-btn.today { border-color: #ff9500; }
        .priority-btn.today.active { background: #ff9500; }
        
        .priority-btn.soon { border-color: #3742fa; }
        .priority-btn.soon.active { background: #3742fa; }
        
        .priority-btn.later { border-color: #747d8c; }
        .priority-btn.later.active { background: #747d8c; }
        
        .action-buttons {
            display: flex;
            gap: 10px;
            margin-top: 25px;
        }
        
        .btn {
            flex: 1;
            padding: 18px;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .btn-primary {
            background: #667eea;
            color: white;
        }
        
        .btn-secondary {
            background: #95a5a6;
            color: white;
        }
        
        .btn:active {
            transform: scale(0.98);
        }
        
        .status {
            padding: 15px;
            margin: 20px 0;
            border-radius: 12px;
            text-align: center;
            font-weight: 600;
            display: none;
        }
        
        .status.success {
            background: #d4edda;
            color: #155724;
            display: block;
        }
        
        .status.error {
            background: #f8d7da;
            color: #721c24;
            display: block;
        }
        
        .quick-actions {
            background: #f8f9fa;
            padding: 20px;
            display: none;
        }
        
        .quick-actions.show {
            display: block;
        }
        
        .quick-btn {
            width: 100%;
            padding: 12px;
            margin-bottom: 10px;
            border: 1px solid #dee2e6;
            background: white;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🖨️ Quick Task Printer</h1>
            <p>Print tasks instantly from your phone</p>
        </div>
        
        <div class="form-section">
            <div class="status" id="status"></div>
            
            <form id="taskForm">
                <div class="input-group">
                    <label for="task">Task Description</label>
                    <textarea id="task" name="task" placeholder="What do you need to do?" required></textarea>
                </div>
                
                <div class="input-group">
                    <label>Priority Level</label>
                    <div class="priority-buttons">
                        <button type="button" class="priority-btn now" data-priority="now">
                            🔥 NOW<br><small>Urgent!</small>
                        </button>
                        <button type="button" class="priority-btn today active" data-priority="today">
                            ⭐ TODAY<br><small>Important</small>
                        </button>
                        <button type="button" class="priority-btn soon" data-priority="soon">
                            📅 SOON<br><small>This week</small>
                        </button>
                        <button type="button" class="priority-btn later" data-priority="later">
                            💭 LATER<br><small>Someday</small>
                        </button>
                    </div>
                    <input type="hidden" id="priority" name="priority" value="today">
                </div>
                
                <div class="input-group">
                    <label for="context">Context (Optional)</label>
                    <input type="text" id="context" name="context" placeholder="e.g., work, personal, health">
                </div>
                
                <div class="action-buttons">
                    <button type="submit" class="btn btn-primary">🖨️ Print Task</button>
                    <button type="button" class="btn btn-secondary" onclick="toggleQuickActions()">⚡ Quick</button>
                </div>
            </form>
            
            <div class="quick-actions" id="quickActions">
                <h3 style="margin-bottom: 15px;">Quick Actions</h3>
                <button class="quick-btn" onclick="quickNote()">📝 Print Quick Note</button>
                <button class="quick-btn" onclick="checkStatus()">🔍 Check Printer Status</button>
                <button class="quick-btn" onclick="addCommonTask('Buy groceries', 'soon')">🛒 Buy Groceries</button>
                <button class="quick-btn" onclick="addCommonTask('Call mom', 'today')">📞 Call Someone</button>
            </div>
        </div>
    </div>
    
    <script>
        let selectedPriority = 'today';
        
        // Priority button handling
        document.querySelectorAll('.priority-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                document.querySelectorAll('.priority-btn').forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                selectedPriority = this.dataset.priority;
                document.getElementById('priority').value = selectedPriority;
            });
        });
        
        // Form submission
        document.getElementById('taskForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const data = {
                task: formData.get('task'),
                priority: selectedPriority,
                context: formData.get('context')
            };
            
            showStatus('Printing...', 'info');
            
            try {
                const response = await fetch('/print', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    showStatus('✅ Task printed successfully!', 'success');
                    document.getElementById('task').value = '';
                    document.getElementById('context').value = '';
                } else {
                    showStatus('❌ ' + result.error, 'error');
                }
            } catch (error) {
                showStatus('❌ Connection error', 'error');
            }
        });
        
        function showStatus(message, type) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = 'status ' + type;
            if (type === 'success') {
                setTimeout(() => status.style.display = 'none', 3000);
            }
        }
        
        function toggleQuickActions() {
            const quickActions = document.getElementById('quickActions');
            quickActions.classList.toggle('show');
        }
        
        async function quickNote() {
            const note = prompt('Quick note:');
            if (note) {
                try {
                    const response = await fetch('/note', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ note: note })
                    });
                    const result = await response.json();
                    showStatus(result.success ? '✅ Note printed!' : '❌ Failed', 
                              result.success ? 'success' : 'error');
                } catch (error) {
                    showStatus('❌ Connection error', 'error');
                }
            }
        }
        
        async function checkStatus() {
            try {
                const response = await fetch('/status');
                const result = await response.json();
                showStatus(result.message, result.success ? 'success' : 'error');
            } catch (error) {
                showStatus('❌ Connection error', 'error');
            }
        }
        
        function addCommonTask(task, priority) {
            document.getElementById('task').value = task;
            document.querySelectorAll('.priority-btn').forEach(b => b.classList.remove('active'));
            document.querySelector(`[data-priority="${priority}"]`).classList.add('active');
            selectedPriority = priority;
            document.getElementById('priority').value = priority;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the mobile interface"""
    return render_template_string(MOBILE_HTML)

@app.route('/print', methods=['POST'])
def print_task_api():
    """API endpoint to print tasks"""
    try:
        data = request.get_json()
        task = data.get('task', '')
        priority = data.get('priority', 'today')
        context = data.get('context')
        
        if not task:
            return jsonify({'success': False, 'error': 'Task text required'})
        
        # Use enhanced printer if available, fallback to basic
        success = False
        try:
            success = print_enhanced_task(task, priority, context)
        except:
            # Fallback for basic version
            success = print_task(task, priority) if 'print_task' in globals() else False
        
        return jsonify({
            'success': success,
            'message': 'Task printed successfully!' if success else 'Print failed'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/note', methods=['POST'])
def print_note_api():
    """API endpoint for quick notes"""
    try:
        data = request.get_json()
        note = data.get('note', '')
        
        if not note:
            return jsonify({'success': False, 'error': 'Note text required'})
        
        success = quick_note(note)
        return jsonify({
            'success': success,
            'message': 'Note printed!' if success else 'Print failed'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/status')
def printer_status():
    """Check printer connectivity"""
    try:
        port = find_printer_optimized()
        if port:
            return jsonify({
                'success': True,
                'message': f'✅ Printer ready at {port}'
            })
        else:
            return jsonify({
                'success': False,
                'message': '❌ Printer not connected'
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'❌ Status check failed: {e}'
        })

def get_local_ip():
    """Get local IP address for mobile access"""
    import socket
    try:
        # Connect to Google DNS to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"

if __name__ == '__main__':
    print("🚀 Starting Mobile Task Printer Server...")
    
    # Install Flask if not available
    try:
        import flask
    except ImportError:
        print("📦 Installing Flask...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'flask'], 
                      capture_output=True, check=True)
        import flask
    
    local_ip = get_local_ip()
    port = 5000
    
    print(f"""
🌐 Mobile Web Interface Ready!

📱 SMARTPHONE ACCESS:
   Open your phone's browser and go to:
   http://{local_ip}:{port}

💻 LOCAL ACCESS:
   http://localhost:{port}

🔧 To stop: Press Ctrl+C
📝 Works with any smartphone browser (iOS/Android)
    """)
    
    # Start the server
    app.run(host='0.0.0.0', port=port, debug=False)