import json
import requests

from sidusai.core.plugin import ChatAgentValue

__default_url__ = 'https://generativelanguage.googleapis.com/v1beta/models'
__default_model__ = 'gemini-pro'
__default_temperature__ = 0.9
__default_top_p__ = 1
__default_top_k__ = 40
__default_max_output_tokens__ = 1024


class GoogleAIResponse:
    """
    Lightweight wrapper for Google AI (Gemini) responses.
    """

    def __init__(self, response: requests.Response):
        self.status_code = response.status_code
        self.raw = response.text

        self.candidates = []
        self.last_content = None

        try:
            obj = json.loads(response.text)
            self.candidates = obj.get('candidates', [])
            if len(self.candidates) > 0:
                parts = self.candidates[0].get('content', {}).get('parts', [])
                if len(parts) > 0:
                    self.last_content = parts[0].get('text')
        except json.JSONDecodeError:
            self.candidates = []
            self.last_content = None


class GoogleAIClientComponent:
    """
    Simple client wrapper for Google AI Gemini chat completions.
    """

    def __init__(self, api_key: str, model_name: str = None, **kwargs):
        if api_key is None:
            raise ValueError('api_key can not be None')

        self.api_key = api_key
        self.model_name = model_name if model_name is not None else __default_model__
        self.params = kwargs

    def request(self, chat: ChatAgentValue) -> GoogleAIResponse:
        url = f'{__default_url__}/{self.model_name}:generateContent?key={self.api_key}'
        payload = json.dumps(self._build_payload(chat))
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

        response = requests.request('POST', url, headers=headers, data=payload)
        return GoogleAIResponse(response)

    def _build_payload(self, chat: ChatAgentValue):
        system_message = next((m.get('content') for m in chat.messages if m.get('role') == 'system'), None)
        contents = []
        for m in chat.messages:
            role = m.get('role')
            content = m.get('content')
            if role == 'system':
                continue
            role_value = 'user' if role == 'user' else 'model'
            contents.append({
                'role': role_value,
                'parts': [{'text': content}]
            })

        temperature = self.params.get('temperature', __default_temperature__)
        top_p = self.params.get('top_p', __default_top_p__)
        top_k = self.params.get('top_k', __default_top_k__)
        max_output_tokens = self.params.get('max_output_tokens', self.params.get('max_tokens', __default_max_output_tokens__))

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "topP": top_p,
                "topK": top_k,
                "maxOutputTokens": max_output_tokens,
            },
        }

        if system_message is not None:
            payload["systemInstruction"] = {
                "role": "system",
                "parts": [{"text": system_message}]
            }

        return payload
