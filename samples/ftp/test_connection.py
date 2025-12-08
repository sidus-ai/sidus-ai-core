"""
Simple FTP connection test to diagnose issues
"""
import os
import ftplib
import sidusai.plugins.ftp as ftp

# Configuration
FTP_HOST = os.environ.get('FTP_HOST', '127.0.0.1')
FTP_PORT = int(os.environ.get('FTP_PORT', '21'))
FTP_USERNAME = os.environ.get('FTP_USERNAME', 'testuser')
FTP_PASSWORD = os.environ.get('FTP_PASSWORD', 'testpass')
FTP_USE_TLS = os.environ.get('FTP_USE_TLS', 'false').lower() == 'true'

print("=" * 80)
print("FTP Connection Diagnostic Test")
print("=" * 80)
print(f"\nConfiguration:")
print(f"  Host: {FTP_HOST}")
print(f"  Port: {FTP_PORT}")
print(f"  Username: {FTP_USERNAME}")
print(f"  Use TLS: {FTP_USE_TLS}")
print()

# Test 1: Direct ftplib connection
print("Test 1: Direct ftplib connection")
print("-" * 80)
try:
    if FTP_USE_TLS:
        ftp_conn = ftplib.FTP_TLS(timeout=10)
    else:
        ftp_conn = ftplib.FTP(timeout=10)
    
    print(f"Connecting to {FTP_HOST}:{FTP_PORT}...")
    welcome = ftp_conn.connect(FTP_HOST, FTP_PORT)
    print(f"✓ Connected: {welcome}")
    
    print(f"Logging in as {FTP_USERNAME}...")
    login_msg = ftp_conn.login(FTP_USERNAME, FTP_PASSWORD)
    print(f"✓ Logged in: {login_msg}")
    
    if FTP_USE_TLS:
        ftp_conn.prot_p()
        print("✓ Secure data connection established")
    
    print("Listing root directory...")
    files = []
    ftp_conn.dir(files.append)
    print(f"✓ Found {len(files)} items")
    for f in files[:5]:  # Show first 5
        print(f"  {f}")
    
    ftp_conn.quit()
    print("✓ Disconnected\n")
    print("✅ Direct ftplib connection: SUCCESS\n")
    
except Exception as e:
    print(f"❌ Direct ftplib connection FAILED: {e}\n")
    import traceback
    traceback.print_exc()

# Test 2: FtpClientComponent
print("\nTest 2: FtpClientComponent")
print("-" * 80)
try:
    from sidusai.plugins.ftp.components import FtpClientComponent
    
    client = FtpClientComponent(
        host=FTP_HOST,
        port=FTP_PORT,
        username=FTP_USERNAME,
        password=FTP_PASSWORD,
        use_tls=FTP_USE_TLS,
        timeout=10
    )
    
    print("Connecting...")
    response = client.connect()
    print(f"Response: {response}")
    print(f"Success: {response.success}")
    print(f"Message: {response.message}")
    
    if response.success:
        print("✓ Connected successfully")
        
        print("\nListing directory...")
        list_response = client.list_directory('/')
        print(f"List Response: {list_response}")
        print(f"Success: {list_response.success}")
        
        if list_response.success and list_response.data:
            items = list_response.data.get('items', [])
            print(f"✓ Found {len(items)} items")
            for item in items[:5]:
                print(f"  {item}")
        
        print("\nDisconnecting...")
        client.disconnect()
        print("✓ Disconnected")
        print("\n✅ FtpClientComponent: SUCCESS\n")
    else:
        print(f"❌ FtpClientComponent connection FAILED: {response.message}\n")
        
except Exception as e:
    print(f"❌ FtpClientComponent FAILED: {e}\n")
    import traceback
    traceback.print_exc()

# Test 3: FtpAgent with synchronous wait
print("\nTest 3: FtpAgent (synchronous test)")
print("-" * 80)
try:
    import time
    
    agent = ftp.FtpAgent(
        host=FTP_HOST,
        port=FTP_PORT,
        username=FTP_USERNAME,
        password=FTP_PASSWORD,
        use_tls=FTP_USE_TLS
    )
    
    print("Building agent...")
    agent.application_build()
    print("✓ Agent built")
    
    result_holder = {'completed': False, 'value': None}
    
    def on_list_complete(value):
        result_holder['completed'] = True
        result_holder['value'] = value
        print(f"\n[CALLBACK] List completed!")
        print(f"[CALLBACK] Success: {value.success}")
        print(f"[CALLBACK] Error: {value.error}")
        if value.success and value.items:
            print(f"[CALLBACK] Found {len(value.items)} items")
    
    print("\nExecuting list_directory task...")
    agent.list_directory(
        remote_path='/',
        handler=on_list_complete
    )
    
    print("Waiting for task completion...")
    max_wait = 10
    waited = 0
    while not result_holder['completed'] and waited < max_wait:
        time.sleep(0.5)
        waited += 0.5
        print(f"  Waited {waited}s...")
    
    if result_holder['completed']:
        print("\n✅ FtpAgent: SUCCESS")
        print(f"Final result: {result_holder['value']}")
    else:
        print(f"\n❌ FtpAgent: TIMEOUT (task didn't complete in {max_wait}s)")
        print("This suggests the agent's task execution might not be working properly")
        
except Exception as e:
    print(f"❌ FtpAgent FAILED: {e}\n")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("Diagnostic Test Complete")
print("=" * 80)
