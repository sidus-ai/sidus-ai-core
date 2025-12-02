from sidusai.core.plugin import StringAgentValue
from sidusai.plugins.tonapi.components import TonApiClientComponent, TonApiResponse


def tonapi_account_info_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve account information from TonApi.
    Expects value.value to contain the account address.
    """
    account_id = value.value
    response = client.get_account(account_id)
    
    if response.success:
        account_data = response.data
        result = f"Account Information:\n"
        result += f"Address: {account_data.get('address', 'N/A')}\n"
        result += f"Balance: {account_data.get('balance', 0)} nanoTON\n"
        result += f"Status: {account_data.get('status', 'N/A')}\n"
        
        if 'name' in account_data:
            result += f"Name: {account_data['name']}\n"
        
        value.value = result
    else:
        value.value = f"Error retrieving account info: {response.error}"
    
    return value


def tonapi_jettons_balance_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve jetton balances for an account.
    Expects value.value to contain the account address.
    """
    account_id = value.value
    response = client.get_account_jettons(account_id)
    
    if response.success:
        balances = response.data.get('balances', [])
        if balances:
            result = f"Jetton Balances ({len(balances)} tokens):\n"
            for balance in balances[:10]:  # Show first 10
                jetton = balance.get('jetton', {})
                result += f"- {jetton.get('name', 'Unknown')}: {balance.get('balance', 0)}\n"
            
            if len(balances) > 10:
                result += f"... and {len(balances) - 10} more\n"
        else:
            result = "No jetton balances found for this account."
        
        value.value = result
    else:
        value.value = f"Error retrieving jetton balances: {response.error}"
    
    return value


def tonapi_nfts_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve NFTs owned by an account.
    Expects value.value to contain the account address.
    """
    account_id = value.value
    response = client.get_account_nfts(account_id, limit=10)
    
    if response.success:
        nft_items = response.data.get('nft_items', [])
        if nft_items:
            result = f"NFT Items ({len(nft_items)} items):\n"
            for nft in nft_items:
                metadata = nft.get('metadata', {})
                result += f"- {metadata.get('name', 'Unnamed NFT')}\n"
                if 'description' in metadata:
                    result += f"  Description: {metadata['description'][:50]}...\n"
        else:
            result = "No NFTs found for this account."
        
        value.value = result
    else:
        value.value = f"Error retrieving NFTs: {response.error}"
    
    return value


def tonapi_transactions_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve recent transactions for an account.
    Expects value.value to contain the account address.
    """
    account_id = value.value
    response = client.get_account_transactions(account_id, limit=5)
    
    if response.success:
        transactions = response.data.get('transactions', [])
        if transactions:
            result = f"Recent Transactions ({len(transactions)} shown):\n"
            for tx in transactions:
                result += f"- Hash: {tx.get('hash', 'N/A')[:16]}...\n"
                result += f"  Time: {tx.get('utime', 'N/A')}\n"
                result += f"  Success: {tx.get('success', False)}\n"
        else:
            result = "No transactions found for this account."
        
        value.value = result
    else:
        value.value = f"Error retrieving transactions: {response.error}"
    
    return value


def tonapi_jetton_info_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve jetton information.
    Expects value.value to contain the jetton master address.
    """
    jetton_id = value.value
    response = client.get_jetton_info(jetton_id)
    
    if response.success:
        jetton_data = response.data
        metadata = jetton_data.get('metadata', {})
        
        result = f"Jetton Information:\n"
        result += f"Name: {metadata.get('name', 'N/A')}\n"
        result += f"Symbol: {metadata.get('symbol', 'N/A')}\n"
        result += f"Decimals: {metadata.get('decimals', 'N/A')}\n"
        result += f"Total Supply: {jetton_data.get('total_supply', 'N/A')}\n"
        
        if 'description' in metadata:
            result += f"Description: {metadata['description']}\n"
        
        value.value = result
    else:
        value.value = f"Error retrieving jetton info: {response.error}"
    
    return value


def tonapi_blockchain_status_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to retrieve blockchain status information.
    """
    # Get masterchain head
    head_response = client.get_masterchain_head()
    
    if head_response.success:
        block_data = head_response.data
        result = f"Blockchain Status:\n"
        result += f"Last Masterchain Block:\n"
        result += f"  Seqno: {block_data.get('seqno', 'N/A')}\n"
        result += f"  Workchain: {block_data.get('workchain', 'N/A')}\n"
        result += f"  Shard: {block_data.get('shard', 'N/A')}\n"
        
        # Get validators count
        validators_response = client.get_blockchain_validators()
        if validators_response.success:
            validators = validators_response.data.get('validators', [])
            result += f"\nActive Validators: {len(validators)}\n"
        
        value.value = result
    else:
        value.value = f"Error retrieving blockchain status: {head_response.error}"
    
    return value


def tonapi_parse_address_skill(value: StringAgentValue, client: TonApiClientComponent) -> StringAgentValue:
    """
    Skill to parse and format TON address in all formats.
    Expects value.value to contain the address to parse.
    """
    address = value.value
    response = client.parse_address(address)
    
    if response.success:
        data = response.data
        result = f"Address Formats:\n"
        result += f"Raw Form: {data.get('raw_form', 'N/A')}\n"
        
        bounceable = data.get('bounceable', {})
        result += f"Bounceable (base64): {bounceable.get('b64', 'N/A')}\n"
        result += f"Bounceable (base64url): {bounceable.get('b64url', 'N/A')}\n"
        
        non_bounceable = data.get('non_bounceable', {})
        result += f"Non-bounceable (base64): {non_bounceable.get('b64', 'N/A')}\n"
        result += f"Non-bounceable (base64url): {non_bounceable.get('b64url', 'N/A')}\n"
        
        result += f"Given Type: {data.get('given_type', 'N/A')}\n"
        result += f"Test Only: {data.get('test_only', False)}\n"
        
        value.value = result
    else:
        value.value = f"Error parsing address: {response.error}"
    
    return value
