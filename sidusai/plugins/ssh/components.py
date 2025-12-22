"""
SSH Components for SidusAI Framework

This module contains component classes for managing SSH connections and operations.
"""

import paramiko
from typing import Optional, Dict, List, Any
from datetime import datetime


class SSHConnectionConfig:
    """Configuration for SSH connection."""
    
    def __init__(self, host: str, port: int = 22, username: str = None, 
                 password: str = None, key_filename: str = None, 
                 timeout: int = 10, look_for_keys: bool = True):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.key_filename = key_filename
        self.timeout = timeout
        self.look_for_keys = look_for_keys


class SSHOperationResult:
    """Wrapper class for SSH operation results."""
    
    def __init__(self, success: bool, data: Any = None, error: str = None, 
                 exit_code: int = None):
        self.success = success
        self.data = data
        self.error = error
        self.exit_code = exit_code
        self.timestamp = datetime.now()
    
    def __str__(self):
        if self.success:
            return f"Success: {self.data}"
        return f"Error: {self.error}"


class FileInfo:
    """Information about a remote file or directory."""
    
    def __init__(self, name: str, path: str, is_dir: bool, size: int = 0, 
                 mode: int = 0, modified_time: float = 0):
        self.name = name
        self.path = path
        self.is_dir = is_dir
        self.size = size
        self.mode = mode
        self.modified_time = modified_time
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'path': self.path,
            'is_dir': self.is_dir,
            'size': self.size,
            'mode': oct(self.mode),
            'modified_time': self.modified_time
        }


class SystemInfo:
    """System information from remote server."""
    
    def __init__(self, hostname: str = None, os_type: str = None, 
                 kernel: str = None, architecture: str = None, 
                 uptime: str = None, memory: Dict[str, str] = None):
        self.hostname = hostname
        self.os_type = os_type
        self.kernel = kernel
        self.architecture = architecture
        self.uptime = uptime
        self.memory = memory or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'hostname': self.hostname,
            'os_type': self.os_type,
            'kernel': self.kernel,
            'architecture': self.architecture,
            'uptime': self.uptime,
            'memory': self.memory
        }


class SSHConnectionComponent:
    """
    A component class for managing SSH connections using paramiko.
    
    This component handles connection pooling, authentication, and provides
    methods for executing various SSH operations on remote servers.
    """
    
    def __init__(self, config: SSHConnectionConfig):
        self.config = config
        self._client: Optional[paramiko.SSHClient] = None
        self._sftp: Optional[paramiko.SFTPClient] = None
        self._connected = False
    
    def connect(self) -> SSHOperationResult:
        """Establish SSH connection to the remote server."""
        try:
            if self._connected and self._client:
                return SSHOperationResult(success=True, data="Already connected")
            
            self._client = paramiko.SSHClient()
            self._client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            connect_kwargs = {
                'hostname': self.config.host,
                'port': self.config.port,
                'username': self.config.username,
                'timeout': self.config.timeout,
                'look_for_keys': self.config.look_for_keys
            }
            
            if self.config.password:
                connect_kwargs['password'] = self.config.password
            if self.config.key_filename:
                connect_kwargs['key_filename'] = self.config.key_filename
            
            self._client.connect(**connect_kwargs)
            self._connected = True
            
            return SSHOperationResult(
                success=True, 
                data=f"Connected to {self.config.host}:{self.config.port}"
            )
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def disconnect(self) -> None:
        """Close SSH connection and cleanup resources."""
        if self._sftp:
            self._sftp.close()
            self._sftp = None
        if self._client:
            self._client.close()
            self._client = None
        self._connected = False
    
    def _ensure_connection(self) -> SSHOperationResult:
        """Ensure connection is established before operation."""
        if not self._connected or not self._client:
            return self.connect()
        return SSHOperationResult(success=True)
    
    def _ensure_sftp(self) -> SSHOperationResult:
        """Ensure SFTP client is available."""
        conn_result = self._ensure_connection()
        if not conn_result.success:
            return conn_result
        
        if not self._sftp:
            try:
                self._sftp = self._client.open_sftp()
                return SSHOperationResult(success=True)
            except Exception as e:
                return SSHOperationResult(success=False, error=str(e))
        
        return SSHOperationResult(success=True)
    
    def execute_command(self, command: str) -> SSHOperationResult:
        """Execute a command on the remote server."""
        conn_result = self._ensure_connection()
        if not conn_result.success:
            return conn_result
        
        try:
            stdin, stdout, stderr = self._client.exec_command(command)
            exit_code = stdout.channel.recv_exit_status()
            
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')
            
            return SSHOperationResult(
                success=exit_code == 0,
                data=output,
                error=error if error else None,
                exit_code=exit_code
            )
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def check_command_exists(self, command: str) -> SSHOperationResult:
        """Check if a command exists on the remote system."""
        result = self.execute_command(f"which {command}")
        exists = result.success and result.data.strip() != ""
        return SSHOperationResult(
            success=True,
            data={'exists': exists, 'path': result.data.strip() if exists else None}
        )
    
    def check_file_exists(self, path: str) -> SSHOperationResult:
        """Check if a file or directory exists."""
        result = self.execute_command(f"test -e '{path}' && echo 'exists' || echo 'not_exists'")
        if not result.success:
            return result
        
        exists = 'exists' in result.data
        return SSHOperationResult(success=True, data={'exists': exists, 'path': path})
    
    def create_directory(self, path: str, mode: int = 0o755, parents: bool = True) -> SSHOperationResult:
        """Create a directory on the remote server."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            if parents:
                # Use mkdir -p to create parent directories
                result = self.execute_command(f"mkdir -p '{path}'")
                if not result.success:
                    return result
                # Change permissions
                self.execute_command(f"chmod {oct(mode)[2:]} '{path}'")
            else:
                self._sftp.mkdir(path, mode)
            
            return SSHOperationResult(success=True, data=f"Directory created: {path}")
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def delete_file(self, path: str, recursive: bool = False) -> SSHOperationResult:
        """Delete a file or directory."""
        try:
            # Check if path exists and is directory
            check = self.execute_command(f"test -d '{path}' && echo 'dir' || echo 'file'")
            if not check.success:
                return SSHOperationResult(success=False, error=f"Path does not exist: {path}")
            
            is_dir = 'dir' in check.data
            
            if is_dir and recursive:
                result = self.execute_command(f"rm -rf '{path}'")
            elif is_dir:
                sftp_result = self._ensure_sftp()
                if not sftp_result.success:
                    return sftp_result
                self._sftp.rmdir(path)
                result = SSHOperationResult(success=True)
            else:
                sftp_result = self._ensure_sftp()
                if not sftp_result.success:
                    return sftp_result
                self._sftp.remove(path)
                result = SSHOperationResult(success=True)
            
            if result.success or (hasattr(result, 'exit_code') and result.exit_code == 0):
                return SSHOperationResult(success=True, data=f"Deleted: {path}")
            return result
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def list_directory(self, path: str = '.') -> SSHOperationResult:
        """List contents of a directory."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            items = []
            for attr in self._sftp.listdir_attr(path):
                file_info = FileInfo(
                    name=attr.filename,
                    path=f"{path}/{attr.filename}".replace('//', '/'),
                    is_dir=paramiko.sftp_attr.S_ISDIR(attr.st_mode),
                    size=attr.st_size,
                    mode=attr.st_mode,
                    modified_time=attr.st_mtime
                )
                items.append(file_info)
            
            return SSHOperationResult(success=True, data=items)
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def read_file_content(self, path: str, encoding: str = 'utf-8') -> SSHOperationResult:
        """Read content from a remote file."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            with self._sftp.file(path, 'r') as f:
                content = f.read().decode(encoding)
            return SSHOperationResult(success=True, data=content)
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def write_file_content(self, path: str, content: str, encoding: str = 'utf-8', 
                          mode: str = 'w') -> SSHOperationResult:
        """Write content to a remote file."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            sftp_mode = 'w' if mode == 'w' else 'a'
            with self._sftp.file(path, sftp_mode) as f:
                f.write(content.encode(encoding))
            return SSHOperationResult(success=True, data=f"Written to {path}")
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def upload_file(self, local_path: str, remote_path: str) -> SSHOperationResult:
        """Upload a file to the remote server."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            self._sftp.put(local_path, remote_path)
            return SSHOperationResult(
                success=True, 
                data=f"Uploaded {local_path} to {remote_path}"
            )
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def download_file(self, remote_path: str, local_path: str) -> SSHOperationResult:
        """Download a file from the remote server."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            self._sftp.get(remote_path, local_path)
            return SSHOperationResult(
                success=True, 
                data=f"Downloaded {remote_path} to {local_path}"
            )
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def move_rename(self, old_path: str, new_path: str) -> SSHOperationResult:
        """Move or rename a file/directory."""
        sftp_result = self._ensure_sftp()
        if not sftp_result.success:
            return sftp_result
        
        try:
            self._sftp.rename(old_path, new_path)
            return SSHOperationResult(
                success=True, 
                data=f"Moved/renamed {old_path} to {new_path}"
            )
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def get_system_info(self) -> SSHOperationResult:
        """Retrieve system information from the remote server."""
        try:
            # Gather various system information
            info = SystemInfo()
            
            # Hostname
            result = self.execute_command('hostname')
            if result.success:
                info.hostname = result.data.strip()
            
            # OS type
            result = self.execute_command('uname -s')
            if result.success:
                info.os_type = result.data.strip()
            
            # Kernel version
            result = self.execute_command('uname -r')
            if result.success:
                info.kernel = result.data.strip()
            
            # Architecture
            result = self.execute_command('uname -m')
            if result.success:
                info.architecture = result.data.strip()
            
            # Uptime
            result = self.execute_command('uptime -p 2>/dev/null || uptime')
            if result.success:
                info.uptime = result.data.strip()
            
            # Memory info
            result = self.execute_command('free -h 2>/dev/null | grep Mem')
            if result.success:
                parts = result.data.split()
                if len(parts) >= 3:
                    info.memory = {
                        'total': parts[1],
                        'used': parts[2],
                        'free': parts[3] if len(parts) > 3 else 'N/A'
                    }
            
            return SSHOperationResult(success=True, data=info)
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
    
    def execute_script(self, script_content: str, interpreter: str = '/bin/bash') -> SSHOperationResult:
        """Execute a script on the remote server."""
        try:
            # Create a temporary script file
            import uuid
            temp_file = f"/tmp/sidusai_script_{uuid.uuid4().hex}.sh"
            
            # Write script content
            write_result = self.write_file_content(temp_file, script_content)
            if not write_result.success:
                return write_result
            
            # Make executable
            chmod_result = self.execute_command(f"chmod +x '{temp_file}'")
            if not chmod_result.success:
                self.delete_file(temp_file)
                return chmod_result
            
            # Execute script
            exec_result = self.execute_command(f"{interpreter} '{temp_file}'")
            
            # Cleanup
            self.delete_file(temp_file)
            
            return exec_result
        except Exception as e:
            return SSHOperationResult(success=False, error=str(e))
