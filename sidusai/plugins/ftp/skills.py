from sidusai.plugins.ftp.values import FtpValue, FtpFileValue, FtpDirectoryValue, FtpListValue
from sidusai.plugins.ftp.components import FtpClientComponent, FtpResponse
import logging
import os
from pathlib import Path
from typing import List

# Get logger for FTP operations
logger = logging.getLogger(__name__)


def ftp_connect_skill(value: FtpValue, client: FtpClientComponent) -> FtpValue:
    """
    Skill to establish FTP connection.
    
    :param value: FtpValue with connection parameters
    :param client: FtpClientComponent instance
    :return: FtpValue with connection result
    """
    value.set_operation('connect')
    response = client.connect()
    
    if response.success:
        value.set_result(response.data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_disconnect_skill(value: FtpValue, client: FtpClientComponent) -> FtpValue:
    """
    Skill to close FTP connection.
    
    :param value: FtpValue
    :param client: FtpClientComponent instance
    :return: FtpValue with disconnection result
    """
    value.set_operation('disconnect')
    response = client.disconnect()
    
    if response.success:
        value.set_result(response.message)
    else:
        value.set_error(response.message)
    
    return value


def ftp_upload_file_skill(value: FtpFileValue, client: FtpClientComponent) -> FtpFileValue:
    """
    Skill to upload a single file to FTP server.
    
    :param value: FtpFileValue with local and remote paths
    :param client: FtpClientComponent instance
    :return: FtpFileValue with upload result
    """
    value.set_operation('upload_file')
    
    if not value.local_path:
        value.set_error("Local path not specified")
        return value
    
    if not value.remote_path:
        value.set_error("Remote path not specified")
        return value
    
    response = client.upload_file(value.local_path, value.remote_path, value.transfer_mode)
    
    if response.success:
        value.set_result(response.data)
        value.file_size = response.data.get('size') if response.data else None
    else:
        value.set_error(response.message)
    
    return value


def ftp_upload_directory_skill(value: FtpDirectoryValue, client: FtpClientComponent) -> FtpDirectoryValue:
    """
    Skill to upload a directory to FTP server (recursively if specified).
    
    :param value: FtpDirectoryValue with local and remote directory paths
    :param client: FtpClientComponent instance
    :return: FtpDirectoryValue with upload result
    """
    value.set_operation('upload_directory')
    
    if not value.local_dir:
        value.set_error("Local directory not specified")
        return value
    
    if not value.remote_dir:
        value.set_error("Remote directory not specified")
        return value
    
    if not os.path.exists(value.local_dir):
        value.set_error(f"Local directory not found: {value.local_dir}")
        return value
    
    try:
        uploaded_files = []
        created_dirs = []
        
        # Ensure connected
        conn_response = client.ensure_connected()
        if not conn_response.success:
            value.set_error(conn_response.message)
            return value
        
        # Create base remote directory
        create_response = client.create_directory(value.remote_dir)
        if create_response.success:
            created_dirs.append(value.remote_dir)
        
        # Walk through local directory
        for root, dirs, files in os.walk(value.local_dir):
            # Calculate relative path
            rel_path = os.path.relpath(root, value.local_dir)
            
            # Determine remote path
            if rel_path == '.':
                remote_root = value.remote_dir
            else:
                remote_root = f"{value.remote_dir}/{rel_path.replace(os.sep, '/')}"
            
            # Create subdirectories
            if value.recursive:
                for dir_name in dirs:
                    remote_subdir = f"{remote_root}/{dir_name}"
                    create_response = client.create_directory(remote_subdir)
                    if create_response.success:
                        created_dirs.append(remote_subdir)
            
            # Upload files
            for file_name in files:
                local_file = os.path.join(root, file_name)
                remote_file = f"{remote_root}/{file_name}"
                
                upload_response = client.upload_file(local_file, remote_file)
                if upload_response.success:
                    uploaded_files.append(remote_file)
                else:
                    logger.warning(f"Failed to upload {local_file}: {upload_response.message}")
            
            # If not recursive, break after first iteration
            if not value.recursive:
                break
        
        value.set_result({
            'uploaded_files': uploaded_files,
            'created_directories': created_dirs,
            'total_files': len(uploaded_files),
            'total_directories': len(created_dirs)
        })
        value.set_file_list(uploaded_files)
        value.set_directory_list(created_dirs)
        
    except Exception as e:
        logger.error(f"Directory upload error: {e}")
        value.set_error(str(e))
    
    return value


def ftp_download_file_skill(value: FtpFileValue, client: FtpClientComponent) -> FtpFileValue:
    """
    Skill to download a single file from FTP server.
    
    :param value: FtpFileValue with remote and local paths
    :param client: FtpClientComponent instance
    :return: FtpFileValue with download result
    """
    value.set_operation('download_file')
    
    if not value.remote_path:
        value.set_error("Remote path not specified")
        return value
    
    if not value.local_path:
        value.set_error("Local path not specified")
        return value
    
    response = client.download_file(value.remote_path, value.local_path, value.transfer_mode)
    
    if response.success:
        value.set_result(response.data)
        value.file_size = response.data.get('size') if response.data else None
    else:
        value.set_error(response.message)
    
    return value


def ftp_download_directory_skill(value: FtpDirectoryValue, client: FtpClientComponent) -> FtpDirectoryValue:
    """
    Skill to download a directory from FTP server (recursively if specified).
    
    :param value: FtpDirectoryValue with remote and local directory paths
    :param client: FtpClientComponent instance
    :return: FtpDirectoryValue with download result
    """
    value.set_operation('download_directory')
    
    if not value.remote_dir:
        value.set_error("Remote directory not specified")
        return value
    
    if not value.local_dir:
        value.set_error("Local directory not specified")
        return value
    
    try:
        downloaded_files = []
        created_dirs = []
        
        # Ensure connected
        conn_response = client.ensure_connected()
        if not conn_response.success:
            value.set_error(conn_response.message)
            return value
        
        # Create local base directory
        os.makedirs(value.local_dir, exist_ok=True)
        created_dirs.append(value.local_dir)
        
        # Helper function to download recursively
        def download_recursive(remote_path: str, local_path: str):
            # List remote directory
            list_response = client.list_directory(remote_path)
            if not list_response.success:
                logger.warning(f"Failed to list {remote_path}: {list_response.message}")
                return
            
            items = list_response.data.get('items', [])
            
            for item in items:
                item_name = item['name']
                item_type = item['type']
                
                # Skip . and ..
                if item_name in ['.', '..']:
                    continue
                
                remote_item = f"{remote_path}/{item_name}"
                local_item = os.path.join(local_path, item_name)
                
                if item_type == 'dir':
                    if value.recursive:
                        # Create local directory
                        os.makedirs(local_item, exist_ok=True)
                        created_dirs.append(local_item)
                        # Recursively download
                        download_recursive(remote_item, local_item)
                elif item_type == 'file':
                    # Download file
                    download_response = client.download_file(remote_item, local_item)
                    if download_response.success:
                        downloaded_files.append(local_item)
                    else:
                        logger.warning(f"Failed to download {remote_item}: {download_response.message}")
        
        # Start recursive download
        download_recursive(value.remote_dir, value.local_dir)
        
        value.set_result({
            'downloaded_files': downloaded_files,
            'created_directories': created_dirs,
            'total_files': len(downloaded_files),
            'total_directories': len(created_dirs)
        })
        value.set_file_list(downloaded_files)
        value.set_directory_list(created_dirs)
        
    except Exception as e:
        logger.error(f"Directory download error: {e}")
        value.set_error(str(e))
    
    return value


def ftp_list_directory_skill(value: FtpListValue, client: FtpClientComponent) -> FtpListValue:
    """
    Skill to list directory contents on FTP server.
    
    :param value: FtpListValue with remote path
    :param client: FtpClientComponent instance
    :return: FtpListValue with directory listing
    """
    value.set_operation('list_directory')
    
    response = client.list_directory(value.remote_path)
    
    if response.success:
        data = response.data
        value.set_items(data.get('items', []))
        value.set_raw_listing(data.get('raw_listing', []))
        value.set_result(data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_delete_file_skill(value: FtpFileValue, client: FtpClientComponent) -> FtpFileValue:
    """
    Skill to delete a file from FTP server.
    
    :param value: FtpFileValue with remote path
    :param client: FtpClientComponent instance
    :return: FtpFileValue with deletion result
    """
    value.set_operation('delete_file')
    
    if not value.remote_path:
        value.set_error("Remote path not specified")
        return value
    
    response = client.delete_file(value.remote_path)
    
    if response.success:
        value.set_result(response.data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_delete_directory_skill(value: FtpDirectoryValue, client: FtpClientComponent) -> FtpDirectoryValue:
    """
    Skill to delete a directory from FTP server.
    
    :param value: FtpDirectoryValue with remote path
    :param client: FtpClientComponent instance
    :return: FtpDirectoryValue with deletion result
    """
    value.set_operation('delete_directory')
    
    if not value.remote_dir:
        value.set_error("Remote directory not specified")
        return value
    
    response = client.delete_directory(value.remote_dir)
    
    if response.success:
        value.set_result(response.data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_rename_skill(value: FtpFileValue, client: FtpClientComponent) -> FtpFileValue:
    """
    Skill to rename a file or directory on FTP server.
    Uses local_path as source and remote_path as destination.
    
    :param value: FtpFileValue with paths (local_path=from, remote_path=to)
    :param client: FtpClientComponent instance
    :return: FtpFileValue with rename result
    """
    value.set_operation('rename')
    
    if not value.local_path:
        value.set_error("Source path (local_path) not specified")
        return value
    
    if not value.remote_path:
        value.set_error("Destination path (remote_path) not specified")
        return value
    
    response = client.rename(value.local_path, value.remote_path)
    
    if response.success:
        value.set_result(response.data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_create_directory_skill(value: FtpDirectoryValue, client: FtpClientComponent) -> FtpDirectoryValue:
    """
    Skill to create a directory on FTP server.
    
    :param value: FtpDirectoryValue with remote directory path
    :param client: FtpClientComponent instance
    :return: FtpDirectoryValue with creation result
    """
    value.set_operation('create_directory')
    
    if not value.remote_dir:
        value.set_error("Remote directory not specified")
        return value
    
    response = client.create_directory(value.remote_dir)
    
    if response.success:
        value.set_result(response.data)
    else:
        value.set_error(response.message)
    
    return value


def ftp_get_file_size_skill(value: FtpFileValue, client: FtpClientComponent) -> FtpFileValue:
    """
    Skill to get file size on FTP server.
    
    :param value: FtpFileValue with remote path
    :param client: FtpClientComponent instance
    :return: FtpFileValue with file size
    """
    value.set_operation('get_file_size')
    
    if not value.remote_path:
        value.set_error("Remote path not specified")
        return value
    
    response = client.get_file_size(value.remote_path)
    
    if response.success:
        value.set_result(response.data)
        value.file_size = response.data.get('size') if response.data else None
    else:
        value.set_error(response.message)
    
    return value
