import requests
import json

__default_base_url__ = 'https://tonapi.io'
__testnet_base_url__ = 'https://testnet.tonapi.io'


class TonApiResponse:
    """
    Response wrapper for TonApi HTTP responses.
    Parses and provides easy access to response data and error information.
    """

    def __init__(self, response: requests.Response):
        self.status_code = response.status_code
        self.success = 200 <= response.status_code < 300
        
        try:
            self.data = json.loads(response.text) if response.text else {}
        except json.JSONDecodeError:
            self.data = {}
            self.success = False
        
        # Extract error information if present
        self.error = None
        if not self.success and isinstance(self.data, dict):
            self.error = self.data.get('error', response.text)


class TonApiClientComponent:
    """
    A class-component that wraps TonApi connection and request handling.
    It is used for formation and subsequent use in the context of the application core.
    """

    def __init__(self, api_key: str = None, base_url: str = None, testnet: bool = False):
        """
        Initialize TonApi client component.
        
        :param api_key: Optional API key for authentication (increases rate limits)
        :param base_url: Optional custom base URL
        :param testnet: If True, use testnet URL instead of mainnet
        """
        self.api_key = api_key
        
        if base_url:
            self.base_url = base_url
        elif testnet:
            self.base_url = __testnet_base_url__
        else:
            self.base_url = __default_base_url__

    def _build_headers(self):
        """Build HTTP headers for API requests."""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        return headers

    def _request(self, method: str, endpoint: str, params: dict = None) -> TonApiResponse:
        """
        Make HTTP request to TonApi.
        
        :param method: HTTP method (GET, POST, etc.)
        :param endpoint: API endpoint path
        :param params: Optional query parameters
        :return: TonApiResponse object
        """
        url = f'{self.base_url}{endpoint}'
        headers = self._build_headers()
        
        try:
            response = requests.request(method, url, headers=headers, params=params)
            return TonApiResponse(response)
        except requests.RequestException as e:
            # Create a mock response for connection errors
            mock_response = requests.Response()
            mock_response.status_code = 0
            mock_response._content = json.dumps({'error': str(e)}).encode('utf-8')
            return TonApiResponse(mock_response)

    # Account methods
    def get_account(self, account_id: str) -> TonApiResponse:
        """
        Get human-friendly information about an account.
        
        :param account_id: Account address in any form
        :return: TonApiResponse with account information
        """
        return self._request('GET', f'/v2/accounts/{account_id}')

    def get_account_jettons(self, account_id: str, currencies: str = None, 
                           supported_extensions: str = None) -> TonApiResponse:
        """
        Get all Jettons balances by owner address.
        
        :param account_id: Account address
        :param currencies: Optional comma-separated list of currencies
        :param supported_extensions: Optional comma-separated list of supported extensions
        :return: TonApiResponse with jettons balances
        """
        params = {}
        if currencies:
            params['currencies'] = currencies
        if supported_extensions:
            params['supported_extensions'] = supported_extensions
        
        return self._request('GET', f'/v2/accounts/{account_id}/jettons', params=params)

    def get_account_nfts(self, account_id: str, collection: str = None, 
                        limit: int = 100, offset: int = 0,
                        indirect_ownership: bool = False) -> TonApiResponse:
        """
        Get all NFT items by owner address.
        
        :param account_id: Account address
        :param collection: Optional filter by collection address
        :param limit: Number of items to return (max 1000)
        :param offset: Offset for pagination
        :param indirect_ownership: Include items owned indirectly
        :return: TonApiResponse with NFT items
        """
        params = {
            'limit': min(limit, 1000),
            'offset': offset,
            'indirect_ownership': str(indirect_ownership).lower()
        }
        if collection:
            params['collection'] = collection
        
        return self._request('GET', f'/v2/accounts/{account_id}/nfts', params=params)

    def get_account_transactions(self, account_id: str, after_lt: int = None,
                                 before_lt: int = None, limit: int = 100,
                                 sort_order: str = 'desc') -> TonApiResponse:
        """
        Get account transactions.
        
        :param account_id: Account address
        :param after_lt: Omit this parameter to get last transactions
        :param before_lt: Omit this parameter to get last transactions
        :param limit: Number of transactions to return (max 1000)
        :param sort_order: Sort order ('asc' or 'desc')
        :return: TonApiResponse with transactions
        """
        params = {
            'limit': min(limit, 1000),
            'sort_order': sort_order
        }
        if after_lt is not None:
            params['after_lt'] = after_lt
        if before_lt is not None:
            params['before_lt'] = before_lt
        
        return self._request('GET', f'/v2/blockchain/accounts/{account_id}/transactions', 
                           params=params)

    def get_account_dns_backresolve(self, account_id: str) -> TonApiResponse:
        """
        Get account's domains.
        
        :param account_id: Account address
        :return: TonApiResponse with domain names
        """
        return self._request('GET', f'/v2/accounts/{account_id}/dns/backresolve')

    # Jetton methods
    def get_jetton_info(self, account_id: str) -> TonApiResponse:
        """
        Get jetton metadata by jetton master address.
        
        :param account_id: Jetton master address
        :return: TonApiResponse with jetton info
        """
        return self._request('GET', f'/v2/jettons/{account_id}')

    def get_jetton_holders(self, account_id: str, limit: int = 100, 
                          offset: int = 0) -> TonApiResponse:
        """
        Get jetton's holders.
        
        :param account_id: Jetton master address
        :param limit: Number of holders to return (max 1000)
        :param offset: Offset for pagination (max 9000)
        :return: TonApiResponse with jetton holders
        """
        params = {
            'limit': min(limit, 1000),
            'offset': min(offset, 9000)
        }
        return self._request('GET', f'/v2/jettons/{account_id}/holders', params=params)

    def get_jettons(self, limit: int = 100, offset: int = 0) -> TonApiResponse:
        """
        Get a list of all indexed jetton masters in the blockchain.
        
        :param limit: Number of jettons to return (max 1000)
        :param offset: Offset for pagination
        :return: TonApiResponse with jettons list
        """
        params = {
            'limit': min(limit, 1000),
            'offset': offset
        }
        return self._request('GET', '/v2/jettons', params=params)

    # Blockchain methods
    def get_blockchain_block(self, block_id: str) -> TonApiResponse:
        """
        Get blockchain block data.
        
        :param block_id: Block ID in format (workchain,shard,seqno,root_hash,file_hash)
        :return: TonApiResponse with block data
        """
        return self._request('GET', f'/v2/blockchain/blocks/{block_id}')

    def get_blockchain_validators(self) -> TonApiResponse:
        """
        Get blockchain validators.
        
        :return: TonApiResponse with validators list
        """
        return self._request('GET', '/v2/blockchain/validators')

    def get_masterchain_head(self) -> TonApiResponse:
        """
        Get last known masterchain block.
        
        :return: TonApiResponse with masterchain head block
        """
        return self._request('GET', '/v2/blockchain/masterchain-head')

    def get_blockchain_raw_account(self, account_id: str) -> TonApiResponse:
        """
        Get low-level information about an account taken directly from the blockchain.
        
        :param account_id: Account address
        :return: TonApiResponse with raw account data
        """
        return self._request('GET', f'/v2/blockchain/accounts/{account_id}')

    # Event methods
    def get_event(self, event_id: str, accept_language: str = 'en') -> TonApiResponse:
        """
        Get an event either by event ID or a hash of any transaction in a trace.
        
        :param event_id: Event ID or transaction hash
        :param accept_language: Language for internationalization
        :return: TonApiResponse with event data
        """
        params = {'accept_language': accept_language}
        return self._request('GET', f'/v2/events/{event_id}', params=params)

    # Utility methods
    def get_status(self) -> TonApiResponse:
        """
        Get TonApi service status.
        
        :return: TonApiResponse with service status
        """
        return self._request('GET', '/v2/status')

    def parse_address(self, account_id: str) -> TonApiResponse:
        """
        Parse address and display in all formats.
        
        :param account_id: Account address in any format
        :return: TonApiResponse with parsed address in all formats
        """
        return self._request('GET', f'/v2/address/{account_id}/parse')
