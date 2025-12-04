import sidusai as sai

__required_modules__ = ['twilio']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.twilio.components as components
import sidusai.plugins.twilio.skills as skills
import sidusai.plugins.deepseek as _ds

__default_twilio_agent_name__ = 'twilio_ai_agent_name'
__default_message_store_limit__ = 100


class TwilioChatAgentValue(sai.ChatAgentValue):
    """
    A wrapper for a transformable chat, enhanced with additional chat management information.
    """

    def __init__(self, messages, user_id):
        super().__init__(messages)
        self.user_id = user_id


class TwilioUserRequestTransformTask(sai.CompletedAgentTask):
    pass


class TwilioRequest:
    """
    An auxiliary Twilio response wrapper containing the basic text data of the request.
    """

    def __init__(self, body: str, from_: str):
        self.text = body.strip()
        self.user_id = from_  # Phone number


class TwilioAiAgent(sai.Agent):
    """
    The basic agent of the Twilio bot.
    """

    def __init__(self, account_sid: str, auth_token: str, phone_number: str, system_prompt: str,
                 plugins: [sai.AgentPlugin], prepare_task_skills: [] = None):
        super().__init__(__default_twilio_agent_name__)

        self.account_sid = account_sid
        self.auth_token = auth_token
        self.phone_number = phone_number
        self.system_prompt = system_prompt

        for plugin in plugins:
            plugin.apply_plugin(self)
        
        self.add_component_builder(self._build_twilio_client)

        task_skills = prepare_task_skills if prepare_task_skills is not None else []
        task_skills.append(_ds.skills.ds_chat_transform_skill)
        
        # Add Twilio specific skills by default
        task_skills.append(skills.twilio_send_sms_skill)
        task_skills.append(skills.twilio_send_whatsapp_skill)
        task_skills.append(skills.twilio_place_call_skill)
        task_skills.append(skills.twilio_get_transcriptions_skill)

        skill_names = _cp.build_and_register_task_skill_names(task_skills, self)

        self.task_registration(TwilioUserRequestTransformTask, skill_names=skill_names)

        self.cache = components.TwilioChatInMemoryCache(__default_message_store_limit__)

    def process_message(self, twilio_request: TwilioRequest):
        user_id = twilio_request.user_id
        lock = self.cache.is_locking(user_id)
        if lock:
            # In a real scenario, we might want to queue this or send a busy signal
            return "Busy processing previous request"

        self._set_prompt_if_cache_not_exist(user_id)
        self.cache.put_user(user_id, twilio_request.text)
        chat_messages = self.cache[user_id]

        chat = TwilioChatAgentValue(chat_messages, user_id)
        task = TwilioUserRequestTransformTask(self).data(chat).then(self._on_complete_task)
        self.cache.lock(user_id)
        self.task_execute(task)
        
        return "Processing"

    def _on_complete_task(self, chat: TwilioChatAgentValue):
        self.cache.unlock(chat.user_id)

        msg = chat.last_content()
        msg = msg if msg is not None else 'Content is empty. Please check code.'
        
        # Determine if it's WhatsApp or SMS based on user_id prefix
        client: components.TwilioClient = self.get_component(components.TwilioClient)
        if chat.user_id.startswith('whatsapp:'):
            client.send_whatsapp(chat.user_id, msg)
        else:
            client.send_sms(chat.user_id, msg)
            
        self.cache.put_assistant(chat.user_id, msg)

    def _set_prompt_if_cache_not_exist(self, user_id):
        chat_messages = self.cache[user_id]
        if chat_messages is None:
            self.cache.put_system(user_id=user_id, content=self.system_prompt)
            
    def _build_twilio_client(self) -> components.TwilioClient:
        return components.TwilioClient(
            account_sid=self.account_sid,
            auth_token=self.auth_token,
            phone_number=self.phone_number
        )
