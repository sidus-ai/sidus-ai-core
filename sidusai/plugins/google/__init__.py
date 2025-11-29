from typing import Optional, Iterable, Union, Callable

import sidusai as sai

__required_modules__ = ['requests']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.google.components as components
import sidusai.plugins.google.skills as skills

__default_google_agent_name__ = 'google_ai_agent_name'


class GoogleAIPlugin(sai.AgentPlugin):
    """
    Plugin that connects to Google AI (Gemini) chat models.
    """

    def __init__(self, api_key: str, model_name: str = None, **params):
        super().__init__()
        self.api_key = api_key
        self.model_name = model_name
        self.params = params

    def apply_plugin(self, agent: sai.Agent):
        agent.add_component_builder(self._build_google_client)
        agent.add_skill(skills.google_chat_transform_skill)

    def _build_google_client(self) -> components.GoogleAIClientComponent:
        return components.GoogleAIClientComponent(
            api_key=self.api_key,
            model_name=self.model_name,
            **self.params
        )


class GoogleAIChatTask(sai.CompletedAgentTask):
    pass


class GoogleAISingleChatAgent(sai.Agent):
    """
    Convenience agent for a single chat turn with Google AI.
    """

    def __init__(
            self,
            api_key: str,
            system_prompt: Optional[str] = None,
            prepare_task_skills: Optional[Iterable[Union[str, Callable]]] = None,
            model_name: Optional[str] = None,
            **params
    ):
        super().__init__(__default_google_agent_name__)

        self.system_prompt = system_prompt
        self.chat = sai.ChatAgentValue([])

        google_plugin = GoogleAIPlugin(
            api_key=api_key,
            model_name=model_name,
            **params
        )
        google_plugin.apply_plugin(self)

        if self.system_prompt is not None:
            self.chat.append_system(self.system_prompt)

        task_skills = list(prepare_task_skills) if prepare_task_skills is not None else []
        task_skills.append(skills.google_chat_transform_skill)

        task_skill_names = _cp.build_and_register_task_skill_names(task_skills, self)
        self.task_registration(GoogleAIChatTask, skill_names=task_skill_names)

    def send_to_chat(self, message: str, handler):
        if message is None:
            raise ValueError('Message can not be None')
        self.chat.append_user(message)
        task = GoogleAIChatTask(self).data(self.chat).then(handler)
        self.task_execute(task)
