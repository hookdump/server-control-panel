# Server Control Panel

A web-based server control panel that allows remote shutdown, suspend, and reboot operations through a secure web interface, accessible even behind NAT using ngrok tunneling.

## Features

- 🌐 **Web UI** for server control (shutdown, suspend, reboot)
- 🔒 **Token-based authentication** for security
- 🚇 **Automatic NAT traversal** using ngrok
- ⏱️ **10-second countdown** with cancel option for safety
- 🎨 **Modern, responsive UI** that works on mobile and desktop
- 🔄 **Optional systemd service** for auto-start on boot

## Quick Start

### 1. Initial Setup

```bash
# Run the setup script
./setup_server.sh

# Install Python dependencies manually if needed
pip3 install -r requirements.txt
```

### 2. Configuration

Edit the `.env` file created by setup:

```bash
# REQUIRED: Change this to a secure token
AUTH_TOKEN=your-very-secure-token-here

# OPTIONAL: Add ngrok auth token for persistent URLs
# Get one free at https://ngrok.com
NGROK_AUTH_TOKEN=your-ngrok-token

# Server port (default: 5000)
PORT=5000
```

### 3. Enable Passwordless Shutdown (Optional but Recommended)

Add sudoers rule to allow the server to execute system commands without password:

```bash
sudo visudo
```

Add this line (replace `username` with your actual username):
```
username ALL=(ALL) NOPASSWD: /sbin/shutdown, /sbin/reboot, /usr/bin/systemctl suspend
```

### 4. Start the Server

```bash
# Using the start script (loads .env automatically)
./start_server.sh

# Or manually with environment variables
export AUTH_TOKEN=your-token
export NGROK_AUTH_TOKEN=your-ngrok-token  # optional
python3 server_control.py
```

The server will display:
- Public ngrok URL for remote access
- Authentication token
- Local access at http://localhost:5000

## Usage

1. Open the public URL in your browser
2. Enter your authentication token
3. Click the desired action (shutdown/suspend/reboot)
4. You have 10 seconds to cancel if needed

## Install as System Service (Optional)

To run the server automatically on boot:

```bash
# Install the service
sudo ./install_service.sh

# Start the service
sudo systemctl start server-control

# Check status
sudo systemctl status server-control

# View logs
sudo journalctl -u server-control -f
```

## Security Notes

1. **Change the default AUTH_TOKEN** in `.env` before deploying
2. Use HTTPS (ngrok provides this automatically)
3. Keep your ngrok auth token secret
4. Consider IP whitelisting if using ngrok paid features
5. The authentication token is sent in headers, not URL parameters

## Ngrok Alternatives

If you prefer not to use ngrok, you can use these alternatives:

1. **Cloudflare Tunnel** (cloudflared)
2. **Tailscale** (private network)
3. **WireGuard** VPN
4. **localtunnel** (npm install -g localtunnel)
5. **serveo.net** (SSH-based tunneling)

To use an alternative, modify the `setup_ngrok()` function in `server_control.py`.

## Troubleshooting

### Server won't start
- Check if port 5000 is already in use
- Verify Python 3 and pip are installed
- Check `.env` file exists and is readable

### Shutdown/suspend not working
- Verify sudoers configuration
- Check system logs: `journalctl -xe`
- Test commands manually: `sudo shutdown -h now`

### Ngrok tunnel not working
- Verify NGROK_AUTH_TOKEN is set correctly
- Check ngrok status at https://dashboard.ngrok.com
- Try without auth token (limited to 2-hour sessions)

### Can't access the web UI
- Check firewall settings
- Verify the server is running: `ps aux | grep server_control`
- Test local access first: http://localhost:5000

## Files

- `server_control.py` - Main server application
- `requirements.txt` - Python dependencies
- `.env` - Environment configuration (created by setup)
- `setup_server.sh` - Initial setup script
- `start_server.sh` - Start script with environment loading
- `server-control.service` - Systemd service file
- `install_service.sh` - Service installation script

## License

MIT