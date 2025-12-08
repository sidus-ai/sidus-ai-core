import ftplib
from ftplib import FTP, FTP_TLS
from typing import Optional, List, Dict, Any
import os
from pathlib import Path
import logging

# Get logger for FTP operations
logger = logging.getLogger(__name__)


class FtpException(Exception):
    """Custom exception for FTP operations"""
    pass


class FtpResponse:
    """
    Wrapper for FTP operation results.
    Provides consistent response structure across all FTP operations.
    """

    def __init__(self, success: bool = True, message: str = '', data: Any = None,
                 status_code: Optional[str] = None):
        self.success = success
        self.message = message
        self.data = data
        self.status_code = status_code
        self.error: Optional[Exception] = None

    def set_error(self, error: Exception):
        """Set error information"""
        self.success = False
        self.error = error
        self.message = str(error)
        return self

    def set_data(self, data: Any):
        """Set response data"""
        self.data = data
        return self

    def __str__(self):
        status = "SUCCESS" if self.success else "FAILED"
        return f"FtpResponse[{status}]: {self.message}"


class FtpClientComponent:
    """
    A component class that manages FTP connections and operations.
    Used for formation and subsequent use in the context of the application core.
    
    Supports both standard FTP and FTPS (FTP over TLS).
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True):
        """
        Initialize FTP client component.
        
        :param host: FTP server hostname or IP
        :param port: FTP server port (default: 21)
        :param username: FTP username (default: anonymous)
        :param password: FTP password
        :param use_tls: Use FTPS (FTP over TLS) if True
        :param timeout: Connection timeout in seconds
        :param passive: Use passive mode if True
        """
        self.host = host
        self.port = port
        self.username = username if username else 'anonymous'
        self.password = password if password else ''
        self.use_tls = use_tls
        self.timeout = timeout
        self.passive = passive
        
        self._connection: Optional[FTP] = None
        self._connected = False

    def connect(self) -> FtpResponse:
        """
        Establish connection to FTP server.
        
        :return: FtpResponse with connection status
        """
        try:
            if self._connected and self._connection:
                # Already connected
                return FtpResponse(True, "Already connected", self._connection)

            # Create FTP or FTP_TLS instance
            if self.use_tls:
                self._connection = FTP_TLS(timeout=self.timeout)
                logger.info(f"Connecting to FTPS server {self.host}:{self.port}")
            else:
                self._connection = FTP(timeout=self.timeout)
                logger.info(f"Connecting to FTP server {self.host}:{self.port}")

            # Connect to server
            welcome_msg = self._connection.connect(self.host, self.port)
            
            # Login
            login_msg = self._connection.login(self.username, self.password)
            
            # Set passive mode
            self._connection.set_pasv(self.passive)
            
            # For FTPS, set up secure data connection
            if self.use_tls:
                self._connection.prot_p()
            
            self._connected = True
            logger.info(f"Successfully connected to {self.host}")
            
            return FtpResponse(
                True,
                f"Connected: {welcome_msg} | {login_msg}",
                {'welcome': welcome_msg, 'login': login_msg}
            )

        except ftplib.error_perm as e:
            logger.error(f"FTP permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except ftplib.error_temp as e:
            logger.error(f"FTP temporary error: {e}")
            return FtpResponse(False, f"Temporary error: {e}").set_error(e)
        except Exception as e:
            logger.error(f"FTP connection error: {e}")
            return FtpResponse(False, f"Connection failed: {e}").set_error(e)

    def disconnect(self) -> FtpResponse:
        """
        Close FTP connection.
        
        :return: FtpResponse with disconnection status
        """
        try:
            if self._connection and self._connected:
                self._connection.quit()
                self._connected = False
                logger.info(f"Disconnected from {self.host}")
                return FtpResponse(True, "Disconnected successfully")
            else:
                return FtpResponse(True, "Not connected")
        except Exception as e:
            # Force close on error
            if self._connection:
                try:
                    self._connection.close()
                except:
                    pass
            self._connected = False
            logger.warning(f"Forced disconnect due to error: {e}")
            return FtpResponse(True, f"Forced disconnect: {e}")

    def is_connected(self) -> bool:
        """Check if currently connected to FTP server"""
        return self._connected and self._connection is not None

    def ensure_connected(self) -> FtpResponse:
        """Ensure connection is established, connect if not"""
        if not self.is_connected():
            return self.connect()
        return FtpResponse(True, "Already connected")

    def upload_file(self, local_path: str, remote_path: str, mode: str = 'binary') -> FtpResponse:
        """
        Upload a file to FTP server.
        
        :param local_path: Local file path
        :param remote_path: Remote file path
        :param mode: Transfer mode ('binary' or 'ascii')
        :return: FtpResponse with upload status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            # Check if local file exists
            if not os.path.exists(local_path):
                return FtpResponse(False, f"Local file not found: {local_path}")

            # Get file size for logging
            file_size = os.path.getsize(local_path)
            
            logger.info(f"Uploading {local_path} to {remote_path} ({file_size} bytes)")

            # Upload file
            with open(local_path, 'rb') as file:
                if mode == 'binary':
                    response = self._connection.storbinary(f'STOR {remote_path}', file)
                else:
                    response = self._connection.storlines(f'STOR {remote_path}', file)

            logger.info(f"Upload completed: {response}")
            return FtpResponse(True, response, {'size': file_size, 'remote_path': remote_path})

        except ftplib.error_perm as e:
            logger.error(f"Upload permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Upload error: {e}")
            return FtpResponse(False, f"Upload failed: {e}").set_error(e)

    def download_file(self, remote_path: str, local_path: str, mode: str = 'binary') -> FtpResponse:
        """
        Download a file from FTP server.
        
        :param remote_path: Remote file path
        :param local_path: Local file path
        :param mode: Transfer mode ('binary' or 'ascii')
        :return: FtpResponse with download status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            # Create local directory if needed
            local_dir = os.path.dirname(local_path)
            if local_dir and not os.path.exists(local_dir):
                os.makedirs(local_dir)

            logger.info(f"Downloading {remote_path} to {local_path}")

            # Download file
            with open(local_path, 'wb') as file:
                if mode == 'binary':
                    response = self._connection.retrbinary(f'RETR {remote_path}', file.write)
                else:
                    response = self._connection.retrlines(f'RETR {remote_path}', lambda line: file.write(line.encode() + b'\n'))

            file_size = os.path.getsize(local_path)
            logger.info(f"Download completed: {response} ({file_size} bytes)")
            return FtpResponse(True, response, {'size': file_size, 'local_path': local_path})

        except ftplib.error_perm as e:
            logger.error(f"Download permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Download error: {e}")
            return FtpResponse(False, f"Download failed: {e}").set_error(e)

    def list_directory(self, remote_path: str = '/') -> FtpResponse:
        """
        List directory contents.
        
        :param remote_path: Remote directory path
        :return: FtpResponse with directory listing
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Listing directory: {remote_path}")

            # Get directory listing
            items = []
            raw_listing = []
            
            def parse_line(line):
                raw_listing.append(line)
                # Parse line (basic parsing, format may vary by server)
                parts = line.split(None, 8)
                if len(parts) >= 9:
                    item = {
                        'permissions': parts[0],
                        'type': 'dir' if parts[0].startswith('d') else 'file',
                        'size': parts[4] if not parts[0].startswith('d') else 0,
                        'name': parts[8],
                        'raw': line
                    }
                    items.append(item)

            self._connection.dir(remote_path, parse_line)

            logger.info(f"Found {len(items)} items in {remote_path}")
            return FtpResponse(True, f"Listed {len(items)} items", {
                'items': items,
                'raw_listing': raw_listing,
                'path': remote_path
            })

        except ftplib.error_perm as e:
            logger.error(f"List directory permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"List directory error: {e}")
            return FtpResponse(False, f"List failed: {e}").set_error(e)

    def create_directory(self, remote_path: str) -> FtpResponse:
        """
        Create a directory on FTP server.
        
        :param remote_path: Remote directory path
        :return: FtpResponse with creation status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Creating directory: {remote_path}")
            response = self._connection.mkd(remote_path)
            logger.info(f"Directory created: {response}")
            return FtpResponse(True, response, {'path': remote_path})

        except ftplib.error_perm as e:
            logger.error(f"Create directory permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Create directory error: {e}")
            return FtpResponse(False, f"Create failed: {e}").set_error(e)

    def delete_file(self, remote_path: str) -> FtpResponse:
        """
        Delete a file from FTP server.
        
        :param remote_path: Remote file path
        :return: FtpResponse with deletion status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Deleting file: {remote_path}")
            response = self._connection.delete(remote_path)
            logger.info(f"File deleted: {response}")
            return FtpResponse(True, response, {'path': remote_path})

        except ftplib.error_perm as e:
            logger.error(f"Delete file permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Delete file error: {e}")
            return FtpResponse(False, f"Delete failed: {e}").set_error(e)

    def delete_directory(self, remote_path: str) -> FtpResponse:
        """
        Delete a directory from FTP server.
        
        :param remote_path: Remote directory path
        :return: FtpResponse with deletion status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Deleting directory: {remote_path}")
            response = self._connection.rmd(remote_path)
            logger.info(f"Directory deleted: {response}")
            return FtpResponse(True, response, {'path': remote_path})

        except ftplib.error_perm as e:
            logger.error(f"Delete directory permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Delete directory error: {e}")
            return FtpResponse(False, f"Delete failed: {e}").set_error(e)

    def rename(self, from_path: str, to_path: str) -> FtpResponse:
        """
        Rename a file or directory on FTP server.
        
        :param from_path: Current path
        :param to_path: New path
        :return: FtpResponse with rename status
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Renaming {from_path} to {to_path}")
            response = self._connection.rename(from_path, to_path)
            logger.info(f"Rename completed: {response}")
            return FtpResponse(True, response, {'from': from_path, 'to': to_path})

        except ftplib.error_perm as e:
            logger.error(f"Rename permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Rename error: {e}")
            return FtpResponse(False, f"Rename failed: {e}").set_error(e)

    def get_file_size(self, remote_path: str) -> FtpResponse:
        """
        Get file size on FTP server.
        
        :param remote_path: Remote file path
        :return: FtpResponse with file size
        """
        try:
            # Ensure connected
            conn_response = self.ensure_connected()
            if not conn_response.success:
                return conn_response

            logger.info(f"Getting size of {remote_path}")
            size = self._connection.size(remote_path)
            logger.info(f"File size: {size} bytes")
            return FtpResponse(True, f"Size: {size} bytes", {'size': size, 'path': remote_path})

        except ftplib.error_perm as e:
            logger.error(f"Get size permission error: {e}")
            return FtpResponse(False, f"Permission denied: {e}").set_error(e)
        except Exception as e:
            logger.error(f"Get size error: {e}")
            return FtpResponse(False, f"Get size failed: {e}").set_error(e)

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
        return False
