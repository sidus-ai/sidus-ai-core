"""
SSH Plugin for SidusAI Framework

This plugin provides SSH connectivity and remote server management capabilities.
It allows agents to execute commands, manage files, and perform system operations on remote servers.
"""

import sidusai as sai

__required_modules__ = ['paramiko']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.ssh.skills as skills
import sidusai.plugins.ssh.components as components
from sidusai.plugins.ssh.types import SSHValue, SSHCommandValue, SSHFileValue, SSHSystemInfoValue
from sidusai.plugins.ssh.components import SSHConnectionConfig


__default_ssh_agent_name__ = 'ssh_agent'


class SSHPlugin(sai.AgentPlugin):
    """
    SSH Plugin for connecting to and managing remote servers.
    
    This plugin provides components and skills for SSH operations including:
    - Command execution
    - File operations (upload, download, read, write)
    - Directory management
    - System information retrieval
    """
    
    def __init__(self, host: str, port: int = 22, username: str = None,
                 password: str = None, key_filename: str = None,
                 timeout: int = 10, look_for_keys: bool = True):
        """
        Initialize SSH plugin with connection configuration.
        
        :param host: SSH server hostname or IP
        :param port: SSH port (default: 22)
        :param username: SSH username
        :param password: SSH password (optional if using key authentication)
        :param key_filename: Path to private key file (optional)
        :param timeout: Connection timeout in seconds
        :param look_for_keys: Whether to search for private keys
        """
        super().__init__()
        
        self.config = SSHConnectionConfig(
            host=host,
            port=port,
            username=username,
            password=password,
            key_filename=key_filename,
            timeout=timeout,
            look_for_keys=look_for_keys
        )
    
    def apply_plugin(self, agent: sai.Agent):
        """
        Register SSH components and skills to the agent.
        
        :param agent: The agent to apply the plugin to
        """
        # Register SSH connection component
        agent.add_component_builder(self._build_ssh_connection)
        
        # Register all SSH skills
        agent.add_skill(skills.check_command_exists_skill, 'check_command_exists')
        agent.add_skill(skills.check_file_exists_skill, 'check_file_exists')
        agent.add_skill(skills.create_directory_skill, 'create_directory')
        agent.add_skill(skills.delete_file_skill, 'delete_file')
        agent.add_skill(skills.download_file_skill, 'download_file')
        agent.add_skill(skills.execute_command_skill, 'execute_command')
        agent.add_skill(skills.execute_script_skill, 'execute_script')
        agent.add_skill(skills.get_system_info_skill, 'get_system_info')
        agent.add_skill(skills.list_directory_skill, 'list_directory')
        agent.add_skill(skills.move_rename_skill, 'move_rename')
        agent.add_skill(skills.read_file_content_skill, 'read_file_content')
        agent.add_skill(skills.upload_file_skill, 'upload_file')
        agent.add_skill(skills.write_file_content_skill, 'write_file_content')
    
    def _build_ssh_connection(self) -> components.SSHConnectionComponent:
        """Build and return SSH connection component."""
        return components.SSHConnectionComponent(self.config)


# Task classes for different SSH operations

class SSHCommandTask(sai.CompletedAgentTask):
    """Task for executing SSH commands."""
    pass


class SSHFileOperationTask(sai.CompletedAgentTask):
    """Task for SSH file operations."""
    pass


class SSHSystemInfoTask(sai.CompletedAgentTask):
    """Task for retrieving system information."""
    pass


class SSHAgent(sai.Agent):
    """
    Pre-configured SSH agent for remote server management.
    
    This agent provides a convenient interface for executing SSH operations
    with automatic task and skill registration.
    """
    
    def __init__(self, host: str, port: int = 22, username: str = None,
                 password: str = None, key_filename: str = None,
                 timeout: int = 10, look_for_keys: bool = True,
                 custom_skills: list = None):
        """
        Initialize SSH agent.
        
        :param host: SSH server hostname or IP
        :param port: SSH port (default: 22)
        :param username: SSH username
        :param password: SSH password (optional if using key authentication)
        :param key_filename: Path to private key file (optional)
        :param timeout: Connection timeout in seconds
        :param look_for_keys: Whether to search for private keys
        :param custom_skills: Additional custom skills to register
        """
        super().__init__(__default_ssh_agent_name__)
        
        # Apply SSH plugin
        ssh_plugin = SSHPlugin(
            host=host,
            port=port,
            username=username,
            password=password,
            key_filename=key_filename,
            timeout=timeout,
            look_for_keys=look_for_keys
        )
        ssh_plugin.apply_plugin(self)
        
        # Register custom skills if provided
        if custom_skills:
            for skill in custom_skills:
                self.add_skill(skill)
        
        # Register default tasks with common skill combinations
        
        # Command execution tasks
        command_skills = [
            'execute_command',
            'check_command_exists',
            'execute_script'
        ]
        command_skill_names = _cp.build_and_register_task_skill_names(command_skills, self)
        self.task_registration(SSHCommandTask, skill_names=command_skill_names)
        
        # File operation tasks
        file_skills = [
            'check_file_exists',
            'create_directory',
            'delete_file',
            'download_file',
            'upload_file',
            'read_file_content',
            'write_file_content',
            'list_directory',
            'move_rename'
        ]
        file_skill_names = _cp.build_and_register_task_skill_names(file_skills, self)
        self.task_registration(SSHFileOperationTask, skill_names=file_skill_names)
        
        # System info task
        system_skills = ['get_system_info', 'execute_command']
        system_skill_names = _cp.build_and_register_task_skill_names(system_skills, self)
        self.task_registration(SSHSystemInfoTask, skill_names=system_skill_names)
        
        # Store connection component reference for cleanup
        self._ssh_client = None
    
    def execute_command(self, command: str, handler=None) -> SSHCommandTask:
        """
        Execute a command on the remote server.
        
        :param command: Command to execute
        :param handler: Callback function to handle result
        :return: SSHCommandTask
        """
        value = SSHCommandValue(command=command)
        task = SSHCommandTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def execute_script(self, script_content: str, interpreter: str = '/bin/bash', 
                      handler=None) -> SSHCommandTask:
        """
        Execute a script on the remote server.
        
        :param script_content: Script content to execute
        :param interpreter: Script interpreter (default: /bin/bash)
        :param handler: Callback function to handle result
        :return: SSHCommandTask
        """
        value = SSHCommandValue()
        value.metadata['script_content'] = script_content
        value.metadata['interpreter'] = interpreter
        task = SSHCommandTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def upload_file(self, local_path: str, remote_path: str, handler=None) -> SSHFileOperationTask:
        """
        Upload a file to the remote server.
        
        :param local_path: Local file path
        :param remote_path: Remote destination path
        :param handler: Callback function to handle result
        :return: SSHFileOperationTask
        """
        value = SSHFileValue(path=remote_path)
        value.metadata['local_path'] = local_path
        task = SSHFileOperationTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def download_file(self, remote_path: str, local_path: str, handler=None) -> SSHFileOperationTask:
        """
        Download a file from the remote server.
        
        :param remote_path: Remote file path
        :param local_path: Local destination path
        :param handler: Callback function to handle result
        :return: SSHFileOperationTask
        """
        value = SSHFileValue(path=remote_path)
        value.metadata['local_path'] = local_path
        task = SSHFileOperationTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def read_file(self, remote_path: str, handler=None) -> SSHFileOperationTask:
        """
        Read content from a remote file.
        
        :param remote_path: Remote file path
        :param handler: Callback function to handle result
        :return: SSHFileOperationTask
        """
        value = SSHFileValue(path=remote_path)
        task = SSHFileOperationTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def write_file(self, remote_path: str, content: str, handler=None) -> SSHFileOperationTask:
        """
        Write content to a remote file.
        
        :param remote_path: Remote file path
        :param content: Content to write
        :param handler: Callback function to handle result
        :return: SSHFileOperationTask
        """
        value = SSHFileValue(path=remote_path)
        value.set_content(content)
        task = SSHFileOperationTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def get_system_info(self, handler=None) -> SSHSystemInfoTask:
        """
        Get system information from the remote server.
        
        :param handler: Callback function to handle result
        :return: SSHSystemInfoTask
        """
        value = SSHSystemInfoValue()
        task = SSHSystemInfoTask(self).data(value)
        if handler:
            task.then(handler)
        self.task_execute(task)
        return task
    
    def cleanup(self):
        """Cleanup SSH connections."""
        if self._ssh_client:
            self._ssh_client.disconnect()
