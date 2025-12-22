"""
SSH Value Types for SidusAI Framework

This module contains value wrapper classes for SSH operations.
"""

from sidusai.core.types import AgentValue
from typing import Any, Dict, List, Optional
from sidusai.plugins.ssh.components import SSHOperationResult, FileInfo, SystemInfo


class SSHValue(AgentValue):
    """Base value class for SSH operations."""
    
    def __init__(self, operation: str = None, result: SSHOperationResult = None, 
                 metadata: Dict[str, Any] = None):
        super().__init__()
        self.operation = operation
        self.result = result
        self.metadata = metadata or {}
        self.history: List[SSHOperationResult] = []
        
        if result:
            self.history.append(result)
    
    def add_result(self, operation: str, result: SSHOperationResult):
        """Add a new operation result to the value."""
        self.operation = operation
        self.result = result
        self.history.append(result)
        return self
    
    def get_data(self) -> Any:
        """Get the data from the current result."""
        return self.result.data if self.result else None
    
    def is_success(self) -> bool:
        """Check if the current operation was successful."""
        return self.result.success if self.result else False


class SSHCommandValue(SSHValue):
    """Value wrapper for SSH command execution results."""
    
    def __init__(self, command: str = None, result: SSHOperationResult = None):
        super().__init__(operation='execute_command', result=result)
        self.command = command
    
    def get_output(self) -> str:
        """Get the command output."""
        return self.result.data if self.result and self.result.success else ""
    
    def get_error(self) -> Optional[str]:
        """Get the error message if any."""
        return self.result.error if self.result else None
    
    def get_exit_code(self) -> Optional[int]:
        """Get the command exit code."""
        return self.result.exit_code if self.result else None


class SSHFileValue(SSHValue):
    """Value wrapper for SSH file operation results."""
    
    def __init__(self, path: str = None, operation: str = None, 
                 result: SSHOperationResult = None):
        super().__init__(operation=operation, result=result)
        self.path = path
        self.content: Optional[str] = None
        self.file_list: Optional[List[FileInfo]] = None
    
    def set_content(self, content: str):
        """Set file content."""
        self.content = content
        return self
    
    def set_file_list(self, file_list: List[FileInfo]):
        """Set list of files."""
        self.file_list = file_list
        return self


class SSHSystemInfoValue(SSHValue):
    """Value wrapper for system information."""
    
    def __init__(self, result: SSHOperationResult = None):
        super().__init__(operation='get_system_info', result=result)
        self.system_info: Optional[SystemInfo] = None
        
        if result and result.success and isinstance(result.data, SystemInfo):
            self.system_info = result.data
    
    def add_result(self, operation: str, result: SSHOperationResult):
        """Add result and update system_info."""
        super().add_result(operation, result)
        if result and result.success and isinstance(result.data, SystemInfo):
            self.system_info = result.data
        return self
    
    def get_info_dict(self) -> Dict[str, Any]:
        """Get system info as dictionary."""
        return self.system_info.to_dict() if self.system_info else {}

