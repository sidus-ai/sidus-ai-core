"""
Example configuration for SSH sample.

Copy this file to config.py and fill in your SSH server details.
"""

# SSH Server Configuration
SSH_HOST = 'your-server-hostname-or-ip'  # e.g., '192.168.1.100' or 'example.com'
SSH_PORT = 22
SSH_USERNAME = 'your-username'

# Authentication Method 1: Password (less secure, not recommended for production)
SSH_PASSWORD = 'your-password'

# Authentication Method 2: SSH Key (recommended)
# Set to None if using password authentication
SSH_KEY_FILENAME = None  # e.g., '/home/user/.ssh/id_rsa' or 'C:\\Users\\user\\.ssh\\id_rsa'

# Connection Settings
SSH_TIMEOUT = 10  # Connection timeout in seconds
LOOK_FOR_KEYS = True  # Whether to search for SSH keys automatically

# Test Settings
REMOTE_TEST_DIR = '/tmp/sidusai_ssh_test'  # Directory for testing (will be created/deleted)
LOCAL_TEST_DIR = './test_files'  # Local directory for test files
