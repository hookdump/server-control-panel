#!/bin/bash

echo "Server Control Panel Setup Script"
echo "================================="

# Check if running as root for sudo permissions setup
if [ "$EUID" -eq 0 ]; then 
   echo "Please don't run this script as root. Run as your regular user."
   exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Create environment file
echo "Creating environment configuration..."
cat > .env << EOF
# Server Control Panel Configuration

# Authentication token for API access (change this!)
AUTH_TOKEN=change-this-secret-token-$(openssl rand -hex 16)

# Ngrok authentication token (optional - get from https://ngrok.com)
# NGROK_AUTH_TOKEN=your-ngrok-auth-token

# Server port
PORT=5000
EOF

echo "Environment file created: .env"

# Setup sudoers for passwordless shutdown/suspend (optional)
echo ""
echo "To allow passwordless shutdown/suspend, add this to sudoers:"
echo "(Run: sudo visudo)"
echo ""
echo "$USER ALL=(ALL) NOPASSWD: /sbin/shutdown, /sbin/reboot, /usr/bin/systemctl suspend"
echo ""

# Create start script
cat > start_server.sh << 'EOF'
#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Start the server
echo "Starting Server Control Panel..."
echo "Auth Token: $AUTH_TOKEN"
python3 server_control.py
EOF

chmod +x start_server.sh

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file to set your AUTH_TOKEN and optionally NGROK_AUTH_TOKEN"
echo "2. (Optional) Configure sudoers for passwordless shutdown/suspend"
echo "3. Run ./start_server.sh to start the server"
echo ""
echo "The server will display the public URL when started."