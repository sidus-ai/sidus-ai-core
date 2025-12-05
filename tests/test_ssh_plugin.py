"""
Unit Tests for SSH Plugin using Mocks

This test suite verifies all SSH plugin functionality using mocked connections,
allowing testing without a real SSH server.
"""

import unittest
from unittest.mock import Mock, MagicMock, patch, call
import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import sidusai as sai
import sidusai.plugins.ssh as ssh
from sidusai.plugins.ssh.components import (
    SSHConnectionComponent, SSHConnectionConfig, SSHOperationResult,
    FileInfo, SystemInfo
)
from sidusai.plugins.ssh.types import SSHCommandValue, SSHFileValue, SSHSystemInfoValue


class TestSSHComponents(unittest.TestCase):
    """Test SSH component functionality with mocks."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = SSHConnectionConfig(
            host='test.example.com',
            username='testuser',
            password='testpass'
        )
        self.ssh_component = SSHConnectionComponent(self.config)
    
    @patch('paramiko.SSHClient')
    def test_connection(self, mock_ssh_client):
        """Test SSH connection establishment."""
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        
        result = self.ssh_component.connect()
        
        self.assertTrue(result.success)
        self.assertIn('Connected', result.data)
        mock_client.connect.assert_called_once()
    
    @patch('paramiko.SSHClient')
    def test_execute_command(self, mock_ssh_client):
        """Test command execution."""
        # Setup mocks
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        
        mock_stdout = MagicMock()
        mock_stdout.channel.recv_exit_status.return_value = 0
        mock_stdout.read.return_value = b'test output\n'
        
        mock_stderr = MagicMock()
        mock_stderr.read.return_value = b''
        
        mock_client.exec_command.return_value = (None, mock_stdout, mock_stderr)
        
        # Connect and execute
        self.ssh_component._client = mock_client
        self.ssh_component._connected = True
        
        result = self.ssh_component.execute_command('ls -la')
        
        self.assertTrue(result.success)
        self.assertEqual(result.data, 'test output\n')
        self.assertEqual(result.exit_code, 0)
    
    @patch('paramiko.SSHClient')
    def test_check_command_exists(self, mock_ssh_client):
        """Test check command exists."""
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        
        mock_stdout = MagicMock()
        mock_stdout.channel.recv_exit_status.return_value = 0
        mock_stdout.read.return_value = b'/usr/bin/python3\n'
        
        mock_stderr = MagicMock()
        mock_stderr.read.return_value = b''
        
        mock_client.exec_command.return_value = (None, mock_stdout, mock_stderr)
        
        self.ssh_component._client = mock_client
        self.ssh_component._connected = True
        
        result = self.ssh_component.check_command_exists('python3')
        
        self.assertTrue(result.success)
        self.assertTrue(result.data['exists'])
        self.assertEqual(result.data['path'], '/usr/bin/python3')
    
    @patch('paramiko.SSHClient')
    def test_check_file_exists(self, mock_ssh_client):
        """Test check file exists."""
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        
        mock_stdout = MagicMock()
        mock_stdout.channel.recv_exit_status.return_value = 0
        mock_stdout.read.return_value = b'exists\n'
        
        mock_stderr = MagicMock()
        mock_stderr.read.return_value = b''
        
        mock_client.exec_command.return_value = (None, mock_stdout, mock_stderr)
        
        self.ssh_component._client = mock_client
        self.ssh_component._connected = True
        
        result = self.ssh_component.check_file_exists('/etc/hosts')
        
        self.assertTrue(result.success)
        self.assertTrue(result.data['exists'])
    
    @patch('paramiko.SSHClient')
    def test_read_write_file(self, mock_ssh_client):
        """Test file read/write operations."""
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        
        mock_sftp = MagicMock()
        mock_file = MagicMock()
        mock_file.read.return_value = b'test content'
        mock_sftp.file.return_value.__enter__.return_value = mock_file
        
        mock_client.open_sftp.return_value = mock_sftp
        
        self.ssh_component._client = mock_client
        self.ssh_component._connected = True
        
        # Test write
        write_result = self.ssh_component.write_file_content('/test/file.txt', 'test content')
        self.assertTrue(write_result.success)
        
        # Re-setup for read
        self.ssh_component._sftp = mock_sftp
        
        # Test read
        read_result = self.ssh_component.read_file_content('/test/file.txt')
        self.assertTrue(read_result.success)
        self.assertEqual(read_result.data, 'test content')


class TestSSHSkills(unittest.TestCase):
    """Test SSH skills functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_client = MagicMock(spec=SSHConnectionComponent)
    
    def test_execute_command_skill(self):
        """Test execute command skill."""
        from sidusai.plugins.ssh.skills import execute_command_skill
        
        # Setup mock
        self.mock_client.execute_command.return_value = SSHOperationResult(
            success=True,
            data='command output',
            exit_code=0
        )
        
        # Execute skill
        value = SSHCommandValue(command='ls -la')
        result_value = execute_command_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.assertEqual(result_value.get_output(), 'command output')
        self.mock_client.execute_command.assert_called_once_with('ls -la')
    
    def test_read_file_skill(self):
        """Test read file content skill."""
        from sidusai.plugins.ssh.skills import read_file_content_skill
        
        # Setup mock
        self.mock_client.read_file_content.return_value = SSHOperationResult(
            success=True,
            data='file content here'
        )
        
        # Execute skill
        value = SSHFileValue(path='/test/file.txt')
        result_value = read_file_content_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.assertEqual(result_value.content, 'file content here')
    
    def test_write_file_skill(self):
        """Test write file content skill."""
        from sidusai.plugins.ssh.skills import write_file_content_skill
        
        # Setup mock
        self.mock_client.write_file_content.return_value = SSHOperationResult(
            success=True,
            data='Written to /test/file.txt'
        )
        
        # Execute skill
        value = SSHFileValue(path='/test/file.txt')
        value.set_content('new content')
        result_value = write_file_content_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.mock_client.write_file_content.assert_called_once()
    
    def test_upload_file_skill(self):
        """Test upload file skill."""
        from sidusai.plugins.ssh.skills import upload_file_skill
        
        # Setup mock
        self.mock_client.upload_file.return_value = SSHOperationResult(
            success=True,
            data='File uploaded'
        )
        
        # Execute skill
        value = SSHFileValue(path='/remote/file.txt')
        value.metadata['local_path'] = '/local/file.txt'
        result_value = upload_file_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.mock_client.upload_file.assert_called_once_with('/local/file.txt', '/remote/file.txt')
    
    def test_download_file_skill(self):
        """Test download file skill."""
        from sidusai.plugins.ssh.skills import download_file_skill
        
        # Setup mock
        self.mock_client.download_file.return_value = SSHOperationResult(
            success=True,
            data='File downloaded'
        )
        
        # Execute skill
        value = SSHFileValue(path='/remote/file.txt')
        value.metadata['local_path'] = '/local/file.txt'
        result_value = download_file_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.mock_client.download_file.assert_called_once_with('/remote/file.txt', '/local/file.txt')
    
    def test_create_directory_skill(self):
        """Test create directory skill."""
        from sidusai.plugins.ssh.skills import create_directory_skill
        
        # Setup mock
        self.mock_client.create_directory.return_value = SSHOperationResult(
            success=True,
            data='Directory created'
        )
        
        # Execute skill
        value = SSHFileValue(path='/test/newdir')
        result_value = create_directory_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.mock_client.create_directory.assert_called_once()
    
    def test_delete_file_skill(self):
        """Test delete file skill."""
        from sidusai.plugins.ssh.skills import delete_file_skill
        
        # Setup mock
        self.mock_client.delete_file.return_value = SSHOperationResult(
            success=True,
            data='File deleted'
        )
        
        # Execute skill
        value = SSHFileValue(path='/test/file.txt')
        result_value = delete_file_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
    
    def test_move_rename_skill(self):
        """Test move/rename skill."""
        from sidusai.plugins.ssh.skills import move_rename_skill
        
        # Setup mock
        self.mock_client.move_rename.return_value = SSHOperationResult(
            success=True,
            data='File moved'
        )
        
        # Execute skill
        value = SSHFileValue(path='/old/path.txt')
        value.metadata['new_path'] = '/new/path.txt'
        result_value = move_rename_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.assertEqual(result_value.path, '/new/path.txt')
    
    def test_list_directory_skill(self):
        """Test list directory skill."""
        from sidusai.plugins.ssh.skills import list_directory_skill
        
        # Setup mock
        file1 = FileInfo('file1.txt', '/tmp/file1.txt', False, 1024)
        file2 = FileInfo('dir1', '/tmp/dir1', True, 4096)
        
        self.mock_client.list_directory.return_value = SSHOperationResult(
            success=True,
            data=[file1, file2]
        )
        
        # Execute skill
        value = SSHFileValue(path='/tmp')
        result_value = list_directory_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.assertEqual(len(result_value.file_list), 2)
    
    def test_get_system_info_skill(self):
        """Test get system info skill."""
        from sidusai.plugins.ssh.skills import get_system_info_skill
        
        # Setup mock
        sys_info = SystemInfo(
            hostname='testserver',
            os_type='Linux',
            kernel='5.15.0',
            architecture='x86_64'
        )
        
        self.mock_client.get_system_info.return_value = SSHOperationResult(
            success=True,
            data=sys_info
        )
        
        # Execute skill
        value = SSHSystemInfoValue()
        result_value = get_system_info_skill(value, self.mock_client)
        
        self.assertTrue(result_value.is_success())
        self.assertEqual(result_value.system_info.hostname, 'testserver')


class TestSSHPlugin(unittest.TestCase):
    """Test SSH plugin integration."""
    
    def test_plugin_creation(self):
        """Test SSH plugin can be created."""
        plugin = ssh.SSHPlugin(
            host='test.example.com',
            username='testuser',
            password='testpass'
        )
        
        self.assertIsNotNone(plugin)
        self.assertEqual(plugin.config.host, 'test.example.com')
        self.assertEqual(plugin.config.username, 'testuser')
    
    def test_plugin_apply(self):
        """Test plugin can be applied to agent."""
        plugin = ssh.SSHPlugin(
            host='test.example.com',
            username='testuser',
            password='testpass'
        )
        
        agent = sai.Agent('test_agent')
        plugin.apply_plugin(agent)
        
        # Verify skills were registered
        skill_names = [
            'check_command_exists', 'check_file_exists', 'create_directory',
            'delete_file', 'download_file', 'execute_command', 'execute_script',
            'get_system_info', 'list_directory', 'move_rename',
            'read_file_content', 'upload_file', 'write_file_content'
        ]
        
        for skill_name in skill_names:
            self.assertIn(skill_name, agent.ctx.skills)


class TestValueTypes(unittest.TestCase):
    """Test SSH value types."""
    
    def test_ssh_command_value(self):
        """Test SSHCommandValue."""
        value = SSHCommandValue(command='test command')
        result = SSHOperationResult(success=True, data='output', exit_code=0)
        value.add_result('execute_command', result)
        
        self.assertTrue(value.is_success())
        self.assertEqual(value.get_output(), 'output')
        self.assertEqual(value.get_exit_code(), 0)
    
    def test_ssh_file_value(self):
        """Test SSHFileValue."""
        value = SSHFileValue(path='/test/file.txt')
        value.set_content('test content')
        
        self.assertEqual(value.path, '/test/file.txt')
        self.assertEqual(value.content, 'test content')
    
    def test_ssh_system_info_value(self):
        """Test SSHSystemInfoValue."""
        sys_info = SystemInfo(hostname='testhost', os_type='Linux')
        result = SSHOperationResult(success=True, data=sys_info)
        value = SSHSystemInfoValue(result=result)
        
        self.assertTrue(value.is_success())
        self.assertEqual(value.system_info.hostname, 'testhost')
        
        info_dict = value.get_info_dict()
        self.assertEqual(info_dict['hostname'], 'testhost')


def run_tests():
    """Run all tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSSHComponents))
    suite.addTests(loader.loadTestsFromTestCase(TestSSHSkills))
    suite.addTests(loader.loadTestsFromTestCase(TestSSHPlugin))
    suite.addTests(loader.loadTestsFromTestCase(TestValueTypes))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print('\n' + '=' * 70)
    print('TEST SUMMARY')
    print('=' * 70)
    print(f'Tests run: {result.testsRun}')
    print(f'Successes: {result.testsRun - len(result.failures) - len(result.errors)}')
    print(f'Failures: {len(result.failures)}')
    print(f'Errors: {len(result.errors)}')
    print('=' * 70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
