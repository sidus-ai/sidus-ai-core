import sidusai as sai

__required_modules__ = ['requests']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.tonapi.skills as skills
import sidusai.plugins.tonapi.components as components

__tonapi_agent_name__ = 'tonapi_agent_name'


class TonApiPlugin(sai.AgentPlugin):
    """
    Plugin for integrating TonApi blockchain explorer functionality.
    Provides access to TON blockchain data including accounts, jettons, NFTs, and transactions.
    """

    def __init__(self, api_key: str = None, base_url: str = None, testnet: bool = False):
        super().__init__()
        self.api_key = api_key
        self.base_url = base_url
        self.testnet = testnet

    def apply_plugin(self, agent: sai.Agent):
        agent.add_component_builder(self._build_tonapi_client)

    def _build_tonapi_client(self) -> components.TonApiClientComponent:
        return components.TonApiClientComponent(
            api_key=self.api_key,
            base_url=self.base_url,
            testnet=self.testnet
        )


# Dedicated tasks for each operation to avoid skill ambiguity
class TonApiAccountInfoTask(sai.CompletedAgentTask): pass
class TonApiJettonBalanceTask(sai.CompletedAgentTask): pass
class TonApiNftTask(sai.CompletedAgentTask): pass
class TonApiTransactionTask(sai.CompletedAgentTask): pass
class TonApiJettonInfoTask(sai.CompletedAgentTask): pass
class TonApiBlockchainStatusTask(sai.CompletedAgentTask): pass
class TonApiParseAddressTask(sai.CompletedAgentTask): pass


class TonApiAgent(sai.Agent):
    """
    Specialized agent for TON blockchain queries using TonApi.
    Provides convenient methods for common blockchain operations.
    """

    def __init__(self, api_key: str = None, base_url: str = None, 
                 testnet: bool = False, prepare_task_skills: [] = None):
        super().__init__(__tonapi_agent_name__)

        # Apply TonApi plugin
        tonapi_plugin = TonApiPlugin(
            api_key=api_key,
            base_url=base_url,
            testnet=testnet
        )
        tonapi_plugin.apply_plugin(self)

        # Register tasks with specific skills
        self._register_task(TonApiAccountInfoTask, skills.tonapi_account_info_skill)
        self._register_task(TonApiJettonBalanceTask, skills.tonapi_jettons_balance_skill)
        self._register_task(TonApiNftTask, skills.tonapi_nfts_skill)
        self._register_task(TonApiTransactionTask, skills.tonapi_transactions_skill)
        self._register_task(TonApiJettonInfoTask, skills.tonapi_jetton_info_skill)
        self._register_task(TonApiBlockchainStatusTask, skills.tonapi_blockchain_status_skill)
        self._register_task(TonApiParseAddressTask, skills.tonapi_parse_address_skill)

    def _register_task(self, task_class, skill):
        """Helper to register a task with a single specific skill."""
        skill_names = _cp.build_and_register_task_skill_names([skill], self)
        self.task_registration(task_class, skill_names=skill_names)

    def query_account(self, account_id: str, handler):
        if account_id is None: raise ValueError('Account ID cannot be None')
        value = _cp.StringAgentValue(account_id)
        task = TonApiAccountInfoTask(self).data(value).then(handler)
        self.task_execute(task)

    def query_jettons(self, account_id: str, handler):
        if account_id is None: raise ValueError('Account ID cannot be None')
        value = _cp.StringAgentValue(account_id)
        task = TonApiJettonBalanceTask(self).data(value).then(handler)
        self.task_execute(task)

    def query_nfts(self, account_id: str, handler):
        if account_id is None: raise ValueError('Account ID cannot be None')
        value = _cp.StringAgentValue(account_id)
        task = TonApiNftTask(self).data(value).then(handler)
        self.task_execute(task)

    def query_transactions(self, account_id: str, handler):
        if account_id is None: raise ValueError('Account ID cannot be None')
        value = _cp.StringAgentValue(account_id)
        task = TonApiTransactionTask(self).data(value).then(handler)
        self.task_execute(task)

    def query_jetton_info(self, jetton_id: str, handler):
        if jetton_id is None: raise ValueError('Jetton ID cannot be None')
        value = _cp.StringAgentValue(jetton_id)
        task = TonApiJettonInfoTask(self).data(value).then(handler)
        self.task_execute(task)

    def query_blockchain_status(self, handler):
        value = _cp.StringAgentValue('')
        task = TonApiBlockchainStatusTask(self).data(value).then(handler)
        self.task_execute(task)

    def parse_address(self, address: str, handler):
        if address is None: raise ValueError('Address cannot be None')
        value = _cp.StringAgentValue(address)
        task = TonApiParseAddressTask(self).data(value).then(handler)
        self.task_execute(task)
