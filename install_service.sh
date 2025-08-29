#!/bin/bash

echo "Installing Server Control Panel as systemd service..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
   echo "This script must be run with sudo"
   echo "Usage: sudo ./install_service.sh"
   exit 1
fi

# Get the actual user (not root)
ACTUAL_USER=${SUDO_USER:-$USER}

# Copy and configure the service file
sed "s/%USER%/$ACTUAL_USER/g" server-control.service > /tmp/server-control.service
sudo mv /tmp/server-control.service /etc/systemd/system/

# Reload systemd and enable the service
systemctl daemon-reload
systemctl enable server-control.service

echo "Service installed successfully!"
echo ""
echo "Commands:"
echo "  Start service:   sudo systemctl start server-control"
echo "  Stop service:    sudo systemctl stop server-control"
echo "  Check status:    sudo systemctl status server-control"
echo "  View logs:       sudo journalctl -u server-control -f"
echo "  Disable service: sudo systemctl disable server-control"
echo ""
echo "The service will start automatically on boot."