"""
SSH Skills for SidusAI Framework

This module contains skill functions for various SSH operations.
Skills are transformations that take SSH values and perform operations using the SSH connection component.
"""

from sidusai.plugins.ssh.types import SSHValue, SSHCommandValue, SSHFileValue, SSHSystemInfoValue
from sidusai.plugins.ssh.components import SSHConnectionComponent


def check_command_exists_skill(value: SSHCommandValue, 
                               ssh_client: SSHConnectionComponent) -> SSHCommandValue:
    """
    Check if a command exists on the remote system.
    
    :param value: SSHCommandValue containing the command to check
    :param ssh_client: SSH connection component
    :return: SSHCommandValue with result
    """
    if not value.command:
        raise ValueError("Command name is required")
    
    result = ssh_client.check_command_exists(value.command)
    value.add_result('check_command_exists', result)
    return value


def check_file_exists_skill(value: SSHFileValue, 
                            ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Check if a file or directory exists on the remote system.
    
    :param value: SSHFileValue containing the path to check
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("File path is required")
    
    result = ssh_client.check_file_exists(value.path)
    value.add_result('check_file_exists', result)
    return value


def create_directory_skill(value: SSHFileValue, 
                          ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Create a directory on the remote system.
    
    :param value: SSHFileValue containing the directory path
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("Directory path is required")
    
    mode = value.metadata.get('mode', 0o755)
    parents = value.metadata.get('parents', True)
    
    result = ssh_client.create_directory(value.path, mode=mode, parents=parents)
    value.add_result('create_directory', result)
    return value


def delete_file_skill(value: SSHFileValue, 
                     ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Delete a file or directory on the remote system.
    
    :param value: SSHFileValue containing the path to delete
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("File path is required")
    
    recursive = value.metadata.get('recursive', False)
    
    result = ssh_client.delete_file(value.path, recursive=recursive)
    value.add_result('delete_file', result)
    return value


def download_file_skill(value: SSHFileValue, 
                       ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Download a file from the remote system.
    
    :param value: SSHFileValue containing remote and local paths
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("Remote file path is required")
    
    local_path = value.metadata.get('local_path')
    if not local_path:
        raise ValueError("Local file path is required in metadata")
    
    result = ssh_client.download_file(value.path, local_path)
    value.add_result('download_file', result)
    return value


def execute_command_skill(value: SSHCommandValue, 
                         ssh_client: SSHConnectionComponent) -> SSHCommandValue:
    """
    Execute a command on the remote system.
    
    :param value: SSHCommandValue containing the command to execute
    :param ssh_client: SSH connection component
    :return: SSHCommandValue with result
    """
    if not value.command:
        raise ValueError("Command is required")
    
    result = ssh_client.execute_command(value.command)
    value.add_result('execute_command', result)
    return value


def execute_script_skill(value: SSHCommandValue, 
                        ssh_client: SSHConnectionComponent) -> SSHCommandValue:
    """
    Execute a script on the remote system.
    
    :param value: SSHCommandValue containing the script content
    :param ssh_client: SSH connection component
    :return: SSHCommandValue with result
    """
    script_content = value.metadata.get('script_content')
    if not script_content:
        raise ValueError("Script content is required in metadata")
    
    interpreter = value.metadata.get('interpreter', '/bin/bash')
    
    result = ssh_client.execute_script(script_content, interpreter=interpreter)
    value.add_result('execute_script', result)
    return value


def get_system_info_skill(value: SSHSystemInfoValue, 
                         ssh_client: SSHConnectionComponent) -> SSHSystemInfoValue:
    """
    Get system information from the remote server.
    
    :param value: SSHSystemInfoValue
    :param ssh_client: SSH connection component
    :return: SSHSystemInfoValue with result
    """
    result = ssh_client.get_system_info()
    value.add_result('get_system_info', result)
    return value


def list_directory_skill(value: SSHFileValue, 
                        ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    List contents of a directory on the remote system.
    
    :param value: SSHFileValue containing the directory path
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    path = value.path or '.'
    
    result = ssh_client.list_directory(path)
    if result.success:
        value.set_file_list(result.data)
    value.add_result('list_directory', result)
    return value


def move_rename_skill(value: SSHFileValue, 
                     ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Move or rename a file/directory on the remote system.
    
    :param value: SSHFileValue containing the old path
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("Old path is required")
    
    new_path = value.metadata.get('new_path')
    if not new_path:
        raise ValueError("New path is required in metadata")
    
    result = ssh_client.move_rename(value.path, new_path)
    value.add_result('move_rename', result)
    value.path = new_path  # Update path to new location
    return value


def read_file_content_skill(value: SSHFileValue, 
                           ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Read content from a file on the remote system.
    
    :param value: SSHFileValue containing the file path
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("File path is required")
    
    encoding = value.metadata.get('encoding', 'utf-8')
    
    result = ssh_client.read_file_content(value.path, encoding=encoding)
    if result.success:
        value.set_content(result.data)
    value.add_result('read_file_content', result)
    return value


def upload_file_skill(value: SSHFileValue, 
                     ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Upload a file to the remote system.
    
    :param value: SSHFileValue containing the remote path
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("Remote file path is required")
    
    local_path = value.metadata.get('local_path')
    if not local_path:
        raise ValueError("Local file path is required in metadata")
    
    result = ssh_client.upload_file(local_path, value.path)
    value.add_result('upload_file', result)
    return value


def write_file_content_skill(value: SSHFileValue, 
                            ssh_client: SSHConnectionComponent) -> SSHFileValue:
    """
    Write content to a file on the remote system.
    
    :param value: SSHFileValue containing the file path and content
    :param ssh_client: SSH connection component
    :return: SSHFileValue with result
    """
    if not value.path:
        raise ValueError("File path is required")
    
    content = value.content
    if content is None:
        content = value.metadata.get('content', '')
    
    encoding = value.metadata.get('encoding', 'utf-8')
    mode = value.metadata.get('write_mode', 'w')
    
    result = ssh_client.write_file_content(value.path, content, encoding=encoding, mode=mode)
    value.add_result('write_file_content', result)
    return value
