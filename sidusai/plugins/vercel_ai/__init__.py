import sidusai as sai

__required_modules__ = ['ai_sdk']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.vercel_ai.skills as skills
import sidusai.plugins.vercel_ai.components as components

__vercel_agent_name__ = 'vercel_ai_agent'


class VercelAIPlugin(sai.AgentPlugin):

    def __init__(self, api_key: str = None, model_name: str = None, **kwargs):
        super().__init__()
        self.api_key = api_key
        self.model_name = model_name
        self.options = kwargs

    def apply_plugin(self, agent: sai.Agent):
        agent.add_component_builder(self._build_client_component)
        agent.add_skill(skills.vercel_ai_chat_transform_skill)

    def _build_client_component(self) -> components.VercelAIClientComponent:
        return components.VercelAIClientComponent(
            api_key=self.api_key,
            model_name=self.model_name,
            **self.options
        )


class VercelAIChatTask(sai.CompletedAgentTask):
    pass


class VercelAIAgent(sai.Agent):

    def __init__(self, api_key: str = None, model_name: str = 'openai:gpt-4o', system_prompt: str = None, **kwargs):
        super().__init__(__vercel_agent_name__)

        self.chat = sai.ChatAgentValue([])
        
        # Initialize plugin
        self.plugin = VercelAIPlugin(
            api_key=api_key, 
            model_name=model_name, 
            **kwargs
        )
        self.plugin.apply_plugin(self)

        if system_prompt:
            self.chat.append_system(system_prompt)

        # Register task with the chat transform skill
        # Note: We must ensure the skill is registered before referenced by name, 
        # but apply_plugin does that.
        # We need to get the skill 'name' to pass to task_registration or letting it resolve?
        # DeepSeek example uses _cp.build_and_register_task_skill_names([skills.ds_chat_transform_skill], self)
        
        task_skills = [skills.vercel_ai_chat_transform_skill]
        skill_names = _cp.build_and_register_task_skill_names(task_skills, self)
        
        self.task_registration(VercelAIChatTask, skill_names=skill_names)

    def send_to_chat(self, message: str, handler):
        if message is None:
            raise ValueError('Message cannot be None')

        self.chat.append_user(message)
        # Create task: VercelAIChatTask -> data(chat) -> then(handler)
        task = VercelAIChatTask(self).data(self.chat).then(handler)
        self.task_execute(task)
