# Troubleshooting Guide

## Common Issues and Solutions

### 1. IntegrityError: column email is not unique

**Problem**: You're trying to sign up with an email address that's already registered.

**Solution**: 
- Use a different email address, or
- If you already have an account, go to the login page instead

**What happened**: The application correctly prevented duplicate email addresses to maintain data integrity.

### 2. SSH Connection Failed

**Problem**: Cannot connect to a host when executing commands.

**Possible Causes**:
- Incorrect hostname/IP address
- Wrong SSH credentials (username/password)
- SSH service not running on target host
- Firewall blocking SSH connections
- Wrong SSH port

**Solutions**:
- Verify host credentials in the "Add Host" section
- Test SSH connection manually: `ssh username@hostname`
- Check if SSH service is running: `systemctl status ssh`
- Ensure firewall allows SSH (port 22 by default)

### 3. Command Execution Timeout

**Problem**: Commands take too long to execute and timeout.

**Solutions**:
- Break down complex commands into smaller parts
- Use background execution for long-running processes
- Check system resources on the target host

### 4. Database Errors

**Problem**: Application shows database-related errors.

**Solutions**:
- Restart the application
- Check file permissions in the application directory
- If persistent, delete `instance/admin_dashboard.db` and restart (this will reset all data)

### 5. Port Already in Use

**Problem**: Application fails to start because port 5000 is already in use.

**Solutions**:
- Kill the process using port 5000: `sudo lsof -ti:5000 | xargs kill -9`
- Or change the port in `app.py` (line with `app.run()`)

## Getting Help

If you encounter issues not covered here:

1. Check the application logs in the terminal where you started the app
2. Verify all dependencies are installed: `pip install -r requirements.txt`
3. Ensure Python 3.7+ is being used
4. Check file permissions in the application directory

## Security Notes

- Never share your login credentials
- Use strong passwords
- Consider using SSH keys instead of passwords for production
- Regularly update the application and dependencies
- Use HTTPS in production environments
