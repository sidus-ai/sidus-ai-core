# SSH Plugin Sample for SidusAI

This sample demonstrates the comprehensive capabilities of the SSH plugin for the SidusAI framework.

## Overview

The SSH plugin enables SidusAI agents to connect to remote servers via SSH and perform various operations including:

- ✅ **Command Execution** - Execute shell commands on remote servers
- ✅ **File Operations** - Upload, download, read, write, and delete files
- ✅ **Directory Management** - Create, list, and navigate directories
- ✅ **System Information** - Retrieve server information (OS, kernel, memory, etc.)
- ✅ **Script Execution** - Run bash/shell scripts remotely
- ✅ **Conditional Checks** - Check command/file existence before operations
- ✅ **Move/Rename** - Rename or move files and directories

## Features Demonstrated

This sample showcases all 13 SSH operations:

1. `check_command_exists` - Verify if a command is available
2. `check_file_exists` - Check if a file or directory exists
3. `create_directory` - Create directories (with parent support)
4. `delete_file` - Delete files or directories (with recursive option)
5. `download_file` - Download files from remote server
6. `execute_command` - Execute shell commands
7. `execute_script` - Run scripts with custom interpreters
8. `get_system_info` - Retrieve comprehensive system information
9. `list_directory` - List directory contents with file details
10. `move_rename` - Move or rename files/directories
11. `read_file_content` - Read file contents from remote server
12. `upload_file` - Upload local files to remote server
13. `write_file_content` - Write content to remote files

## Prerequisites

### 1. Install Dependencies

```bash
pip install paramiko
```

Or install the full SidusAI framework with dependencies:

```bash
pip install -r requirements.txt
```

### 2. SSH Server Setup

You need access to an SSH server. Options include:

- **Local VM** - Set up a local virtual machine with SSH enabled
- **Cloud Instance** - Use AWS EC2, DigitalOcean Droplet, or similar
- **Docker Container** - Run an SSH container locally
- **Remote Server** - Use any server you have SSH access to

**Quick Docker SSH Server (for testing):**

```bash
docker run -d -p 2222:22 \
  -e PKEY_TEST=true \
  -e USER_NAME=testuser \
  -e USER_PASS=testpass \
  rastasheep/ubuntu-sshd:18.04
```

### 3. Configure Connection

Copy the example configuration file and update with your SSH server details:

```bash
cd samples/ssh
cp config.example.py config.py
```

Edit `config.py` and set your SSH connection parameters:

```python
SSH_HOST = 'your-server-hostname-or-ip'
SSH_PORT = 22
SSH_USERNAME = 'your-username'
SSH_PASSWORD = 'your-password'  # or use SSH_KEY_FILENAME
```

## Configuration Options

### Authentication Methods

**Method 1: Password Authentication** (simpler, less secure)
```python
SSH_PASSWORD = 'your-password'
SSH_KEY_FILENAME = None
```

**Method 2: SSH Key Authentication** (recommended, more secure)
```python
SSH_PASSWORD = None
SSH_KEY_FILENAME = '/path/to/your/private/key'  # e.g., ~/.ssh/id_rsa
```

### Connection Settings

```python
SSH_TIMEOUT = 10          # Connection timeout in seconds
LOOK_FOR_KEYS = True      # Auto-search for SSH keys
```

### Test Settings

```python
REMOTE_TEST_DIR = '/tmp/sidusai_ssh_test'  # Remote test directory
LOCAL_TEST_DIR = './test_files'             # Local test directory
```

## Running the Sample

Once configured, run the sample:

```bash
python main.py
```

## Sample Output

The sample will execute all operations and display results:

```
======================================================================
  SidusAI SSH Plugin - Comprehensive Feature Demonstration
======================================================================

Connecting to: example.com:22
Username: testuser
Authentication: Password

======================================================================
  1. COMMAND EXECUTION
======================================================================

1.1 Execute simple command (whoami):
[whoami]
✓ Success: testuser

1.2 Execute command with output (pwd):
[pwd]
✓ Success: /home/testuser

...

======================================================================
  OPERATION SUMMARY
======================================================================

Total Operations: 15
Successful: 15
Failed: 0
```

## Understanding the Code

### Basic Usage Pattern

```python
import sidusai.plugins.ssh as ssh

# Create SSH agent
agent = ssh.SSHAgent(
    host='example.com',
    username='user',
    password='pass'
)

# Build the agent
agent.application_build()

# Execute operations
agent.execute_command(
    command='ls -la',
    handler=lambda v: print(v.result.data)
)
```

### Using SSH Plugin Directly

```python
import sidusai as sai
import sidusai.plugins.ssh as ssh

# Create custom agent
agent = sai.Agent('my_agent')

# Apply SSH plugin
ssh_plugin = ssh.SSHPlugin(
    host='example.com',
    username='user',
    password='pass'
)
ssh_plugin.apply_plugin(agent)

# Register custom tasks and skills
# ... your custom implementation
```

### Task-Based Operations

```python
# Create a file operation value
value = ssh.SSHFileValue(path='/remote/path/file.txt')
value.set_content('Hello, World!')

# Create and execute task
task = ssh.SSHFileOperationTask(agent).data(value).then(
    lambda v: print(f"Result: {v.result}")
)
agent.task_execute(task)
```

## Security Best Practices

1. **Use SSH Keys** - Prefer key-based authentication over passwords
2. **Secure Credentials** - Never commit `config.py` with real credentials
3. **Limit Permissions** - Use accounts with minimal required permissions
4. **Use Firewall** - Restrict SSH access to trusted IPs
5. **Keep Keys Safe** - Protect private keys with proper file permissions (chmod 600)
6. **Rotate Credentials** - Regularly update passwords and keys

## Troubleshooting

### Connection Refused
- Verify SSH server is running: `systemctl status ssh`
- Check firewall rules allow port 22
- Verify host and port in config.py

### Authentication Failed
- Verify username and password/key are correct
- Check SSH key permissions (should be 600)
- Ensure the key format is compatible (RSA, ED25519)

### Permission Denied
- Verify user has permissions for remote operations
- Check directory permissions on remote server
- Try with `sudo` access if needed

### Module Not Found
- Install paramiko: `pip install paramiko`
- Install SidusAI: `pip install git+https://github.com/sidus-ai/sidus-ai-core.git`

### Timeout Errors
- Increase `SSH_TIMEOUT` in config.py
- Check network connectivity
- Verify server is responsive

## Advanced Examples

### Custom Skill Integration

Create custom skills that combine SSH operations:

```python
def deploy_application_skill(value, ssh_client):
    """Custom skill for deploying an application."""
    # Upload application files
    ssh_client.upload_file('app.tar.gz', '/opt/app.tar.gz')
    
    # Extract and setup
    ssh_client.execute_command('cd /opt && tar -xzf app.tar.gz')
    ssh_client.execute_command('systemctl restart myapp')
    
    return value
```

### Automated Server Management

```python
# Monitor and manage multiple servers
servers = [
    {'host': 'server1.com', 'user': 'admin'},
    {'host': 'server2.com', 'user': 'admin'},
]

for server in servers:
    agent = ssh.SSHAgent(**server)
    agent.application_build()
    
    # Check disk space
    agent.execute_command('df -h')
    
    # Get system load
    agent.get_system_info()
```

## Next Steps

- Integrate SSH plugin with AI models (e.g., DeepSeek) for intelligent server management
- Create custom skills for your specific use cases
- Build automated deployment pipelines
- Implement monitoring and alerting systems

## Support

For issues or questions about the SSH plugin:
- Check the [SidusAI documentation](https://github.com/sidus-ai/sidus-ai-core)
- Review existing samples and examples
- Open an issue on GitHub

## License

This sample is part of the SidusAI framework and is licensed under the Apache License 2.0.
