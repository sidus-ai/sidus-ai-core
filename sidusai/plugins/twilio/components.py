import sidusai.core.plugin as _cp
from twilio.rest import Client

__default_message_store_limit__ = 100


class TwilioClient:
    def __init__(self, account_sid: str, auth_token: str, phone_number: str):
        self.client = Client(account_sid, auth_token)
        self.phone_number = phone_number

    def send_sms(self, to: str, body: str):
        return self.client.messages.create(
            body=body,
            from_=self.phone_number,
            to=to
        )

    def send_whatsapp(self, to: str, body: str):
        # Ensure 'whatsapp:' prefix is present
        from_ = self.phone_number if self.phone_number.startswith('whatsapp:') else f'whatsapp:{self.phone_number}'
        to_ = to if to.startswith('whatsapp:') else f'whatsapp:{to}'
        
        return self.client.messages.create(
            body=body,
            from_=from_,
            to=to_
        )

    def place_call(self, to: str, twiml: str = None, url: str = None):
        if twiml is None and url is None:
            raise ValueError("Either 'twiml' or 'url' must be provided")
        
        return self.client.calls.create(
            to=to,
            from_=self.phone_number,
            twiml=twiml,
            url=url
        )

    def get_transcriptions(self, limit: int = 20):
        return self.client.transcriptions.list(limit=limit)


class TwilioChatInMemoryCache:
    """
    A sample of the implementation of caching messages.
    Information for the user is stored by his ID (phone number).
    """

    def __init__(self, message_store_limit: int | None = None):
        self.message_store_limit = message_store_limit

        self.cache = {}
        self.locks = {}

    def lock(self, user_id):
        self.locks[user_id] = True

    def unlock(self, user_id):
        self.locks[user_id] = False

    def is_locking(self, user_id):
        if user_id not in self.locks:
            self.unlock(user_id)
        return self.locks[user_id]

    def put_system(self, user_id, content: str):
        self.put(user_id, {'role': 'system', 'content': content})

    def put_user(self, user_id, content: str):
        self.put(user_id, {'role': 'user', 'content': content})

    def put_assistant(self, user_id, content: str):
        self.put(user_id, {'role': 'assistant', 'content': content})

    def put(self, user_id, message: dict):
        if 'role' not in message or 'content' not in message:
            raise ValueError('Message dict must contain \'role\' and \'content\' keys')
        messages = []
        if user_id in self.cache:
            messages = self.cache[user_id]

        messages.append(message)
        if self.message_store_limit is not None and 0 < self.message_store_limit < len(messages):
            # Saving system or first only messages at the beginning of the context
            s_index = 0
            for index, msg in enumerate(messages):
                if 'role' in msg and msg['role'] == 'system':
                    s_index = index
                    continue
                break
            if s_index + 1 >= self.message_store_limit:
                s_index = self.message_store_limit - 2
            messages = messages[:s_index + 1] + messages[(-self.message_store_limit + s_index + 1):]

        self.cache[user_id] = messages

    def __getitem__(self, item):
        if item in self.cache:
            return self.cache[item]
        return None

    def __setitem__(self, key, value):
        if type(value) != list:
            raise ValueError('Invalid cached value')

        self.cache[key] = value
