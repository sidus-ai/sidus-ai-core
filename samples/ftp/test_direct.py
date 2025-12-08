"""
Direct test of FTP components without agent framework
"""
import os
from sidusai.plugins.ftp.components import FtpClientComponent
from sidusai.plugins.ftp.values import FtpFileValue, FtpListValue
from sidusai.plugins.ftp import skills

# Configuration
FTP_HOST = '127.0.0.1'
FTP_PORT = 21
FTP_USERNAME = 'testuser'
FTP_PASSWORD = 'testpass'

print("=" * 80)
print("Direct FTP Component Test")
print("=" * 80)

# Test 1: Direct component usage
print("\nTest 1: FtpClientComponent Direct Usage")
print("-" * 80)

client = FtpClientComponent(
    host=FTP_HOST,
    port=FTP_PORT,
    username=FTP_USERNAME,
    password=FTP_PASSWORD,
    use_tls=False,
    timeout=10
)

print("Connecting...")
response = client.connect()
print(f"Connect Response: {response}")
print(f"  Success: {response.success}")
print(f"  Message: {response.message}")

if response.success:
    print("\n✓ Connection successful!")
    
    print("\nListing directory...")
    list_response = client.list_directory('/')
    print(f"List Response: {list_response}")
    print(f"  Success: {list_response.success}")
    
    if list_response.success and list_response.data:
        items = list_response.data.get('items', [])
        print(f"  Found {len(items)} items:")
        for item in items[:10]:
            print(f"    - {item['name']} ({item['type']})")
    
    print("\nDisconnecting...")
    client.disconnect()
    print("✓ Disconnected")
else:
    print(f"\n✗ Connection failed: {response.message}")

# Test 2: Using skills directly
print("\n\nTest 2: Using Skills Directly")
print("-" * 80)

# Create value
list_value = FtpListValue(
    host=FTP_HOST,
    port=FTP_PORT,
    username=FTP_USERNAME,
    password=FTP_PASSWORD,
    use_tls=False,
    remote_path='/'
)

# Create client
client2 = FtpClientComponent(
    host=FTP_HOST,
    port=FTP_PORT,
    username=FTP_USERNAME,
    password=FTP_PASSWORD,
    use_tls=False
)

print("Calling ftp_list_directory_skill...")
result_value = skills.ftp_list_directory_skill(list_value, client2)

print(f"Result Value:")
print(f"  Success: {result_value.success}")
print(f"  Error: {result_value.error}")
print(f"  Operation: {result_value.operation}")
print(f"  Items: {len(result_value.items) if result_value.items else 0}")

if result_value.success and result_value.items:
    print(f"\n✓ Skill executed successfully!")
    print(f"  Found {len(result_value.items)} items:")
    for item in result_value.items[:10]:
        print(f"    - {item['name']} ({item['type']})")
else:
    print(f"\n✗ Skill failed: {result_value.error}")

print("\n" + "=" * 80)
print("Direct Component Test Complete")
print("=" * 80)
