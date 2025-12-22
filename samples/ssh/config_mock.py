"""
Configuration for Mock SSH Server Testing

Use this configuration to test the SSH plugin with the local mock server.
"""

# Mock SSH Server Configuration (runs locally)
SSH_HOST = '127.0.0.1'  # localhost
SSH_PORT = 2222         # Mock server port
SSH_USERNAME = 'testuser'
SSH_PASSWORD = 'testpass'

# Authentication Method: Password (for mock server)
SSH_KEY_FILENAME = None

# Connection Settings
SSH_TIMEOUT = 10
LOOK_FOR_KEYS = False  # Don't search for keys when using mock server

# Test Settings
REMOTE_TEST_DIR = '/tmp/sidusai_ssh_test'
LOCAL_TEST_DIR = './test_files'
