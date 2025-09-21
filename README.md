# Linux Admin Dashboard

A comprehensive web-based dashboard for Linux system administration with SSH command execution capabilities.

## Features

- **User Authentication**: Secure signup and signin system
- **Host Management**: Add and manage multiple Linux servers
- **Command Execution**: Execute commands directly on remote hosts via SSH
- **Command Storage**: Save frequently used commands with edit/run capabilities
- **Output Management**: View command outputs with expand/collapse functionality
- **Rich UI**: Modern, responsive interface built with Bootstrap 5.3
- **SQLite Database**: Lightweight database for data persistence

## Technology Stack

- **Backend**: Python 3.x, Flask 2.3.3
- **Frontend**: Bootstrap 5.3, jQuery 3.7.0
- **Database**: SQLite with SQLAlchemy ORM
- **SSH**: Paramiko for secure shell connections
- **Authentication**: Flask-Login for session management

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the project files to your desired directory**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the dashboard**:
   Open your web browser and navigate to `http://localhost:5000`

## Usage

### Initial Setup

1. **Create an account**: Click "Sign up" on the login page
2. **Login**: Use your credentials to access the dashboard

### Adding Hosts

1. Click "Add Host" in the sidebar
2. Fill in the host details:
   - **Host Name**: A friendly name (e.g., "Web Server 1")
   - **Hostname/IP**: The server's IP address or hostname
   - **Username**: SSH username
   - **Password**: SSH password
   - **Port**: SSH port (default: 22)

### Executing Commands

#### Quick Command Execution
1. Select a host from the dropdown
2. Enter your command in the text field
3. Click "Execute" to run the command
4. View the output in the expandable output area

#### Using Saved Commands
1. **Save a command**:
   - Click "Save Command" in the sidebar
   - Enter a name, command, and optional description
   - Click "Save Command"

2. **Use saved commands**:
   - Click "Load" to populate the command field
   - Click "Run" to execute directly
   - Use "Edit" to modify saved commands
   - Use "Delete" to remove commands

### Dashboard Features

- **Quick Stats**: View counts of hosts, commands, and recent executions
- **Recent Executions**: See the history of executed commands
- **Command Output**: View detailed output with expand/collapse functionality

## Security Considerations

⚠️ **Important Security Notes**:

- This dashboard stores SSH credentials in the database
- For production use, consider implementing:
  - SSH key-based authentication
  - Encrypted credential storage
  - Role-based access control
  - Audit logging
  - HTTPS/SSL encryption
  - Strong password policies

## File Structure

```
/opt/apps/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── login.html        # Login page
│   ├── signup.html       # Registration page
│   ├── dashboard.html    # Main dashboard
│   ├── add_host.html     # Add host form
│   └── edit_command.html # Edit command form
└── admin_dashboard.db    # SQLite database (created automatically)
```

## API Endpoints

- `GET /` - Redirects to login or dashboard
- `GET/POST /login` - User login
- `GET/POST /signup` - User registration
- `GET /logout` - User logout
- `GET /dashboard` - Main dashboard
- `GET/POST /add_host` - Add new host
- `POST /execute_command` - Execute command on host
- `POST /save_command` - Save command for later use
- `GET/POST /edit_command/<id>` - Edit saved command
- `GET /delete_command/<id>` - Delete saved command

## Troubleshooting

### Common Issues

1. **SSH Connection Failed**:
   - Verify host credentials
   - Check if SSH service is running on the target host
   - Ensure firewall allows SSH connections

2. **Database Errors**:
   - Delete `admin_dashboard.db` and restart the application
   - Check file permissions in the application directory

3. **Port Already in Use**:
   - Change the port in `app.py` (line with `app.run()`)
   - Or kill the process using port 5000

### Logs

The application runs in debug mode by default. Check the console output for detailed error messages.

## Development

### Adding New Features

1. **Database Models**: Add new models in `app.py`
2. **Routes**: Add new routes following Flask conventions
3. **Templates**: Create new HTML templates in the `templates/` directory
4. **Static Files**: Add CSS/JS files in a `static/` directory if needed

### Database Migrations

The application automatically creates the database schema on first run. For production, consider using Flask-Migrate for proper database versioning.

## License

This project is provided as-is for educational and administrative purposes. Please ensure compliance with your organization's security policies before deploying in production environments.
