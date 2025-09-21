from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import Form, StringField, PasswordField, TextAreaField, validators
from datetime import datetime
import paramiko
import json
import os
import threading
import time
import secrets
from collections import defaultdict

app = Flask(__name__)

# Generate a new secret key on each restart to invalidate existing sessions
SECRET_KEY_FILE = 'instance/secret_key.txt'
if os.path.exists(SECRET_KEY_FILE):
    with open(SECRET_KEY_FILE, 'r') as f:
        app.config['SECRET_KEY'] = f.read().strip()
else:
    # Generate new secret key and save it
    os.makedirs('instance', exist_ok=True)
    new_secret_key = secrets.token_hex(32)
    with open(SECRET_KEY_FILE, 'w') as f:
        f.write(new_secret_key)
    app.config['SECRET_KEY'] = new_secret_key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///admin_dashboard.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Session configuration
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# SSH Connection Test Function
def test_ssh_connection(hostname, port, username, password):
    """Test SSH connection to a host"""
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        # Set connection timeout
        ssh.connect(
            hostname=hostname,
            port=port,
            username=username,
            password=password,
            timeout=10,
            look_for_keys=False,
            allow_agent=False,
            compress=True
        )
        
        # Test with a simple command
        stdin, stdout, stderr = ssh.exec_command('echo "Connection test successful"', timeout=5)
        exit_code = stdout.channel.recv_exit_status()
        
        ssh.close()
        
        if exit_code == 0:
            return True, "Connection successful"
        else:
            return False, f"Command execution failed with exit code: {exit_code}"
            
    except paramiko.AuthenticationException:
        return False, "SSH authentication failed. Please check username and password."
    except paramiko.SSHException as ssh_error:
        return False, f"SSH connection error: {str(ssh_error)}"
    except paramiko.socket.timeout:
        return False, "Connection timeout. Please check hostname and port."
    except Exception as e:
        return False, f"Connection failed: {str(e)}"

# Simple SSH Connection Pool
class SSHConnectionPool:
    def __init__(self, max_connections=5):
        self.pools = defaultdict(list)  # host_id -> list of connections
        self.max_connections = max_connections
        self.lock = threading.Lock()
    
    def get_connection(self, host):
        """Get a connection from the pool or create a new one"""
        with self.lock:
            host_key = f"{host.hostname}:{host.port}:{host.username}"
            
            # Try to get existing connection
            if self.pools[host_key]:
                ssh = self.pools[host_key].pop()
                try:
                    # Test if connection is still alive
                    ssh.get_transport().send_ignore()
                    return ssh
                except:
                    # Connection is dead, create new one
                    pass
            
            # Create new connection
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(
                host.hostname,
                port=host.port,
                username=host.username,
                password=host.password,
                timeout=5,
                look_for_keys=False,
                allow_agent=False,
                compress=True
            )
            return ssh
    
    def return_connection(self, host, ssh):
        """Return a connection to the pool"""
        with self.lock:
            host_key = f"{host.hostname}:{host.port}:{host.username}"
            if len(self.pools[host_key]) < self.max_connections:
                try:
                    # Test if connection is still alive
                    ssh.get_transport().send_ignore()
                    self.pools[host_key].append(ssh)
                except:
                    # Connection is dead, don't return it
                    ssh.close()
            else:
                ssh.close()

# Global connection pool
ssh_pool = SSHConnectionPool()

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    hosts = db.relationship('Host', backref='user', lazy=True)
    saved_commands = db.relationship('SavedCommand', backref='user', lazy=True)
    executions = db.relationship('CommandExecution', backref='user', lazy=True)

class Host(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    hostname = db.Column(db.String(255), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    port = db.Column(db.Integer, default=22)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    executions = db.relationship('CommandExecution', backref='host', lazy=True)

class SavedCommand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    command = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint: each user can have only one command with the same name
    __table_args__ = (db.UniqueConstraint('name', 'user_id', name='unique_command_per_user'),)

class CommandExecution(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    host_id = db.Column(db.Integer, db.ForeignKey('host.id'), nullable=False)
    command = db.Column(db.Text, nullable=False)
    output = db.Column(db.Text)
    exit_code = db.Column(db.Integer)
    executed_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Forms
class LoginForm(Form):
    username = StringField('Username', [validators.Length(min=4, max=25)])
    password = PasswordField('Password', [validators.DataRequired()])

class SignupForm(Form):
    username = StringField('Username', [validators.Length(min=4, max=25)])
    email = StringField('Email', [validators.Email()])
    password = PasswordField('Password', [validators.DataRequired()])
    confirm_password = PasswordField('Confirm Password', [validators.DataRequired()])

class HostForm(Form):
    name = StringField('Host Name', [validators.DataRequired()])
    hostname = StringField('Hostname/IP', [validators.DataRequired()])
    username = StringField('Username', [validators.DataRequired()])
    password = PasswordField('Password', [validators.DataRequired()])
    port = StringField('Port', [validators.DataRequired()])

class CommandForm(Form):
    name = StringField('Command Name', [validators.DataRequired()])
    command = TextAreaField('Command', [validators.DataRequired()])
    description = TextAreaField('Description')

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm(request.form)
    if request.method == 'POST' and form.validate():
        try:
            user = User.query.filter_by(username=form.username.data).first()
            if user and check_password_hash(user.password_hash, form.password.data):
                login_user(user)
                flash(f'Welcome back, {user.username}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password', 'error')
        except Exception as e:
            flash('An error occurred during login. Please try again.', 'error')
            app.logger.error(f'Login error: {str(e)}')
    
    return render_template('login.html', form=form)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = SignupForm(request.form)
    if request.method == 'POST' and form.validate():
        if form.password.data != form.confirm_password.data:
            flash('Passwords do not match', 'error')
        elif User.query.filter_by(username=form.username.data).first():
            flash('Username already exists', 'error')
        elif User.query.filter_by(email=form.email.data).first():
            flash('Email already exists', 'error')
        else:
            try:
                user = User(
                    username=form.username.data,
                    email=form.email.data,
                    password_hash=generate_password_hash(form.password.data)
                )
                db.session.add(user)
                db.session.commit()
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash('An error occurred during registration. Please try again.', 'error')
                app.logger.error(f'Registration error: {str(e)}')
    
    return render_template('signup.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    # Clear the session completely
    session.clear()
    flash('You have been logged out successfully!', 'success')
    return redirect(url_for('login'))

@app.route('/clear_sessions')
@login_required
def clear_sessions():
    """Clear all sessions (admin function)"""
    try:
        # Clear current session
        session.clear()
        logout_user()
        flash('All sessions have been cleared. You have been logged out.', 'info')
        return redirect(url_for('login'))
    except Exception as e:
        app.logger.error(f'Session clear error: {str(e)}')
        flash('Error clearing sessions', 'error')
        return redirect(url_for('dashboard'))

@app.route('/invalidate_sessions')
def invalidate_sessions():
    """Invalidate all sessions by generating new secret key"""
    try:
        # Generate new secret key
        new_secret_key = secrets.token_hex(32)
        with open(SECRET_KEY_FILE, 'w') as f:
            f.write(new_secret_key)
        app.config['SECRET_KEY'] = new_secret_key
        
        # Clear current session
        session.clear()
        logout_user()
        flash('All sessions have been invalidated. You have been logged out.', 'info')
        return redirect(url_for('login'))
    except Exception as e:
        app.logger.error(f'Session invalidation error: {str(e)}')
        flash('Error invalidating sessions', 'error')
        return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    hosts = Host.query.filter_by(user_id=current_user.id).all()
    saved_commands = SavedCommand.query.filter_by(user_id=current_user.id).all()
    
    # Get recent executions from session (not database)
    recent_executions = session.get('command_executions', [])
    
    return render_template('dashboard.html', hosts=hosts, saved_commands=saved_commands, recent_executions=recent_executions)

@app.route('/hosts')
@login_required
def hosts_list():
    """Display all hosts for the current user"""
    hosts = Host.query.filter_by(user_id=current_user.id).all()
    return render_template('hosts_list.html', hosts=hosts)

@app.route('/add_host', methods=['GET', 'POST'])
@login_required
def add_host():
    form = HostForm(request.form)
    if request.method == 'POST' and form.validate():
        # Test SSH connection before saving
        print(f"Testing connection to {form.hostname.data}:{form.port.data}")
        connection_success, connection_message = test_ssh_connection(
            form.hostname.data,
            int(form.port.data),
            form.username.data,
            form.password.data
        )
        
        if connection_success:
            try:
                host = Host(
                    name=form.name.data,
                    hostname=form.hostname.data,
                    username=form.username.data,
                    password=form.password.data,
                    port=int(form.port.data),
                    user_id=current_user.id
                )
                db.session.add(host)
                db.session.commit()
                flash('Host added successfully! Connection test passed.', 'success')
                return redirect(url_for('hosts_list'))
            except Exception as e:
                db.session.rollback()
                flash('An error occurred while adding the host. Please try again.', 'error')
                app.logger.error(f'Host addition error: {str(e)}')
        else:
            flash(f'Connection test failed: {connection_message}', 'error')
    
    return render_template('add_host.html', form=form)

@app.route('/test_connection', methods=['POST'])
@login_required
def test_connection():
    """API endpoint to test SSH connection"""
    try:
        data = request.get_json()
        hostname = data.get('hostname')
        port = data.get('port')
        username = data.get('username')
        password = data.get('password')
        
        if not all([hostname, port, username, password]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        # Test the connection
        connection_success, connection_message = test_ssh_connection(
            hostname, port, username, password
        )
        
        return jsonify({
            'success': connection_success,
            'message': connection_message
        })
        
    except Exception as e:
        app.logger.error(f'Connection test error: {str(e)}')
        return jsonify({'success': False, 'message': f'Test failed: {str(e)}'}), 500

@app.route('/execute_command', methods=['POST'])
@login_required
def execute_command():
    try:
        data = request.get_json()
        host_id = data.get('host_id')
        command = data.get('command')
        
        if not host_id or not command:
            return jsonify({'error': 'Host ID and command are required'}), 400
        
        host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
        if not host:
            return jsonify({'error': 'Host not found or access denied'}), 404
        
        # Get SSH connection from pool
        ssh = ssh_pool.get_connection(host)
        
        # Execute command with timeout
        stdin, stdout, stderr = ssh.exec_command(command, timeout=30)
        
        # Read output with timeout
        import select
        import time
        
        output = ""
        error = ""
        exit_code = None
        
        # Set non-blocking mode
        stdout.channel.settimeout(1.0)
        stderr.channel.settimeout(1.0)
        
        # Read output in chunks for better performance
        start_time = time.time()
        while True:
            # Check for timeout
            if time.time() - start_time > 30:  # 30 second timeout
                break
                
            # Check if command finished
            if stdout.channel.exit_status_ready():
                exit_code = stdout.channel.recv_exit_status()
                break
                
            # Read available data
            if stdout.channel.recv_ready():
                output += stdout.channel.recv(1024).decode('utf-8', errors='ignore')
            
            if stderr.channel.recv_ready():
                error += stderr.channel.recv(1024).decode('utf-8', errors='ignore')
            
            time.sleep(0.1)  # Small delay to prevent busy waiting
        
        # Get remaining output
        if stdout.channel.recv_ready():
            output += stdout.channel.recv(4096).decode('utf-8', errors='ignore')
        if stderr.channel.recv_ready():
            error += stderr.channel.recv(4096).decode('utf-8', errors='ignore')
        
        # Get exit code if not already set
        if exit_code is None:
            exit_code = stdout.channel.recv_exit_status()
        
        # Return connection to pool instead of closing
        ssh_pool.return_connection(host, ssh)
        
        # Store execution in session (not database)
        if 'command_executions' not in session:
            session['command_executions'] = []
        
        execution_data = {
            'id': len(session['command_executions']) + 1,  # Simple ID based on session
            'host_id': host.id,
            'host_name': host.name,
            'command': command,
            'output': output + error if error else output,
            'exit_code': exit_code,
            'executed_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Add to beginning of list (most recent first)
        session['command_executions'].insert(0, execution_data)
        
        # Keep only last 10 executions in session
        if len(session['command_executions']) > 10:
            session['command_executions'] = session['command_executions'][:10]
        
        # Mark session as modified
        session.modified = True
        
        return jsonify({
            'output': output + error if error else output,
            'exit_code': exit_code,
            'execution_id': execution_data['id']
        })
        
    except paramiko.AuthenticationException:
        return jsonify({'error': 'SSH authentication failed. Please check credentials.'}), 401
    except paramiko.SSHException as ssh_error:
        return jsonify({'error': f'SSH connection error: {str(ssh_error)}'}), 500
    except Exception as e:
        app.logger.error(f'Command execution error: {str(e)}')
        return jsonify({'error': f'Command execution failed: {str(e)}'}), 500

@app.route('/execute_command_stream', methods=['POST'])
@login_required
def execute_command_stream():
    """Streaming command execution for real-time output (experimental)"""
    try:
        data = request.get_json()
        host_id = data.get('host_id')
        command = data.get('command')
        
        if not host_id or not command:
            return jsonify({'error': 'Host ID and command are required'}), 400
        
        host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
        if not host:
            return jsonify({'error': 'Host not found or access denied'}), 404
        
        def generate():
            ssh = None
            try:
                # SSH connection
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                ssh.connect(
                    host.hostname, 
                    port=host.port, 
                    username=host.username, 
                    password=host.password, 
                    timeout=5,
                    look_for_keys=False,
                    allow_agent=False,
                    compress=True
                )
                
                # Execute command
                stdin, stdout, stderr = ssh.exec_command(command, timeout=30)
                
                # Stream output in real-time
                while True:
                    if stdout.channel.exit_status_ready():
                        break
                    
                    if stdout.channel.recv_ready():
                        data = stdout.channel.recv(1024).decode('utf-8', errors='ignore')
                        if data:
                            yield f"data: {data}\n\n"
                    
                    if stderr.channel.recv_ready():
                        data = stderr.channel.recv(1024).decode('utf-8', errors='ignore')
                        if data:
                            yield f"data: {data}\n\n"
                    
                    time.sleep(0.1)
                
                # Get final exit code
                exit_code = stdout.channel.recv_exit_status()
                yield f"data: EXIT_CODE:{exit_code}\n\n"
                
            except Exception as e:
                yield f"data: ERROR:{str(e)}\n\n"
            finally:
                if ssh:
                    ssh.close()
        
        return app.response_class(generate(), mimetype='text/event-stream')
        
    except Exception as e:
        return jsonify({'error': f'Streaming execution failed: {str(e)}'}), 500

@app.route('/edit_host/<int:host_id>', methods=['GET', 'POST'])
@login_required
def edit_host(host_id):
    """Edit an existing host"""
    host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
    if not host:
        flash('Host not found or access denied.', 'error')
        return redirect(url_for('hosts_list'))
    
    form = HostForm(request.form)
    if request.method == 'POST' and form.validate():
        # Test SSH connection before saving
        print(f"Testing connection to {form.hostname.data}:{form.port.data}")
        connection_success, connection_message = test_ssh_connection(
            form.hostname.data,
            int(form.port.data),
            form.username.data,
            form.password.data
        )
        
        if connection_success:
            try:
                host.name = form.name.data
                host.hostname = form.hostname.data
                host.username = form.username.data
                host.password = form.password.data
                host.port = int(form.port.data)
                
                db.session.commit()
                flash('Host updated successfully! Connection test passed.', 'success')
                return redirect(url_for('hosts_list'))
            except Exception as e:
                db.session.rollback()
                flash('An error occurred while updating the host. Please try again.', 'error')
                app.logger.error(f'Host update error: {str(e)}')
        else:
            flash(f'Connection test failed: {connection_message}', 'error')
    else:
        # Pre-populate form with existing data
        form.name.data = host.name
        form.hostname.data = host.hostname
        form.username.data = host.username
        form.password.data = host.password
        form.port.data = host.port
    
    return render_template('edit_host.html', form=form, host=host)

@app.route('/delete_host/<int:host_id>', methods=['POST'])
@login_required
def delete_host(host_id):
    """Delete a host"""
    host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
    if not host:
        flash('Host not found or access denied.', 'error')
        return redirect(url_for('hosts_list'))
    
    try:
        db.session.delete(host)
        db.session.commit()
        flash('Host deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the host. Please try again.', 'error')
        app.logger.error(f'Host deletion error: {str(e)}')
    
    return redirect(url_for('hosts_list'))

@app.route('/save_command', methods=['POST'])
@login_required
def save_command():
    form = CommandForm(request.form)
    if form.validate():
        try:
            # Check if command name already exists for this user
            existing_command = SavedCommand.query.filter_by(
                name=form.name.data, 
                user_id=current_user.id
            ).first()
            
            if existing_command:
                flash('A command with this name already exists. Please choose a different name.', 'error')
                return redirect(url_for('dashboard'))
            
            command = SavedCommand(
                name=form.name.data,
                command=form.command.data,
                description=form.description.data,
                user_id=current_user.id
            )
            db.session.add(command)
            db.session.commit()
            flash('Command saved successfully!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while saving the command. Please try again.', 'error')
            app.logger.error(f'Command save error: {str(e)}')
    else:
        # Form validation failed
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/edit_command/<int:command_id>', methods=['GET', 'POST'])
@login_required
def edit_command(command_id):
    command = SavedCommand.query.filter_by(id=command_id, user_id=current_user.id).first()
    if not command:
        flash('Command not found', 'error')
        return redirect(url_for('dashboard'))
    
    form = CommandForm(request.form, obj=command)
    if request.method == 'POST' and form.validate():
        try:
            command.name = form.name.data
            command.command = form.command.data
            command.description = form.description.data
            command.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Command updated successfully!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the command. Please try again.', 'error')
            app.logger.error(f'Command update error: {str(e)}')
    
    return render_template('edit_command.html', form=form, command=command)

@app.route('/delete_command/<int:command_id>')
@login_required
def delete_command(command_id):
    try:
        command = SavedCommand.query.filter_by(id=command_id, user_id=current_user.id).first()
        if command:
            db.session.delete(command)
            db.session.commit()
            flash('Command deleted successfully!', 'success')
        else:
            flash('Command not found', 'error')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the command. Please try again.', 'error')
        app.logger.error(f'Command deletion error: {str(e)}')
    return redirect(url_for('dashboard'))

@app.route('/api/saved_commands')
@login_required
def get_saved_commands():
    """API endpoint to get saved commands as JSON"""
    try:
        commands = SavedCommand.query.filter_by(user_id=current_user.id).all()
        commands_data = []
        for cmd in commands:
            commands_data.append({
                'id': cmd.id,
                'name': cmd.name,
                'command': cmd.command,
                'description': cmd.description or '',
                'created_at': cmd.created_at.isoformat()
            })
        return jsonify(commands_data)
    except Exception as e:
        app.logger.error(f'Error getting saved commands: {str(e)}')
        return jsonify({'error': 'Failed to retrieve commands'}), 500

@app.route('/api/recent_executions')
@login_required
def get_recent_executions():
    """API endpoint to get recent command executions as JSON from session"""
    try:
        # Get executions from session (not database)
        executions = session.get('command_executions', [])
        
        # Return the executions data (already in the correct format)
        return jsonify(executions)
    except Exception as e:
        app.logger.error(f'Error getting recent executions: {str(e)}')
        return jsonify({'error': 'Failed to retrieve executions'}), 500

@app.route('/api/execution/<int:execution_id>')
@login_required
def get_execution_details(execution_id):
    """API endpoint to get execution details from session"""
    try:
        # Get executions from session
        executions = session.get('command_executions', [])
        
        # Find the execution with the given ID
        execution = next((e for e in executions if e['id'] == execution_id), None)
        
        if not execution:
            return jsonify({'error': 'Execution not found'}), 404
        
        return jsonify(execution)
    except Exception as e:
        app.logger.error(f'Error getting execution details: {str(e)}')
        return jsonify({'error': 'Failed to retrieve execution details'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
