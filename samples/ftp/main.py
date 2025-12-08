import os
import time
import sidusai as sai
import sidusai.plugins.ftp as ftp

# FTP server configuration from environment variables
FTP_HOST = os.environ.get('FTP_HOST', '127.0.0.1')
FTP_PORT = int(os.environ.get('FTP_PORT', '21'))
FTP_USERNAME = os.environ.get('FTP_USERNAME', 'testuser')
FTP_PASSWORD = os.environ.get('FTP_PASSWORD', 'testpass')
FTP_USE_TLS = os.environ.get('FTP_USE_TLS', 'false').lower() == 'true'

# Sample configuration
SAMPLE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_FILES_DIR = os.path.join(SAMPLE_DIR, 'test_files')
DOWNLOAD_DIR = os.path.join(SAMPLE_DIR, 'downloads')

# Create directories if they don't exist
os.makedirs(TEST_FILES_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

print("=" * 80)
print("FTP Management Plugin - Comprehensive Sample")
print("=" * 80)
print(f"\nFTP Server: {FTP_HOST}:{FTP_PORT}")
print(f"Username: {FTP_USERNAME}")
print(f"Use TLS: {FTP_USE_TLS}")
print(f"Test Files Directory: {TEST_FILES_DIR}")
print(f"Download Directory: {DOWNLOAD_DIR}")
print("=" * 80)


def print_section(title):
    """Print a section header"""
    print(f"\n{'=' * 80}")
    print(f"  {title}")
    print(f"{'=' * 80}\n")


def print_result(operation, success, message, data=None):
    """Print operation result"""
    status = "✓ SUCCESS" if success else "✗ FAILED"
    print(f"[{status}] {operation}")
    if message:
        print(f"  Message: {message}")
    if data:
        print(f"  Data: {data}")
    print()


# Use components directly for synchronous execution
from sidusai.plugins.ftp.components import FtpClientComponent
from sidusai.plugins.ftp import skills, values

# Create FTP client
client = FtpClientComponent(
    host=FTP_HOST,
    port=FTP_PORT,
    username=FTP_USERNAME,
    password=FTP_PASSWORD,
    use_tls=FTP_USE_TLS,
    timeout=30,
    passive=True
)


# ============================================================================
# Example 1: Connect to FTP Server
# ============================================================================
def example_1_connect():
    print_section("Example 1: Connect to FTP Server")
    
    response = client.connect()
    print_result("Connect", response.success, response.message, response.data)
    return response.success


# ============================================================================
# Example 2: Upload Single File
# ============================================================================
def example_2_upload_file():
    print_section("Example 2: Upload Single File")
    
    # Create a test file
    test_file = os.path.join(TEST_FILES_DIR, 'sample.txt')
    with open(test_file, 'w') as f:
        f.write("Hello from SidusAI FTP Plugin!\n")
        f.write("This is a test file for FTP upload.\n")
        f.write(f"Created at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print(f"Created test file: {test_file}")
    
    # Upload file
    response = client.upload_file(test_file, '/sample.txt')
    print_result("Upload File", response.success, response.message, response.data)


# ============================================================================
# Example 3: List Directory Contents
# ============================================================================
def example_3_list_directory():
    print_section("Example 3: List Directory Contents")
    
    response = client.list_directory('/')
    print_result("List Directory", response.success, response.message)
    
    if response.success and response.data:
        items = response.data.get('items', [])
        print(f"Directory contents ({len(items)} items):")
        for item in items[:20]:  # Show first 20 items
            item_type = "DIR " if item['type'] == 'dir' else "FILE"
            print(f"  [{item_type}] {item['name']}")
            if item['type'] == 'file' and item.get('size'):
                print(f"        Size: {item['size']} bytes")
        print()


# ============================================================================
# Example 4: Download File
# ============================================================================
def example_4_download_file():
    print_section("Example 4: Download File")
    
    download_file = os.path.join(DOWNLOAD_DIR, 'downloaded_sample.txt')
    
    response = client.download_file('/sample.txt', download_file)
    print_result("Download File", response.success, response.message, response.data)
    
    if response.success and os.path.exists(download_file):
        print(f"File downloaded to: {download_file}")
        with open(download_file, 'r') as f:
            print("File contents:")
            print(f.read())
        print()


# ============================================================================
# Example 5: Upload Multiple Files
# ============================================================================
def example_5_upload_multiple_files():
    print_section("Example 5: Upload Multiple Files")
    
    # Create multiple test files
    files = {
        'data.json': '{"name": "FTP Plugin", "version": "1.0", "framework": "SidusAI"}',
        'config.ini': '[settings]\nhost=localhost\nport=21\n',
        'notes.md': '# FTP Plugin Notes\n\n- Easy to use\n- Comprehensive features\n- Built-in error handling\n'
    }
    
    for filename, content in files.items():
        file_path = os.path.join(TEST_FILES_DIR, filename)
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"Created: {filename}")
    
    print()
    
    # Upload each file
    for i, filename in enumerate(files.keys(), 1):
        local_path = os.path.join(TEST_FILES_DIR, filename)
        remote_path = f'/{filename}'
        
        response = client.upload_file(local_path, remote_path)
        print_result(f"Upload {i}/{len(files)}: {filename}", response.success, response.message)


# ============================================================================
# Example 6: Create Directory
# ============================================================================
def example_6_create_directory():
    print_section("Example 6: Create Remote Directory")
    
    response = client.create_directory('/test_folder')
    print_result("Create Directory", response.success, response.message, response.data)


# ============================================================================
# Example 7: Get File Size
# ============================================================================
def example_7_get_file_size():
    print_section("Example 7: Get File Size")
    
    response = client.get_file_size('/sample.txt')
    print_result("Get File Size", response.success, response.message, response.data)


# ============================================================================
# Example 8: Rename File
# ============================================================================
def example_8_rename_file():
    print_section("Example 8: Rename File")
    
    response = client.rename('/sample.txt', '/renamed_sample.txt')
    print_result("Rename File", response.success, response.message, response.data)


# ============================================================================
# Example 9: Upload Directory (Using Skill)
# ============================================================================
def example_9_upload_directory():
    print_section("Example 9: Upload Directory (Recursive)")
    
    # Create a directory structure
    subdir = os.path.join(TEST_FILES_DIR, 'project')
    os.makedirs(subdir, exist_ok=True)
    
    # Create files in subdirectory
    with open(os.path.join(subdir, 'readme.txt'), 'w') as f:
        f.write("Project README\n")
    
    with open(os.path.join(subdir, 'main.py'), 'w') as f:
        f.write("# Main application\nprint('Hello, World!')\n")
    
    # Create nested subdirectory
    nested_dir = os.path.join(subdir, 'src')
    os.makedirs(nested_dir, exist_ok=True)
    
    with open(os.path.join(nested_dir, 'utils.py'), 'w') as f:
        f.write("# Utility functions\ndef helper():\n    pass\n")
    
    print(f"Created directory structure in: {subdir}\n")
    
    # Use skill to upload directory
    dir_value = values.FtpDirectoryValue(
        host=FTP_HOST,
        port=FTP_PORT,
        username=FTP_USERNAME,
        password=FTP_PASSWORD,
        use_tls=FTP_USE_TLS,
        local_dir=subdir,
        remote_dir='/uploaded_project'
    )
    dir_value.set_recursive(True)
    
    result = skills.ftp_upload_directory_skill(dir_value, client)
    print_result("Upload Directory", result.success, 
                f"Uploaded {result.result.get('total_files', 0) if result.result else 0} files, "
                f"created {result.result.get('total_directories', 0) if result.result else 0} directories",
                result.result)


# ============================================================================
# Example 10: Delete Operations
# ============================================================================
def example_10_delete_operations():
    print_section("Example 10: Delete Operations")
    
    # Delete a file
    response = client.delete_file('/data.json')
    print_result("Delete File", response.success, response.message, response.data)
    
    # Delete a directory (must be empty)
    response = client.delete_directory('/test_folder')
    print_result("Delete Directory", response.success, response.message, response.data)


# ============================================================================
# Example 11: Error Handling
# ============================================================================
def example_11_error_handling():
    print_section("Example 11: Error Handling")
    
    print("Attempting to download non-existent file...")
    
    response = client.download_file('/this_file_does_not_exist.txt', 
                                    os.path.join(DOWNLOAD_DIR, 'nonexistent.txt'))
    print_result("Download Non-Existent File", response.success, response.message)
    
    if not response.success:
        print("✓ Error was properly caught and handled!")
        print()


# ============================================================================
# Example 12: Disconnect
# ============================================================================
def example_12_disconnect():
    print_section("Example 12: Disconnect from FTP Server")
    
    response = client.disconnect()
    print_result("Disconnect", response.success, response.message)


# ============================================================================
# Main Execution
# ============================================================================
if __name__ == '__main__':
    print("\nStarting FTP operations...\n")
    
    try:
        # Run all examples
        if example_1_connect():
            example_2_upload_file()
            example_3_list_directory()
            example_4_download_file()
            example_5_upload_multiple_files()
            example_6_create_directory()
            example_7_get_file_size()
            example_8_rename_file()
            example_9_upload_directory()
            example_10_delete_operations()
            example_11_error_handling()
            example_12_disconnect()
            
            print_section("All Examples Completed!")
            print("✓ Check the 'downloads' directory for downloaded files.")
            print("✓ Check your FTP server for uploaded files and directories.")
        else:
            print("\n✗ Failed to connect to FTP server. Please check your configuration.")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Ensure disconnection
        try:
            client.disconnect()
        except:
            pass
        
        print("\n" + "=" * 80)
        print("Sample execution finished")
        print("=" * 80)
