"""
Mock SSH Server for Testing SidusAI SSH Plugin

This is a simple SSH server implementation using paramiko that runs locally
for testing purposes. It supports basic SSH operations without needing a remote server.

WARNING: This is for TESTING ONLY. Do not use in production!
"""

import os
import socket
import sys
import threading
import paramiko
from paramiko import ServerInterface, SFTPServerInterface, SFTPServer, SFTPAttributes, SFTPHandle, SFTP_OK
from paramiko.common import AUTH_SUCCESSFUL, AUTH_FAILED, OPEN_SUCCEEDED
import stat
import time
from io import BytesIO


# Mock SSH Server Configuration
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 2222
SERVER_USERNAME = 'testuser'
SERVER_PASSWORD = 'testpass'

# Mock file system (in-memory)
mock_filesystem = {
    '/': {'type': 'dir', 'content': {}},
    '/tmp': {'type': 'dir', 'content': {}},
    '/home': {'type': 'dir', 'content': {}},
    '/home/testuser': {'type': 'dir', 'content': {}},
    '/etc': {'type': 'dir', 'content': {}},
    '/etc/hosts': {'type': 'file', 'content': b'127.0.0.1 localhost\n'},
}


class MockSFTPHandle(SFTPHandle):
    """Mock SFTP file handle."""
    
    def __init__(self, flags=0):
        super().__init__(flags)
        self.file_data = BytesIO()
        self.filename = None
        
    def close(self):
        super().close()
        if self.filename and self.file_data:
            # Save data to mock filesystem
            if self.filename in mock_filesystem:
                mock_filesystem[self.filename]['content'] = self.file_data.getvalue()
        self.file_data.close()
    
    def read(self, offset, length):
        self.file_data.seek(offset)
        return self.file_data.read(length)
    
    def write(self, offset, data):
        self.file_data.seek(offset)
        self.file_data.write(data)
        return SFTP_OK


class MockSFTPServer(SFTPServerInterface):
    """Mock SFTP server implementation."""
    
    def __init__(self, server, *args, **kwargs):
        super().__init__(server, *args, **kwargs)
        self.server = server
    
    def list_folder(self, path):
        """List directory contents."""
        path = path.rstrip('/')
        if path == '':
            path = '/'
            
        if path not in mock_filesystem:
            return paramiko.SFTP_NO_SUCH_FILE
        
        if mock_filesystem[path]['type'] != 'dir':
            return paramiko.SFTP_NO_SUCH_FILE
        
        result = []
        
        # Add entries from filesystem
        for key in mock_filesystem:
            if key.startswith(path + '/') and key != path:
                parts = key[len(path)+1:].split('/')
                if len(parts) == 1:  # Direct child
                    attr = SFTPAttributes()
                    attr.filename = parts[0]
                    if mock_filesystem[key]['type'] == 'dir':
                        attr.st_mode = stat.S_IFDIR | 0o755
                        attr.st_size = 4096
                    else:
                        attr.st_mode = stat.S_IFREG | 0o644
                        attr.st_size = len(mock_filesystem[key].get('content', b''))
                    attr.st_mtime = int(time.time())
                    result.append(attr)
        
        return result
    
    def stat(self, path):
        """Get file/directory attributes."""
        if path not in mock_filesystem:
            return paramiko.SFTP_NO_SUCH_FILE
        
        attr = SFTPAttributes()
        item = mock_filesystem[path]
        
        if item['type'] == 'dir':
            attr.st_mode = stat.S_IFDIR | 0o755
            attr.st_size = 4096
        else:
            attr.st_mode = stat.S_IFREG | 0o644
            attr.st_size = len(item.get('content', b''))
        
        attr.st_mtime = int(time.time())
        return attr
    
    def lstat(self, path):
        return self.stat(path)
    
    def open(self, path, flags, attr):
        """Open a file."""
        handle = MockSFTPHandle(flags)
        handle.filename = path
        
        # Load existing content if file exists
        if path in mock_filesystem and mock_filesystem[path]['type'] == 'file':
            handle.file_data = BytesIO(mock_filesystem[path]['content'])
        else:
            # Create new file
            mock_filesystem[path] = {'type': 'file', 'content': b''}
        
        return handle
    
    def remove(self, path):
        """Remove a file."""
        if path in mock_filesystem:
            del mock_filesystem[path]
            return SFTP_OK
        return paramiko.SFTP_NO_SUCH_FILE
    
    def rename(self, oldpath, newpath):
        """Rename a file."""
        if oldpath in mock_filesystem:
            mock_filesystem[newpath] = mock_filesystem[oldpath]
            del mock_filesystem[oldpath]
            return SFTP_OK
        return paramiko.SFTP_NO_SUCH_FILE
    
    def mkdir(self, path, attr):
        """Create a directory."""
        mock_filesystem[path] = {'type': 'dir', 'content': {}}
        return SFTP_OK
    
    def rmdir(self, path):
        """Remove a directory."""
        if path in mock_filesystem:
            del mock_filesystem[path]
            return SFTP_OK
        return paramiko.SFTP_NO_SUCH_FILE


class MockSSHServer(ServerInterface):
    """Mock SSH server interface."""
    
    def __init__(self):
        self.event = threading.Event()
    
    def check_auth_password(self, username, password):
        """Authenticate with password."""
        if username == SERVER_USERNAME and password == SERVER_PASSWORD:
            return AUTH_SUCCESSFUL
        return AUTH_FAILED
    
    def check_auth_publickey(self, username, key):
        """Authenticate with public key (allow any for testing)."""
        if username == SERVER_USERNAME:
            return AUTH_SUCCESSFUL
        return AUTH_FAILED
    
    def check_channel_request(self, kind, chanid):
        """Handle channel requests."""
        if kind == 'session':
            return OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
    
    def check_channel_exec_request(self, channel, command):
        """Handle command execution requests."""
        # Simulate command execution
        command = command.decode('utf-8') if isinstance(command, bytes) else command
        
        output = self._execute_mock_command(command)
        channel.send(output.encode('utf-8'))
        channel.send_exit_status(0)
        
        self.event.set()
        return True
    
    def check_channel_shell_request(self, channel):
        """Handle shell requests."""
        self.event.set()
        return True
    
    def check_channel_pty_request(self, channel, term, width, height, pixelwidth, pixelheight, modes):
        """Handle PTY requests."""
        return True
    
    def _execute_mock_command(self, command):
        """Simulate command execution and return mock output."""
        command = command.strip()
        
        # Mock common commands
        if command == 'whoami':
            return SERVER_USERNAME
        elif command == 'pwd':
            return '/home/testuser'
        elif command.startswith('hostname'):
            return 'mock-ssh-server'
        elif command.startswith('uname -s'):
            return 'Linux'
        elif command.startswith('uname -r'):
            return '5.15.0-mock'
        elif command.startswith('uname -m'):
            return 'x86_64'
        elif 'uptime' in command:
            return 'up 1 day, 2:34'
        elif command.startswith('which '):
            cmd = command.split()[1]
            if cmd in ['python3', 'bash', 'ls', 'cat']:
                return f'/usr/bin/{cmd}'
            return ''
        elif command.startswith('test -e'):
            # Extract path
            if '/etc/hosts' in command:
                return 'exists'
            return 'not_exists'
        elif command.startswith('test -d'):
            return 'dir' if '/tmp' in command else 'file'
        elif 'free -h' in command:
            return 'Mem:            8.0G        2.0G        4.0G'
        elif 'ps aux' in command:
            return 'USER  PID  %CPU %MEM\nroot  1    0.0  0.1\ntestuser  100  0.0  0.2'
        elif command.startswith('mkdir'):
            return ''
        elif command.startswith('chmod'):
            return ''
        elif command.startswith('rm'):
            return ''
        elif command.startswith('ls'):
            return 'file1.txt\nfile2.txt\ndirectory1'
        else:
            return f'Mock output for: {command}'


def handle_client(client_socket, host_key):
    """Handle a client connection."""
    try:
        transport = paramiko.Transport(client_socket)
        transport.add_server_key(host_key)
        
        server = MockSSHServer()
        transport.set_subsystem_handler('sftp', SFTPServer, MockSFTPServer)
        
        transport.start_server(server=server)
        
        # Keep connection alive
        channel = transport.accept(20)
        if channel is None:
            print('No channel opened.')
            return
        
        server.event.wait(60)
        channel.close()
        
    except Exception as e:
        print(f'Error handling client: {e}')
    finally:
        try:
            transport.close()
        except:
            pass


def start_mock_ssh_server():
    """Start the mock SSH server."""
    # Generate host key
    host_key = paramiko.RSAKey.generate(2048)
    
    # Create server socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((SERVER_HOST, SERVER_PORT))
        server_socket.listen(5)
        
        print('=' * 70)
        print('Mock SSH Server Started')
        print('=' * 70)
        print(f'Host: {SERVER_HOST}')
        print(f'Port: {SERVER_PORT}')
        print(f'Username: {SERVER_USERNAME}')
        print(f'Password: {SERVER_PASSWORD}')
        print('=' * 70)
        print('\nServer is ready for connections...')
        print('Press Ctrl+C to stop.\n')
        
        while True:
            client_socket, addr = server_socket.accept()
            print(f'Connection from {addr}')
            
            # Handle client in a new thread
            client_thread = threading.Thread(
                target=handle_client, 
                args=(client_socket, host_key)
            )
            client_thread.daemon = True
            client_thread.start()
            
    except KeyboardInterrupt:
        print('\n\nShutting down server...')
    except Exception as e:
        print(f'Server error: {e}')
    finally:
        server_socket.close()
        print('Server stopped.')


if __name__ == '__main__':
    print('\n')
    print('*' * 70)
    print('  Mock SSH Server for SidusAI SSH Plugin Testing')
    print('  WARNING: This is for TESTING ONLY!')
    print('*' * 70)
    print('\n')
    
    # Check if paramiko is installed
    try:
        import paramiko
    except ImportError:
        print('Error: paramiko is not installed!')
        print('Install it with: pip install paramiko')
        sys.exit(1)
    
    start_mock_ssh_server()
