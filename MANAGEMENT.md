# Linux Admin Dashboard - Management Scripts

This directory contains several management scripts to help you start, stop, and manage the Linux Admin Dashboard application.

## 📋 Available Scripts

### 🚀 **start.sh** - Start the Application
```bash
./start.sh
```
- Starts the Flask application in the background
- Creates PID file for process tracking
- Checks dependencies and installs if missing
- Creates database if it doesn't exist
- Shows startup status and log information

### 🛑 **stop.sh** - Stop the Application
```bash
./stop.sh
```
- Gracefully stops the Flask application
- Removes PID file after successful shutdown
- Cleans up any remaining processes
- Preserves log files

### 🔄 **restart.sh** - Restart the Application
```bash
./restart.sh
```
- Stops the application and starts it again
- Useful for applying configuration changes
- Ensures clean restart

### 📊 **status.sh** - Check Application Status
```bash
./status.sh
```
- Shows detailed application status
- Displays process information
- Checks port availability
- Shows system resources
- Tests application accessibility

### 🎛️ **manage.sh** - Interactive Management Console
```bash
./manage.sh
```
- Menu-driven interface for all operations
- Easy-to-use console for managing the application
- Includes additional features like backup and service management

## 🔧 System Service Management

### Install as System Service
```bash
# Using the management script
./manage.sh
# Then select option 6

# Or manually
sudo cp linux-admin-dashboard.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable linux-admin-dashboard
sudo systemctl start linux-admin-dashboard
```

### System Service Commands
```bash
# Start service
sudo systemctl start linux-admin-dashboard

# Stop service
sudo systemctl stop linux-admin-dashboard

# Restart service
sudo systemctl restart linux-admin-dashboard

# Check status
sudo systemctl status linux-admin-dashboard

# View logs
sudo journalctl -u linux-admin-dashboard -f

# Disable service
sudo systemctl disable linux-admin-dashboard
```

## 📁 File Structure

```
/opt/apps/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── admin_dashboard.db             # SQLite database
├── app.log                        # Application log file
├── app.pid                        # Process ID file (created when running)
├── start.sh                       # Start script
├── stop.sh                        # Stop script
├── restart.sh                     # Restart script
├── status.sh                      # Status check script
├── manage.sh                      # Interactive management console
├── linux-admin-dashboard.service  # Systemd service file
└── MANAGEMENT.md                  # This documentation
```

## 🚀 Quick Start

1. **Start the application:**
   ```bash
   cd /opt/apps
   ./start.sh
   ```

2. **Check status:**
   ```bash
   ./status.sh
   ```

3. **Access the dashboard:**
   Open your browser and go to: `http://localhost:5000`

4. **Stop the application:**
   ```bash
   ./stop.sh
   ```

## 🎯 Management Console

For an interactive experience, use the management console:

```bash
./manage.sh
```

This provides a menu with the following options:
- Start Application
- Stop Application
- Restart Application
- Show Status
- View Logs
- Install as System Service
- Uninstall System Service
- Backup Database
- Update Dependencies
- Exit

## 📝 Log Files

- **Application Log:** `/opt/apps/app.log`
- **System Logs:** `sudo journalctl -u linux-admin-dashboard` (if using systemd)

## 🔍 Troubleshooting

### Application Won't Start
1. Check if port 5000 is already in use:
   ```bash
   netstat -tlnp | grep :5000
   ```

2. Check dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```

3. Check logs:
   ```bash
   tail -f app.log
   ```

### Application Won't Stop
1. Force kill all Flask processes:
   ```bash
   pkill -f "python3.*app.py"
   ```

2. Remove stale PID file:
   ```bash
   rm -f app.pid
   ```

### Permission Issues
Make sure scripts are executable:
```bash
chmod +x *.sh
```

## 🔒 Security Notes

- The application runs on port 5000 by default
- Consider using a reverse proxy (nginx/apache) for production
- Change the secret key in `app.py` for production use
- Use HTTPS in production environments
- Consider running as a non-root user for better security

## 📞 Support

If you encounter any issues:
1. Check the log files
2. Verify all dependencies are installed
3. Ensure proper file permissions
4. Check system resources (memory, disk space)

For additional help, refer to the main README.md file.
