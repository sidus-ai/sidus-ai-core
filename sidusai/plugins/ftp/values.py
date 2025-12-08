from sidusai.core.types import AgentValue
from typing import Optional, Dict, Any, List


class FtpValue(AgentValue):
    """
    Base value type for FTP operations.
    Wraps FTP connection details and operation results for transformation through skill chains.
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True):
        super().__init__()
        
        # Connection parameters
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.timeout = timeout
        self.passive = passive
        
        # Operation tracking
        self.operation = None
        self.result = None
        self.error = None
        self.success = True
        
        # Additional metadata
        self.metadata: Dict[str, Any] = {}

    def set_operation(self, operation: str):
        """Set the current operation being performed"""
        self.operation = operation
        return self

    def set_result(self, result: Any):
        """Set the result of the operation"""
        self.result = result
        self.success = True
        return self

    def set_error(self, error: str):
        """Set an error message"""
        self.error = error
        self.success = False
        return self

    def add_metadata(self, key: str, value: Any):
        """Add metadata to the value"""
        self.metadata[key] = value
        return self


class FtpFileValue(FtpValue):
    """
    Specialized value type for file operations.
    Extends FtpValue with file-specific properties.
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True,
                 local_path: Optional[str] = None, remote_path: Optional[str] = None):
        super().__init__(host, port, username, password, use_tls, timeout, passive)
        
        self.local_path = local_path
        self.remote_path = remote_path
        self.file_data: Optional[bytes] = None
        self.file_size: Optional[int] = None
        self.transfer_mode: str = 'binary'  # 'binary' or 'ascii'

    def set_local_path(self, path: str):
        """Set the local file path"""
        self.local_path = path
        return self

    def set_remote_path(self, path: str):
        """Set the remote file path"""
        self.remote_path = path
        return self

    def set_file_data(self, data: bytes):
        """Set file data for in-memory operations"""
        self.file_data = data
        return self

    def set_transfer_mode(self, mode: str):
        """Set transfer mode: 'binary' or 'ascii'"""
        if mode not in ['binary', 'ascii']:
            raise ValueError("Transfer mode must be 'binary' or 'ascii'")
        self.transfer_mode = mode
        return self


class FtpDirectoryValue(FtpValue):
    """
    Specialized value type for directory operations.
    Extends FtpValue with directory-specific properties.
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True,
                 local_dir: Optional[str] = None, remote_dir: Optional[str] = None):
        super().__init__(host, port, username, password, use_tls, timeout, passive)
        
        self.local_dir = local_dir
        self.remote_dir = remote_dir
        self.file_list: List[str] = []
        self.directory_list: List[str] = []
        self.recursive: bool = False

    def set_local_dir(self, path: str):
        """Set the local directory path"""
        self.local_dir = path
        return self

    def set_remote_dir(self, path: str):
        """Set the remote directory path"""
        self.remote_dir = path
        return self

    def set_file_list(self, files: List[str]):
        """Set the list of files"""
        self.file_list = files
        return self

    def set_directory_list(self, directories: List[str]):
        """Set the list of directories"""
        self.directory_list = directories
        return self

    def set_recursive(self, recursive: bool):
        """Set whether operations should be recursive"""
        self.recursive = recursive
        return self


class FtpListValue(FtpValue):
    """
    Specialized value type for directory listing operations.
    Contains detailed information about files and directories.
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True,
                 remote_path: str = '/'):
        super().__init__(host, port, username, password, use_tls, timeout, passive)
        
        self.remote_path = remote_path
        self.items: List[Dict[str, Any]] = []
        self.raw_listing: List[str] = []

    def set_items(self, items: List[Dict[str, Any]]):
        """
        Set the parsed directory items.
        Each item should be a dict with keys: name, type, size, permissions, modified_time
        """
        self.items = items
        return self

    def set_raw_listing(self, listing: List[str]):
        """Set the raw FTP directory listing"""
        self.raw_listing = listing
        return self

    def get_files(self) -> List[Dict[str, Any]]:
        """Get only files from the listing"""
        return [item for item in self.items if item.get('type') == 'file']

    def get_directories(self) -> List[Dict[str, Any]]:
        """Get only directories from the listing"""
        return [item for item in self.items if item.get('type') == 'dir']
