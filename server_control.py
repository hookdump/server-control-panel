#!/usr/bin/env python3
import os
import subprocess
import threading
import time
import json
from flask import Flask, render_template_string, jsonify, request
from pyngrok import ngrok
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Configuration
PORT = 5000
AUTH_TOKEN = os.environ.get('AUTH_TOKEN', 'your-secret-token-here')

# HTML template for the control UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Server Control Panel</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 500px;
            width: 100%;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            text-align: center;
        }
        .status {
            text-align: center;
            margin-bottom: 30px;
            padding: 10px;
            border-radius: 10px;
            background: #f0f0f0;
        }
        .status.online {
            background: #d4edda;
            color: #155724;
        }
        .tunnel-info {
            background: #e8f4f8;
            border-left: 4px solid #007bff;
            padding: 15px;
            margin-bottom: 30px;
            border-radius: 5px;
        }
        .tunnel-info h3 {
            color: #007bff;
            margin-bottom: 10px;
        }
        .tunnel-info p {
            color: #555;
            word-break: break-all;
            margin: 5px 0;
        }
        .tunnel-info .url {
            font-family: monospace;
            background: white;
            padding: 5px 10px;
            border-radius: 3px;
            display: inline-block;
            margin-top: 5px;
        }
        .button-group {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 20px;
        }
        button {
            padding: 15px 30px;
            font-size: 16px;
            font-weight: bold;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }
        button:active {
            transform: translateY(0);
        }
        .shutdown {
            background: linear-gradient(135deg, #f06292 0%, #ec407a 100%);
            color: white;
        }
        .suspend {
            background: linear-gradient(135deg, #42a5f5 0%, #2196f3 100%);
            color: white;
        }
        .reboot {
            background: linear-gradient(135deg, #66bb6a 0%, #4caf50 100%);
            color: white;
        }
        .cancel {
            background: linear-gradient(135deg, #ffa726 0%, #ff9800 100%);
            color: white;
        }
        .auth-section {
            margin-bottom: 20px;
            padding: 15px;
            background: #f9f9f9;
            border-radius: 10px;
        }
        .auth-section input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            margin-top: 10px;
            font-size: 14px;
        }
        .message {
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            text-align: center;
            display: none;
        }
        .message.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .message.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .timer {
            font-size: 24px;
            font-weight: bold;
            color: #ff5722;
            text-align: center;
            margin: 20px 0;
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🖥️ Server Control Panel</h1>
        <div class="status online">Status: Online</div>
        
        <div class="tunnel-info">
            <h3>🌐 Tunnel Information</h3>
            <p>Public URL: <span class="url" id="tunnelUrl">Loading...</span></p>
            <p>Local Port: <span class="url">{{ port }}</span></p>
        </div>
        
        <div class="auth-section">
            <label for="authToken">Authentication Token:</label>
            <input type="password" id="authToken" placeholder="Enter your auth token">
        </div>
        
        <div class="timer" id="timer"></div>
        
        <div class="button-group">
            <button class="shutdown" onclick="performAction('shutdown')">🔴 Shutdown</button>
            <button class="suspend" onclick="performAction('suspend')">💤 Suspend</button>
            <button class="reboot" onclick="performAction('reboot')">🔄 Reboot</button>
            <button class="cancel" onclick="performAction('cancel')">❌ Cancel</button>
        </div>
        
        <div class="message" id="message"></div>
    </div>
    
    <script>
        let countdownInterval;
        
        // Get tunnel URL on page load
        fetch('/tunnel-info')
            .then(response => response.json())
            .then(data => {
                document.getElementById('tunnelUrl').textContent = data.public_url || 'Not available';
            })
            .catch(error => {
                document.getElementById('tunnelUrl').textContent = 'Error loading';
            });
        
        function performAction(action) {
            const authToken = document.getElementById('authToken').value;
            if (!authToken) {
                showMessage('Please enter the authentication token', 'error');
                return;
            }
            
            fetch(`/api/${action}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': authToken
                },
                body: JSON.stringify({})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showMessage(data.message, 'success');
                    if (data.countdown) {
                        startCountdown(data.countdown, action);
                    }
                } else {
                    showMessage(data.message, 'error');
                }
            })
            .catch(error => {
                showMessage('Error: ' + error, 'error');
            });
        }
        
        function startCountdown(seconds, action) {
            clearInterval(countdownInterval);
            const timerDiv = document.getElementById('timer');
            timerDiv.style.display = 'block';
            
            countdownInterval = setInterval(() => {
                if (seconds <= 0) {
                    clearInterval(countdownInterval);
                    timerDiv.style.display = 'none';
                    timerDiv.textContent = '';
                    return;
                }
                timerDiv.textContent = `${action} in ${seconds} seconds...`;
                seconds--;
            }, 1000);
        }
        
        function showMessage(text, type) {
            const messageDiv = document.getElementById('message');
            messageDiv.textContent = text;
            messageDiv.className = 'message ' + type;
            messageDiv.style.display = 'block';
            
            setTimeout(() => {
                messageDiv.style.display = 'none';
            }, 5000);
        }
    </script>
</body>
</html>
"""

# Global variables for managing scheduled actions
scheduled_action = None
action_timer = None
tunnel_url = None

def execute_action(action):
    """Execute the system action"""
    global scheduled_action
    try:
        if action == 'shutdown':
            subprocess.run(['sudo', 'shutdown', '-h', 'now'])
        elif action == 'suspend':
            subprocess.run(['sudo', 'systemctl', 'suspend'])
        elif action == 'reboot':
            subprocess.run(['sudo', 'reboot'])
    except Exception as e:
        logging.error(f"Error executing {action}: {e}")
    finally:
        scheduled_action = None

@app.route('/')
def index():
    """Serve the control panel UI"""
    return render_template_string(HTML_TEMPLATE, port=PORT)

@app.route('/tunnel-info')
def tunnel_info():
    """Return tunnel information"""
    return jsonify({'public_url': tunnel_url})

@app.route('/api/<action>', methods=['POST'])
def api_action(action):
    """Handle API requests for system actions"""
    global scheduled_action, action_timer
    
    # Check authentication
    auth_header = request.headers.get('Authorization')
    if auth_header != AUTH_TOKEN:
        return jsonify({'success': False, 'message': 'Invalid authentication token'}), 401
    
    if action == 'cancel':
        if action_timer:
            action_timer.cancel()
            action_timer = None
            scheduled_action = None
            return jsonify({'success': True, 'message': 'Action cancelled'})
        return jsonify({'success': False, 'message': 'No action to cancel'})
    
    if action in ['shutdown', 'suspend', 'reboot']:
        # Cancel any existing timer
        if action_timer:
            action_timer.cancel()
        
        # Schedule the action for 10 seconds from now
        countdown = 10
        scheduled_action = action
        action_timer = threading.Timer(countdown, execute_action, args=[action])
        action_timer.start()
        
        return jsonify({
            'success': True, 
            'message': f'{action.capitalize()} scheduled in {countdown} seconds',
            'countdown': countdown
        })
    
    return jsonify({'success': False, 'message': 'Invalid action'}), 400

def setup_ngrok():
    """Setup ngrok tunnel"""
    global tunnel_url
    try:
        # Set ngrok auth token if provided
        ngrok_token = os.environ.get('NGROK_AUTH_TOKEN')
        if ngrok_token:
            ngrok.set_auth_token(ngrok_token)
        
        # Create tunnel
        tunnel = ngrok.connect(PORT, "http")
        tunnel_url = tunnel.public_url
        logging.info(f"Ngrok tunnel established: {tunnel_url}")
        print(f"\n{'='*50}")
        print(f"🌐 PUBLIC ACCESS URL: {tunnel_url}")
        print(f"🔑 AUTH TOKEN: {AUTH_TOKEN}")
        print(f"{'='*50}\n")
        return tunnel_url
    except Exception as e:
        logging.error(f"Failed to setup ngrok: {e}")
        logging.info("Server will be accessible locally only")
        return None

if __name__ == '__main__':
    print("Starting Server Control Panel...")
    
    # Setup ngrok tunnel
    setup_ngrok()
    
    # Start Flask server
    app.run(host='0.0.0.0', port=PORT, debug=False)