from typing import Optional, Iterable, Union, Callable, List, Dict, Any

import sidusai as sai

__required_modules__ = ['requests']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.resend.components as components
import sidusai.plugins.resend.skills as skills

__default_resend_agent_name__ = 'resend_agent'

class ResendPlugin(sai.AgentPlugin):
    """
    Plugin that provides Resend email sending capability.
    """

    def __init__(self, api_key: str, base_url: Optional[str] = None):
        super().__init__()
        self.api_key = api_key
        self.base_url = base_url if base_url is not None else components.__default_base_url__

    def apply_plugin(self, agent: sai.Agent):
        agent.add_component_builder(self._build_resend_client)
        agent.add_skill(skills.resend_send_email_skill)

    def _build_resend_client(self) -> components.ResendClientComponent:
        return components.ResendClientComponent(
            api_key=self.api_key,
            base_url=self.base_url
        )

class ResendEmailTask(sai.CompletedAgentTask):
    """
    Task wrapper for sending an email via Resend.
    """
    pass


class ResendEmailAgent(sai.Agent):
    """
    Convenience agent for sending a single email via Resend.
    """

    def __init__(
            self,
            api_key: str,
            base_url: Optional[str] = None,
            prepare_task_skills: Optional[Iterable[Union[str, Callable]]] = None,
    ):
        super().__init__(__default_resend_agent_name__)

        plugin = ResendPlugin(api_key=api_key, base_url=base_url)
        plugin.apply_plugin(self)

        task_skills = list(prepare_task_skills) if prepare_task_skills is not None else []
        task_skills.append(skills.resend_send_email_skill)

        task_skill_names = _cp.build_and_register_task_skill_names(task_skills, self)
        self.task_registration(ResendEmailTask, skill_names=task_skill_names)

    def send_email(
            self,
            from_email: str,
            to: List[str],
            subject: str,
            html: Optional[str] = None,
            text: Optional[str] = None,
            cc: Optional[List[str]] = None,
            bcc: Optional[List[str]] = None,
            reply_to: Optional[List[str]] = None,
            attachments: Optional[List[Dict[str, Any]]] = None,
            headers: Optional[Dict[str, str]] = None,
            tags: Optional[List[Dict[str, str]]] = None,
            idempotency_key: Optional[str] = None,
            handler: Optional[Callable] = None,
    ):
        if from_email is None or len(from_email.strip()) == 0:
            raise ValueError('from_email can not be empty')
        if to is None or len(to) == 0:
            raise ValueError('to can not be empty')
        if subject is None or len(subject.strip()) == 0:
            raise ValueError('subject can not be empty')

        value = components.ResendEmailValue(
            from_email=from_email,
            to=to,
            subject=subject,
            html=html,
            text=text,
            cc=cc,
            bcc=bcc,
            reply_to=reply_to,
            attachments=attachments,
            headers=headers,
            tags=tags,
            idempotency_key=idempotency_key,
        )
        task = ResendEmailTask(self).data(value).then(handler)
        self.task_execute(task)
