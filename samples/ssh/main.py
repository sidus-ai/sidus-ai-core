"""
Comprehensive SSH Plugin Sample for SidusAI Framework

This sample demonstrates all features of the SSH plugin including:
- Command execution
- File operations (upload, download, read, write, delete)
- Directory operations (create, list)
- System information retrieval
- Script execution
- Move/rename operations
- Conditional checks (file/command existence)

Prerequisites:
1. Install paramiko: pip install paramiko
2. Copy config.example.py to config.py and configure your SSH server details
3. Ensure you have SSH access to the target server
"""

import os
import sidusai as sai
import sidusai.plugins.ssh as ssh

# Import configuration
try:
    import config
except ImportError:
    print("Error: config.py not found!")
    print("Please copy config.example.py to config.py and configure your SSH server details.")
    exit(1)


# Global flag to track operation status
operation_results = []


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def handle_result(value: sai.AgentValue, operation_name: str):
    """Handle and display operation results."""
    global operation_results
    
    if isinstance(value, (ssh.SSHCommandValue, ssh.SSHFileValue, ssh.SSHSystemInfoValue)):
        result = value.result
        operation_results.append({
            'operation': operation_name,
            'success': result.success if result else False
        })
        
        print(f"\n[{operation_name}]")
        if result and result.success:
            print(f"✓ Success: {result.data}")
        else:
            print(f"✗ Error: {result.error if result else 'No result'}")
    else:
        print(f"\n[{operation_name}]")
        print(f"Received value: {value}")


# Command Execution Examples
def demo_command_execution(agent: ssh.SSHAgent):
    """Demonstrate command execution capabilities."""
    print_section("1. COMMAND EXECUTION")
    
    # Simple command
    print("\n1.1 Execute simple command (whoami):")
    agent.execute_command(
        command='whoami',
        handler=lambda v: handle_result(v, 'whoami')
    )
    
    # Command with output
    print("\n1.2 Execute command with output (pwd):")
    agent.execute_command(
        command='pwd',
        handler=lambda v: handle_result(v, 'pwd')
    )
    
    # Complex command
    print("\n1.3 Execute complex command (list processes):")
    agent.execute_command(
        command='ps aux | head -10',
        handler=lambda v: handle_result(v, 'ps aux')
    )


def demo_conditional_checks(agent: ssh.SSHAgent):
    """Demonstrate conditional checks."""
    print_section("2. CONDITIONAL CHECKS")
    
    # Check if command exists
    print("\n2.1 Check if 'python3' command exists:")
    value = ssh.SSHCommandValue(command='python3')
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, 'check_command_exists: python3')
    )
    agent.task_execute(task)
    
    # Check if file exists
    print("\n2.2 Check if '/etc/hosts' file exists:")
    value = ssh.SSHFileValue(path='/etc/hosts')
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, 'check_file_exists: /etc/hosts')
    )
    agent.task_execute(task)


def demo_directory_operations(agent: ssh.SSHAgent):
    """Demonstrate directory operations."""
    print_section("3. DIRECTORY OPERATIONS")
    
    test_dir = config.REMOTE_TEST_DIR
    
    # Create directory
    print(f"\n3.1 Create test directory: {test_dir}")
    value = ssh.SSHFileValue(path=test_dir)
    value.metadata['parents'] = True
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, f'create_directory: {test_dir}')
    )
    agent.task_execute(task)
    
    # List directory
    print(f"\n3.2 List contents of /tmp:")
    value = ssh.SSHFileValue(path='/tmp')
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, 'list_directory: /tmp')
    )
    agent.task_execute(task)


def demo_file_operations(agent: ssh.SSHAgent):
    """Demonstrate file operations."""
    print_section("4. FILE OPERATIONS")
    
    test_dir = config.REMOTE_TEST_DIR
    remote_file = f"{test_dir}/test_file.txt"
    
    # Write file
    print(f"\n4.1 Write content to remote file: {remote_file}")
    content = "Hello from SidusAI SSH Plugin!\nThis is a test file.\nLine 3 of the test."
    value = ssh.SSHFileValue(path=remote_file)
    value.set_content(content)
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, f'write_file: {remote_file}')
    )
    agent.task_execute(task)
    
    # Read file
    print(f"\n4.2 Read content from remote file: {remote_file}")
    value = ssh.SSHFileValue(path=remote_file)
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, f'read_file: {remote_file}')
    )
    agent.task_execute(task)
    
    # Upload file (create local file first)
    print("\n4.3 Upload local file to remote server:")
    local_dir = config.LOCAL_TEST_DIR
    os.makedirs(local_dir, exist_ok=True)
    local_file = os.path.join(local_dir, 'upload_test.txt')
    
    with open(local_file, 'w') as f:
        f.write("This file was uploaded from local machine!")
    
    remote_upload = f"{test_dir}/uploaded_file.txt"
    agent.upload_file(
        local_path=local_file,
        remote_path=remote_upload,
        handler=lambda v: handle_result(v, f'upload_file: {remote_upload}')
    )
    
    # Download file
    print("\n4.4 Download file from remote server:")
    local_download = os.path.join(local_dir, 'downloaded_file.txt')
    agent.download_file(
        remote_path=remote_file,
        local_path=local_download,
        handler=lambda v: handle_result(v, f'download_file: {remote_file}')
    )


def demo_move_rename(agent: ssh.SSHAgent):
    """Demonstrate move/rename operations."""
    print_section("5. MOVE/RENAME OPERATIONS")
    
    test_dir = config.REMOTE_TEST_DIR
    old_path = f"{test_dir}/test_file.txt"
    new_path = f"{test_dir}/renamed_file.txt"
    
    print(f"\n5.1 Rename file: {old_path} -> {new_path}")
    value = ssh.SSHFileValue(path=old_path)
    value.metadata['new_path'] = new_path
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, f'move_rename: {old_path} -> {new_path}')
    )
    agent.task_execute(task)


def demo_script_execution(agent: ssh.SSHAgent):
    """Demonstrate script execution."""
    print_section("6. SCRIPT EXECUTION")
    
    print("\n6.1 Execute bash script:")
    script = """#!/bin/bash
echo "Script execution test"
echo "Current user: $(whoami)"
echo "Current directory: $(pwd)"
echo "Date: $(date)"
ls -la /tmp | head -5
"""
    
    agent.execute_script(
        script_content=script,
        interpreter='/bin/bash',
        handler=lambda v: handle_result(v, 'execute_script: system_info')
    )


def demo_system_info(agent: ssh.SSHAgent):
    """Demonstrate system information retrieval."""
    print_section("7. SYSTEM INFORMATION")
    
    print("\n7.1 Get system information:")
    
    def handle_system_info(value: ssh.SSHSystemInfoValue):
        handle_result(value, 'get_system_info')
        if value.system_info:
            info = value.system_info
            print("\nSystem Details:")
            print(f"  Hostname: {info.hostname}")
            print(f"  OS Type: {info.os_type}")
            print(f"  Kernel: {info.kernel}")
            print(f"  Architecture: {info.architecture}")
            print(f"  Uptime: {info.uptime}")
            if info.memory:
                print(f"  Memory: {info.memory}")
    
    agent.get_system_info(handler=handle_system_info)


def demo_cleanup(agent: ssh.SSHAgent):
    """Clean up test files and directories."""
    print_section("8. CLEANUP")
    
    test_dir = config.REMOTE_TEST_DIR
    
    print(f"\n8.1 Delete test directory: {test_dir}")
    value = ssh.SSHFileValue(path=test_dir)
    value.metadata['recursive'] = True
    task = sai.CompletedAgentTask(agent).data(value).then(
        lambda v: handle_result(v, f'delete_directory: {test_dir}')
    )
    agent.task_execute(task)
    
    # Clean up local test files
    local_dir = config.LOCAL_TEST_DIR
    if os.path.exists(local_dir):
        import shutil
        shutil.rmtree(local_dir)
        print(f"✓ Cleaned up local test directory: {local_dir}")


def print_summary():
    """Print summary of all operations."""
    print_section("OPERATION SUMMARY")
    
    total = len(operation_results)
    successful = sum(1 for r in operation_results if r['success'])
    failed = total - successful
    
    print(f"\nTotal Operations: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    
    if failed > 0:
        print("\nFailed Operations:")
        for r in operation_results:
            if not r['success']:
                print(f"  ✗ {r['operation']}")


def main():
    """Main function to run all demonstrations."""
    print("=" * 70)
    print("  SidusAI SSH Plugin - Comprehensive Feature Demonstration")
    print("=" * 70)
    print(f"\nConnecting to: {config.SSH_HOST}:{config.SSH_PORT}")
    print(f"Username: {config.SSH_USERNAME}")
    print(f"Authentication: {'Key' if config.SSH_KEY_FILENAME else 'Password'}")
    
    # Create and configure SSH agent
    agent = ssh.SSHAgent(
        host=config.SSH_HOST,
        port=config.SSH_PORT,
        username=config.SSH_USERNAME,
        password=config.SSH_PASSWORD,
        key_filename=config.SSH_KEY_FILENAME,
        timeout=config.SSH_TIMEOUT,
        look_for_keys=config.LOOK_FOR_KEYS
    )
    
    # Build the application
    agent.application_build()
    
    try:
        # Run all demonstrations
        demo_command_execution(agent)
        demo_conditional_checks(agent)
        demo_directory_operations(agent)
        demo_file_operations(agent)
        demo_move_rename(agent)
        demo_script_execution(agent)
        demo_system_info(agent)
        demo_cleanup(agent)
        
        # Print summary
        print_summary()
        
    except Exception as e:
        print(f"\n✗ Error during execution: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup connections
        agent.cleanup()
        print("\n✓ SSH connections closed.")


if __name__ == '__main__':
    main()
