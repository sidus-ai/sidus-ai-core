import sidusai as sai
import sidusai.core.plugin as _cp
import sidusai.plugins.ftp.skills as skills
import sidusai.plugins.ftp.components as components
import sidusai.plugins.ftp.values as values

__default_ftp_agent_name__ = 'ftp_agent'


class FtpPlugin(sai.AgentPlugin):
    """
    FTP Management Plugin for sidus-ai-core framework.
    
    Provides FTP connection management and file operations including:
    - File upload/download
    - Directory operations (recursive)
    - Directory listing
    - File management (delete, rename, create)
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True):
        """
        Initialize FTP plugin.
        
        :param host: FTP server hostname or IP
        :param port: FTP server port (default: 21)
        :param username: FTP username (default: anonymous)
        :param password: FTP password
        :param use_tls: Use FTPS (FTP over TLS) if True
        :param timeout: Connection timeout in seconds
        :param passive: Use passive mode if True
        """
        super().__init__()
        
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.timeout = timeout
        self.passive = passive

    def apply_plugin(self, agent: sai.Agent):
        """
        Apply FTP plugin to agent.
        Registers FTP client component and all FTP skills.
        
        :param agent: The agent object that the plugin integrates into
        """
        # Register FTP client component
        agent.add_component_builder(self._build_ftp_client)
        
        # Register all FTP skills
        agent.add_skill(skills.ftp_connect_skill)
        agent.add_skill(skills.ftp_disconnect_skill)
        agent.add_skill(skills.ftp_upload_file_skill)
        agent.add_skill(skills.ftp_upload_directory_skill)
        agent.add_skill(skills.ftp_download_file_skill)
        agent.add_skill(skills.ftp_download_directory_skill)
        agent.add_skill(skills.ftp_list_directory_skill)
        agent.add_skill(skills.ftp_delete_file_skill)
        agent.add_skill(skills.ftp_delete_directory_skill)
        agent.add_skill(skills.ftp_rename_skill)
        agent.add_skill(skills.ftp_create_directory_skill)
        agent.add_skill(skills.ftp_get_file_size_skill)

    def _build_ftp_client(self) -> components.FtpClientComponent:
        """
        Build FTP client component.
        
        :return: FtpClientComponent instance
        """
        return components.FtpClientComponent(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive
        )


class FtpTask(sai.CompletedAgentTask):
    """
    Task class for FTP operations.
    Extends CompletedAgentTask for easy task creation and execution.
    """
    pass


class FtpAgent(sai.Agent):
    """
    Convenience agent with pre-configured FTP capabilities.
    
    Provides easy-to-use methods for common FTP operations without
    requiring manual task creation and skill registration.
    """

    def __init__(self, host: str, port: int = 21, username: str = '', password: str = '',
                 use_tls: bool = False, timeout: int = 30, passive: bool = True,
                 additional_skills: list = None):
        """
        Initialize FTP agent.
        
        :param host: FTP server hostname or IP
        :param port: FTP server port (default: 21)
        :param username: FTP username (default: anonymous)
        :param password: FTP password
        :param use_tls: Use FTPS (FTP over TLS) if True
        :param timeout: Connection timeout in seconds
        :param passive: Use passive mode if True
        :param additional_skills: Additional skills to register
        """
        super().__init__(__default_ftp_agent_name__)
        
        # Store connection parameters
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.timeout = timeout
        self.passive = passive
        
        # Apply FTP plugin
        ftp_plugin = FtpPlugin(
            host=host,
            port=port,
            username=username,
            password=password,
            use_tls=use_tls,
            timeout=timeout,
            passive=passive
        )
        ftp_plugin.apply_plugin(self)
        
        # Register task with all FTP skills
        task_skills = additional_skills if additional_skills is not None else []
        task_skills.extend([
            skills.ftp_connect_skill,
            skills.ftp_disconnect_skill,
            skills.ftp_upload_file_skill,
            skills.ftp_upload_directory_skill,
            skills.ftp_download_file_skill,
            skills.ftp_download_directory_skill,
            skills.ftp_list_directory_skill,
            skills.ftp_delete_file_skill,
            skills.ftp_delete_directory_skill,
            skills.ftp_rename_skill,
            skills.ftp_create_directory_skill,
            skills.ftp_get_file_size_skill,
        ])
        
        skill_names = _cp.build_and_register_task_skill_names(task_skills, self)
        self.task_registration(FtpTask, skill_names=skill_names)

    def upload_file(self, local_path: str, remote_path: str, handler=None):
        """
        Upload a file to FTP server.
        
        :param local_path: Local file path
        :param remote_path: Remote file path
        :param handler: Callback handler for completion
        """
        value = values.FtpFileValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            local_path=local_path,
            remote_path=remote_path
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def upload_directory(self, local_dir: str, remote_dir: str, recursive: bool = True, handler=None):
        """
        Upload a directory to FTP server.
        
        :param local_dir: Local directory path
        :param remote_dir: Remote directory path
        :param recursive: Upload recursively if True
        :param handler: Callback handler for completion
        """
        value = values.FtpDirectoryValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            local_dir=local_dir,
            remote_dir=remote_dir
        )
        value.set_recursive(recursive)
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def download_file(self, remote_path: str, local_path: str, handler=None):
        """
        Download a file from FTP server.
        
        :param remote_path: Remote file path
        :param local_path: Local file path
        :param handler: Callback handler for completion
        """
        value = values.FtpFileValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            local_path=local_path,
            remote_path=remote_path
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def download_directory(self, remote_dir: str, local_dir: str, recursive: bool = True, handler=None):
        """
        Download a directory from FTP server.
        
        :param remote_dir: Remote directory path
        :param local_dir: Local directory path
        :param recursive: Download recursively if True
        :param handler: Callback handler for completion
        """
        value = values.FtpDirectoryValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            local_dir=local_dir,
            remote_dir=remote_dir
        )
        value.set_recursive(recursive)
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def list_directory(self, remote_path: str = '/', handler=None):
        """
        List directory contents on FTP server.
        
        :param remote_path: Remote directory path
        :param handler: Callback handler for completion
        """
        value = values.FtpListValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            remote_path=remote_path
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def delete_file(self, remote_path: str, handler=None):
        """
        Delete a file from FTP server.
        
        :param remote_path: Remote file path
        :param handler: Callback handler for completion
        """
        value = values.FtpFileValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            remote_path=remote_path
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def delete_directory(self, remote_dir: str, handler=None):
        """
        Delete a directory from FTP server.
        
        :param remote_dir: Remote directory path
        :param handler: Callback handler for completion
        """
        value = values.FtpDirectoryValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            remote_dir=remote_dir
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def rename(self, from_path: str, to_path: str, handler=None):
        """
        Rename a file or directory on FTP server.
        
        :param from_path: Current path
        :param to_path: New path
        :param handler: Callback handler for completion
        """
        value = values.FtpFileValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            local_path=from_path,  # Using local_path as source
            remote_path=to_path     # Using remote_path as destination
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def create_directory(self, remote_dir: str, handler=None):
        """
        Create a directory on FTP server.
        
        :param remote_dir: Remote directory path
        :param handler: Callback handler for completion
        """
        value = values.FtpDirectoryValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            remote_dir=remote_dir
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)

    def get_file_size(self, remote_path: str, handler=None):
        """
        Get file size on FTP server.
        
        :param remote_path: Remote file path
        :param handler: Callback handler for completion
        """
        value = values.FtpFileValue(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            use_tls=self.use_tls,
            timeout=self.timeout,
            passive=self.passive,
            remote_path=remote_path
        )
        
        task = FtpTask(self).data(value).then(handler)
        self.task_execute(task)
