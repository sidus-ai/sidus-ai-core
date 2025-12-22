# FTP Management Plugin Sample

This sample demonstrates the comprehensive FTP Management plugin for the SidusAI framework. The plugin provides full FTP functionality including file uploads, downloads, directory operations, and file management.

## Features Demonstrated

This sample showcases all features of the FTP plugin:

1. **Single File Upload** - Upload individual files to FTP server
2. **Directory Listing** - List contents of remote directories
3. **File Download** - Download files from FTP server
4. **Multiple File Upload** - Upload multiple files sequentially
5. **Create Directory** - Create directories on FTP server
6. **Directory Upload (Recursive)** - Upload entire directory structures
7. **Rename File** - Rename files and directories on FTP server
8. **Get File Size** - Retrieve file size information
9. **Directory Download (Recursive)** - Download entire directory structures
10. **Delete Operations** - Delete files and directories
11. **Error Handling** - Proper error handling and reporting

## Prerequisites

### FTP Server Setup

You need access to an FTP server for testing. Options include:

#### Option 1: Local FTP Server (Recommended for Testing)

**Windows:**
- Install [FileZilla Server](https://filezilla-project.org/download.php?type=server)
- Configure a test user with appropriate permissions
- Default port: 21

**Linux/Mac:**
- Install vsftpd: `sudo apt-get install vsftpd` (Ubuntu/Debian)
- Configure in `/etc/vsftpd.conf`
- Start service: `sudo systemctl start vsftpd`

#### Option 2: Online FTP Server

Use a free FTP hosting service or your own hosting provider.

### Python Environment

Ensure you have the SidusAI framework installed:

```bash
pip install git+https://github.com/sidus-ai/sidus-ai-core.git
```

## Configuration

The sample uses environment variables for FTP server configuration. Create a `.env` file in the sample directory or set these variables:

```bash
# FTP Server Configuration
FTP_HOST=localhost          # FTP server hostname or IP
FTP_PORT=21                 # FTP server port (default: 21)
FTP_USERNAME=testuser       # FTP username
FTP_PASSWORD=testpass       # FTP password
FTP_USE_TLS=false          # Use FTPS (FTP over TLS): true or false
```

### Example `.env` file:

```env
FTP_HOST=localhost
FTP_PORT=21
FTP_USERNAME=testuser
FTP_PASSWORD=testpass
FTP_USE_TLS=false
```

## Running the Sample

1. **Configure FTP credentials** (see Configuration section above)

2. **Run the sample:**

```bash
python main.py
```

3. **Check the output:**
   - The sample will create test files in the `test_files/` directory
   - Files will be uploaded to your FTP server
   - Downloaded files will be saved in the `downloads/` directory

## Code Examples

### Basic File Upload

```python
import sidusai.plugins.ftp as ftp

# Create FTP agent
agent = ftp.FtpAgent(
    host='localhost',
    port=21,
    username='testuser',
    password='testpass'
)

# Build agent
agent.application_build()

# Upload file
def on_complete(value):
    if value.success:
        print(f"Upload successful: {value.result}")
    else:
        print(f"Upload failed: {value.error}")

agent.upload_file(
    local_path='local_file.txt',
    remote_path='/remote_file.txt',
    handler=on_complete
)
```

### Directory Upload (Recursive)

```python
agent.upload_directory(
    local_dir='./my_project',
    remote_dir='/uploaded_project',
    recursive=True,
    handler=lambda value: print(f"Uploaded {value.result.get('total_files', 0)} files")
)
```

### List Directory Contents

```python
def on_list_complete(value):
    if value.success:
        for item in value.items:
            print(f"{item['type']}: {item['name']}")

agent.list_directory(
    remote_path='/',
    handler=on_list_complete
)
```

## Plugin Architecture

The FTP plugin follows the SidusAI framework patterns:

### Components
- **FtpClientComponent**: Manages FTP connections and operations
- **FtpResponse**: Wrapper for operation results

### Values
- **FtpValue**: Base value type for FTP operations
- **FtpFileValue**: Specialized for file operations
- **FtpDirectoryValue**: Specialized for directory operations
- **FtpListValue**: Specialized for directory listings

### Skills
- `ftp_connect_skill`: Establish connection
- `ftp_upload_file_skill`: Upload single file
- `ftp_upload_directory_skill`: Upload directory recursively
- `ftp_download_file_skill`: Download single file
- `ftp_download_directory_skill`: Download directory recursively
- `ftp_list_directory_skill`: List directory contents
- `ftp_delete_file_skill`: Delete file
- `ftp_delete_directory_skill`: Delete directory
- `ftp_rename_skill`: Rename file/directory
- `ftp_create_directory_skill`: Create directory
- `ftp_get_file_size_skill`: Get file size
- `ftp_disconnect_skill`: Close connection

## Advanced Usage

### Using the Plugin Directly

```python
import sidusai as sai
import sidusai.plugins.ftp as ftp

# Create custom agent
agent = sai.Agent('my_ftp_agent')

# Apply FTP plugin
ftp_plugin = ftp.FtpPlugin(
    host='localhost',
    port=21,
    username='testuser',
    password='testpass',
    use_tls=True  # Enable FTPS
)
ftp_plugin.apply_plugin(agent)

# Build and use agent with custom skills
agent.application_build()
```

### FTPS (FTP over TLS)

For secure connections, enable TLS:

```python
agent = ftp.FtpAgent(
    host='secure-ftp.example.com',
    port=21,
    username='user',
    password='pass',
    use_tls=True  # Enable FTPS
)
```

## Troubleshooting

### Connection Issues

**Problem:** Cannot connect to FTP server

**Solutions:**
- Verify FTP server is running
- Check firewall settings
- Ensure correct hostname/IP and port
- Verify credentials are correct

### Permission Errors

**Problem:** Permission denied errors

**Solutions:**
- Check FTP user has appropriate permissions
- Verify directory paths are correct
- Ensure write permissions for upload operations

### Passive Mode Issues

**Problem:** Data connection failures

**Solutions:**
- Try disabling passive mode:
  ```python
  agent = ftp.FtpAgent(..., passive=False)
  ```
- Check firewall allows FTP data connections
- Verify FTP server passive mode configuration

### File Transfer Errors

**Problem:** Files not transferring correctly

**Solutions:**
- Check file paths are correct
- Ensure sufficient disk space
- Verify network connectivity
- Check file permissions

## Security Best Practices

1. **Use Environment Variables**: Never hardcode credentials
2. **Enable TLS**: Use FTPS for secure connections when possible
3. **Limit Permissions**: Give FTP users minimum required permissions
4. **Use Strong Passwords**: Ensure FTP passwords are strong and unique
5. **Regular Updates**: Keep FTP server software updated

## Directory Structure

```
samples/ftp/
├── main.py              # Main sample application
├── README.md            # This file
├── test_files/          # Test files for upload (auto-created)
│   ├── sample.txt
│   ├── data.json
│   ├── config.ini
│   ├── notes.md
│   └── project/
│       ├── readme.txt
│       ├── main.py
│       └── src/
│           └── utils.py
└── downloads/           # Downloaded files (auto-created)
    ├── downloaded_sample.txt
    └── downloaded_project/
```

## Additional Resources

- [SidusAI Framework Documentation](https://github.com/sidus-ai/sidus-ai-core)
- [Python ftplib Documentation](https://docs.python.org/3/library/ftplib.html)
- [FTP Protocol Overview](https://en.wikipedia.org/wiki/File_Transfer_Protocol)


# Sample Output
```powershell
(.venv) PS E:\sidus-ai-core> python samples/ftp/main.py
================================================================================
FTP Management Plugin - Comprehensive Sample
================================================================================

FTP Server: 127.0.0.1:21
Username: testuser
Use TLS: False
Test Files Directory: E:\sidus-ai-core\samples\ftp\test_files
Download Directory: E:\sidus-ai-core\samples\ftp\downloads
================================================================================

Starting FTP operations...


================================================================================
  Example 1: Connect to FTP Server
================================================================================

[✓ SUCCESS] Connect
  Message: Connected: 220-FileZilla Server 1.12.0
220 Please visit https://filezilla-project.org/ | 230 Login successful.
  Data: {'welcome': '220-FileZilla Server 1.12.0\n220 Please visit https://filezilla-project.org/', 'login': '230 Login successful.'}


================================================================================
  Example 2: Upload Single File
================================================================================

Created test file: E:\sidus-ai-core\samples\ftp\test_files\sample.txt
[✓ SUCCESS] Upload File
  Message: 226 Operation successful
  Data: {'size': 102, 'remote_path': '/sample.txt'}


================================================================================
  Example 3: List Directory Contents
================================================================================

[✓ SUCCESS] List Directory
  Message: Listed 6 items

Directory contents (6 items):
  [FILE] config.ini
        Size: 37 bytes
  [FILE] empty.txt
        Size: 0 bytes
  [FILE] notes.md
        Size: 90 bytes
  [FILE] renamed_sample.txt
        Size: 102 bytes
  [FILE] sample.txt
        Size: 102 bytes
  [DIR ] uploaded_project


================================================================================
  Example 4: Download File
================================================================================

[✓ SUCCESS] Download File
  Message: 226 Operation successful
  Data: {'size': 102, 'local_path': 'E:\\sidus-ai-core\\samples\\ftp\\downloads\\downloaded_sample.txt'}

File downloaded to: E:\sidus-ai-core\samples\ftp\downloads\downloaded_sample.txt
File contents:
Hello from SidusAI FTP Plugin!
This is a test file for FTP upload.
Created at: 2025-12-06 19:02:08



================================================================================
  Example 5: Upload Multiple Files
================================================================================

Created: data.json
Created: config.ini
Created: notes.md

[✓ SUCCESS] Upload 1/3: data.json
  Message: 226 Operation successful

[✓ SUCCESS] Upload 2/3: config.ini
  Message: 226 Operation successful

[✓ SUCCESS] Upload 3/3: notes.md
  Message: 226 Operation successful


================================================================================
  Example 6: Create Remote Directory
================================================================================

[✓ SUCCESS] Create Directory
  Message: /test_folder
  Data: {'path': '/test_folder'}


================================================================================
  Example 7: Get File Size
================================================================================

[✓ SUCCESS] Get File Size
  Message: Size: 102 bytes
  Data: {'size': 102, 'path': '/sample.txt'}


================================================================================
  Example 8: Rename File
================================================================================

[✓ SUCCESS] Rename File
  Message: 250 File or directory renamed successfully.
  Data: {'from': '/sample.txt', 'to': '/renamed_sample.txt'}


================================================================================
  Example 9: Upload Directory (Recursive)
================================================================================

Created directory structure in: E:\sidus-ai-core\samples\ftp\test_files\project

Create directory permission error: 550 File or directory already exists
Create directory permission error: 550 File or directory already exists
[✓ SUCCESS] Upload Directory
  Message: Uploaded 3 files, created 0 directories
  Data: {'uploaded_files': ['/uploaded_project/main.py', '/uploaded_project/readme.txt', '/uploaded_project/src/utils.py'], 'created_directories': [], 'total_files': 3, 'total_directories': 0}


================================================================================
  Example 10: Delete Operations
================================================================================

[✓ SUCCESS] Delete File
  Message: 250 File deleted successfully.
  Data: {'path': '/data.json'}

[✓ SUCCESS] Delete Directory
  Message: 250 Directory deleted successfully.
  Data: {'path': '/test_folder'}


================================================================================
  Example 11: Error Handling
================================================================================

Attempting to download non-existent file...
Download permission error: 550 No such file or directory
[✗ FAILED] Download Non-Existent File
  Message: 550 No such file or directory

✓ Error was properly caught and handled!


================================================================================
  Example 12: Disconnect from FTP Server
================================================================================

[✓ SUCCESS] Disconnect
  Message: Disconnected successfully


================================================================================
  All Examples Completed!
================================================================================

✓ Check the 'downloads' directory for downloaded files.
✓ Check your FTP server for uploaded files and directories.

================================================================================
Sample execution finished
================================================================================
```

## FTP Log

| Date/Time | Info | Type | Message |
| :--- | :--- | :--- | :--- |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 | Response | 220-FileZilla Server 1.12.0 / 220 Please visit [https://filezilla-project.org/](https://filezilla-project.org/) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 | Command | **USER** testuser |
| **12/6/2025 7:01:15 PM** | File-based Authenticator, FTP Session: 57 | Status | Invoking get\_auth\_data |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 | Response | 331 Please, specify the password. |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 | Command | **PASS** \*\*\*\* |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 | Response | **230 Login successful.** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **TYPE I** / **PASV** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | 200 Type set to I / 227 Entering Passive Mode (127,0,0,1,228,213) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /sample.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** (Data transfer) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **TYPE A** / **PASV** / **LIST** / |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** (Directory listing) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **RETR** /sample.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** (Data transfer) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /data.json |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /config.ini |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /notes.md |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **MKD** /test\_folder |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **257** "/test\_folder" **created successfully.** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **SIZE** /sample.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **213 102** (File size reported) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **RNFR** /sample.txt / **RNTO** /renamed\_sample.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **250 File or directory renamed successfully.** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **MKD** /uploaded\_project / **MKD** /uploaded\_project/src |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **550 File or directory already exists** (Both commands) |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /uploaded\_project/main.py |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /uploaded\_project/readme.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **STOR** /uploaded\_project/src/utils.py |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **226 Operation successful** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **DELE** /data.json |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **250 File deleted successfully.** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **RMD** /test\_folder |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **250 Directory deleted successfully.** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **RETR** /this\_file\_does\_not\_exist.txt |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **550 No such file or directory** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Command | **QUIT** |
| **12/6/2025 7:01:15 PM** | FTP Session 57 127.0.0.1 testuser | Response | **221 Goodbye.** |
| **12/6/2025 7:01:15 PM** | FTP Server | Status | Session 57 **ended gracefully.** |

---