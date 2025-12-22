### TonApi Integration Sample

This is an example of integration with TonApi, a REST API to the TON blockchain explorer. It demonstrates how to use the TonApi plugin to query blockchain data including accounts, jettons, NFTs, transactions, and blockchain information.

The plugin provides both low-level component access and high-level agent-based interaction patterns.

## Overview

TonApi provides access to indexed TON blockchain data. This plugin enables SidusAI agents to:

- Query account information and balances
- Retrieve jetton (token) balances and metadata
- Get NFT ownership information
- Access transaction history
- Query blockchain data (blocks, validators, etc.)
- Parse and format TON addresses

## Dependencies

The default kernel does not contain the dependencies required for plugins, as it is lightweight. For plugins to work, you need to install dependencies in your project yourself.

```requirements
requests==2.32.3
```

Please use this command line to install dependencies:

```commandline
pip install requests
```

## Environment Variables

To use the TonApi plugin, you can optionally set an API key for increased rate limits. The plugin works without an API key for public endpoints, but having one provides better performance.

```properties
TONAPI_KEY=your-api-key-here
```

You can obtain an API key from [TonConsole](https://tonconsole.com/).

**Note:** The API key is optional. All examples will work without it, but may have lower rate limits.

## Usage Examples

### Example 1: Direct Component Usage

Use the TonApi client component directly for simple queries:

```python
import sidusai.plugins.tonapi as tonapi

# Create client (API key is optional)
client = tonapi.components.TonApiClientComponent(api_key='your-api-key')

# Get account information
response = client.get_account('EQCkR1cGmnsE45N4K0otPl5EnxnRakmGqeJUNua5fkWhales')

if response.success:
    account = response.data
    print(f"Balance: {int(account.get('balance', 0)) / 1e9} TON")
```

### Example 2: Using TonApiAgent

Use the specialized agent for more complex workflows:

```python
from sidusai.core.plugin import StringAgentValue
import sidusai.plugins.tonapi as tonapi

# Create TonApi agent
agent = tonapi.TonApiAgent(api_key='your-api-key')
agent.application_build()

# Define result handler
def handle_result(value: StringAgentValue):
    print(value.value)

# Query account information
agent.query_account('EQCkR1cGmnsE45N4K0otPl5EnxnRakmGqeJUNua5fkWhales', handle_result)
```

### Example 3: Querying Jetton Balances

```python
# Get all jetton balances for an account
response = client.get_account_jettons('account-address')

if response.success:
    balances = response.data.get('balances', [])
    for balance in balances:
        jetton = balance.get('jetton', {})
        metadata = jetton.get('metadata', {})
        print(f"{metadata.get('name')}: {balance.get('balance')}")
```

### Example 4: Getting NFTs

```python
# Get NFTs owned by an account
response = client.get_account_nfts('account-address', limit=10)

if response.success:
    nft_items = response.data.get('nft_items', [])
    for nft in nft_items:
        metadata = nft.get('metadata', {})
        print(f"NFT: {metadata.get('name')}")
```

### Example 5: Transaction History

```python
# Get recent transactions
response = client.get_account_transactions('account-address', limit=5)

if response.success:
    transactions = response.data.get('transactions', [])
    for tx in transactions:
        print(f"Hash: {tx.get('hash')}")
        print(f"Success: {tx.get('success')}")
```

### Example 6: Blockchain Information

```python
# Get latest masterchain block
response = client.get_masterchain_head()

if response.success:
    block = response.data
    print(f"Seqno: {block.get('seqno')}")

# Get active validators
response = client.get_blockchain_validators()

if response.success:
    validators = response.data.get('validators', [])
    print(f"Active validators: {len(validators)}")
```

## Available Endpoints

The TonApi plugin implements the following important endpoints:

### Accounts
- `get_account(account_id)` - Get account information
- `get_account_jettons(account_id)` - Get jetton balances
- `get_account_nfts(account_id)` - Get NFT items
- `get_account_transactions(account_id)` - Get transaction history
- `get_account_dns_backresolve(account_id)` - Get account's domains

### Jettons
- `get_jetton_info(account_id)` - Get jetton metadata
- `get_jetton_holders(account_id)` - Get jetton holders
- `get_jettons()` - Get list of all jettons

### Blockchain
- `get_blockchain_block(block_id)` - Get block data
- `get_blockchain_validators()` - Get validators list
- `get_masterchain_head()` - Get latest masterchain block
- `get_blockchain_raw_account(account_id)` - Get raw account data

### Events
- `get_event(event_id)` - Get event by ID

### Utilities
- `get_status()` - Get API status
- `parse_address(account_id)` - Parse address in all formats

## Running the Sample

To run the comprehensive sample application:

```commandline
python samples/tonapi/main.py
```

The sample demonstrates all major features of the TonApi plugin with real blockchain data.

## Test Addresses

You can use these public addresses for testing:

- **TON Whales**: `EQCkR1cGmnsE45N4K0otPl5EnxnRakmGqeJUNua5fkWhales`
- **Example Jetton**: `EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_sDs`

## Network Selection

The plugin supports both mainnet and testnet:

```python
# Use mainnet (default)
client = tonapi.components.TonApiClientComponent(api_key='your-key')

# Use testnet
client = tonapi.components.TonApiClientComponent(api_key='your-key', testnet=True)

# Use custom URL
client = tonapi.components.TonApiClientComponent(
    api_key='your-key',
    base_url='https://custom-tonapi-instance.com'
)
```

## Error Handling

All API methods return a `TonApiResponse` object with:

- `success` - Boolean indicating if the request was successful
- `status_code` - HTTP status code
- `data` - Response data (dict)
- `error` - Error message if request failed

Always check the `success` property before accessing `data`:

```python
response = client.get_account('account-address')

if response.success:
    # Process response.data
    account = response.data
else:
    # Handle error
    print(f"Error: {response.error}")
```

## Additional Resources

- [TonApi Documentation](https://docs.tonconsole.com/tonapi)
- [TON Blockchain](https://ton.org/)
- [TonConsole](https://tonconsole.com/)
- [OpenAPI Specification](https://tonapi.io/v2/openapi.yml)

## Skills

The plugin includes the following transformation skills:

- `tonapi_account_info_skill` - Transform account data
- `tonapi_jettons_balance_skill` - Transform jetton balances
- `tonapi_nfts_skill` - Transform NFT data
- `tonapi_transactions_skill` - Transform transaction data
- `tonapi_jetton_info_skill` - Transform jetton metadata
- `tonapi_blockchain_status_skill` - Transform blockchain status
- `tonapi_parse_address_skill` - Transform address formats

These skills can be used in custom agent workflows for data transformation and processing.
