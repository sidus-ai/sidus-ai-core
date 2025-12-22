import os
import sys

# Ensure the parent directory is in the path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from sidusai.core.plugin import StringAgentValue
import sidusai.plugins.tonapi as tonapi

# Get API key from environment (optional - public endpoints work without it)
tonapi_api_key = os.environ.get('TONAPI_KEY')

# Example TON addresses for testing
EXAMPLE_ACCOUNT = 'EQCkR1cGmnsE45N4K0otPl5EnxnRakmGqeJUNua5fkWhales'  # TON Whales
EXAMPLE_JETTON = 'EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_sDs'  # Example jetton


def print_result(value: StringAgentValue):
    """Handler to print the result."""
    print(value.value)
    print('-' * 80)


def example_1_account_info():
    """Example 1: Get account information."""
    print("\n=== Example 1: Account Information ===\n")
    
    # Create TonApi client component directly
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    
    # Get account info
    response = client.get_account(EXAMPLE_ACCOUNT)
    
    if response.success:
        account = response.data
        print(f"Address: {account.get('address', 'N/A')}")
        print(f"Balance: {int(account.get('balance', 0)) / 1e9} TON")
        print(f"Status: {account.get('status', 'N/A')}")
        
        if 'name' in account:
            print(f"Name: {account['name']}")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_2_jetton_balances():
    """Example 2: Get jetton balances for an account."""
    print("\n=== Example 2: Jetton Balances ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.get_account_jettons(EXAMPLE_ACCOUNT)
    
    if response.success:
        balances = response.data.get('balances', [])
        print(f"Found {len(balances)} jetton balances:\n")
        
        for i, balance in enumerate(balances[:5], 1):  # Show first 5
            jetton = balance.get('jetton', {})
            metadata = jetton.get('metadata', {})
            balance_value = balance.get('balance', 0)
            decimals = int(metadata.get('decimals', 9))
            
            print(f"{i}. {metadata.get('name', 'Unknown Token')}")
            print(f"   Symbol: {metadata.get('symbol', 'N/A')}")
            print(f"   Balance: {int(balance_value) / (10 ** decimals)}")
            print()
        
        if len(balances) > 5:
            print(f"... and {len(balances) - 5} more tokens")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_3_nfts():
    """Example 3: Get NFTs owned by an account."""
    print("\n=== Example 3: NFT Items ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.get_account_nfts(EXAMPLE_ACCOUNT, limit=5)
    
    if response.success:
        nft_items = response.data.get('nft_items', [])
        print(f"Found {len(nft_items)} NFT items:\n")
        
        for i, nft in enumerate(nft_items, 1):
            metadata = nft.get('metadata', {})
            print(f"{i}. {metadata.get('name', 'Unnamed NFT')}")
            
            if 'description' in metadata:
                desc = metadata['description']
                print(f"   Description: {desc[:100]}{'...' if len(desc) > 100 else ''}")
            
            if 'image' in metadata:
                print(f"   Image: {metadata['image']}")
            
            print()
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_4_transactions():
    """Example 4: Get recent transactions for an account."""
    print("\n=== Example 4: Recent Transactions ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.get_account_transactions(EXAMPLE_ACCOUNT, limit=5)
    
    if response.success:
        transactions = response.data.get('transactions', [])
        print(f"Found {len(transactions)} recent transactions:\n")
        
        for i, tx in enumerate(transactions, 1):
            print(f"{i}. Transaction Hash: {tx.get('hash', 'N/A')[:32]}...")
            print(f"   Time: {tx.get('utime', 'N/A')}")
            print(f"   Success: {tx.get('success', False)}")
            print(f"   Total Fees: {int(tx.get('total_fees', 0)) / 1e9} TON")
            print()
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_5_jetton_info():
    """Example 5: Get jetton information."""
    print("\n=== Example 5: Jetton Information ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.get_jetton_info(EXAMPLE_JETTON)
    
    if response.success:
        jetton = response.data
        metadata = jetton.get('metadata', {})
        
        print(f"Name: {metadata.get('name', 'N/A')}")
        print(f"Symbol: {metadata.get('symbol', 'N/A')}")
        print(f"Decimals: {metadata.get('decimals', 'N/A')}")
        
        total_supply = jetton.get('total_supply', 0)
        decimals = int(metadata.get('decimals', 9))
        print(f"Total Supply: {int(total_supply) / (10 ** decimals)}")
        
        if 'description' in metadata:
            print(f"Description: {metadata['description']}")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_6_blockchain_status():
    """Example 6: Get blockchain status."""
    print("\n=== Example 6: Blockchain Status ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    
    # Get masterchain head
    response = client.get_masterchain_head()
    
    if response.success:
        block = response.data
        print("Last Masterchain Block:")
        print(f"  Seqno: {block.get('seqno', 'N/A')}")
        print(f"  Workchain: {block.get('workchain', 'N/A')}")
        print(f"  Shard: {block.get('shard', 'N/A')}")
        print(f"  Root Hash: {block.get('root_hash', 'N/A')[:32]}...")
        print()
        
        # Get validators
        validators_response = client.get_blockchain_validators()
        if validators_response.success:
            validators = validators_response.data.get('validators', [])
            print(f"Active Validators: {len(validators)}")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_7_parse_address():
    """Example 7: Parse address in all formats."""
    print("\n=== Example 7: Parse Address ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.parse_address(EXAMPLE_ACCOUNT)
    
    if response.success:
        data = response.data
        print(f"Raw Form: {data.get('raw_form', 'N/A')}")
        print()
        
        bounceable = data.get('bounceable', {})
        print(f"Bounceable (base64): {bounceable.get('b64', 'N/A')}")
        print(f"Bounceable (base64url): {bounceable.get('b64url', 'N/A')}")
        print()
        
        non_bounceable = data.get('non_bounceable', {})
        print(f"Non-bounceable (base64): {non_bounceable.get('b64', 'N/A')}")
        print(f"Non-bounceable (base64url): {non_bounceable.get('b64url', 'N/A')}")
        print()
        
        print(f"Given Type: {data.get('given_type', 'N/A')}")
        print(f"Test Only: {data.get('test_only', False)}")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


def example_8_using_agent():
    """Example 8: Using TonApiAgent with skills."""
    print("\n=== Example 8: Using TonApiAgent ===\n")
    
    # Create TonApi agent
    agent = tonapi.TonApiAgent(api_key=tonapi_api_key)
    agent.application_build()
    
    # Query account using the agent
    print("Querying account information using agent...\n")
    agent.query_account(EXAMPLE_ACCOUNT, print_result)


def example_9_api_status():
    """Example 9: Check API status."""
    print("\n=== Example 9: API Status ===\n")
    
    client = tonapi.components.TonApiClientComponent(api_key=tonapi_api_key)
    response = client.get_status()
    
    if response.success:
        status = response.data
        print(f"API Status: {status.get('rest_online', 'N/A')}")
        print(f"Indexing Latency: {status.get('indexing_latency', 'N/A')} seconds")
    else:
        print(f"Error: {response.error}")
    
    print('-' * 80)


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print("TonApi Plugin - Comprehensive Examples")
    print("=" * 80)
    
    # Run all examples
    try:
        example_1_account_info()
        example_2_jetton_balances()
        example_3_nfts()
        example_4_transactions()
        example_5_jetton_info()
        example_6_blockchain_status()
        example_7_parse_address()
        example_8_using_agent()
        example_9_api_status()
        
        print("\n" + "=" * 80)
        print("All examples completed successfully!")
        print("=" * 80 + "\n")
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()
