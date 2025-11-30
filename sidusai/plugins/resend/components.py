import json
import requests
from typing import Optional, List, Dict, Any

from sidusai.core.plugin import AgentValue

__default_base_url__ = 'https://api.resend.com'

class ResendEmailValue(AgentValue):
    """
    AgentValue wrapper for sending an email via Resend.
    """

    def __init__(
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
    ):
        super().__init__()
        self.from_email = from_email
        self.to = to
        self.subject = subject
        self.html = html
        self.text = text
        self.cc = cc
        self.bcc = bcc
        self.reply_to = reply_to
        self.attachments = attachments
        self.headers = headers
        self.tags = tags
        self.idempotency_key = idempotency_key

        self.status_code: Optional[int] = None
        self.email_id: Optional[str] = None
        self.error: Optional[str] = None
        self.raw_response: Optional[Dict[str, Any]] = None

class ResendClientComponent:
    """
    Minimal Resend HTTP client. Supports sending email.
    """

    def __init__(self, api_key: str, base_url: str = __default_base_url__):
        if api_key is None:
            raise ValueError('api_key can not be None')
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')

    def send_email(self, email: ResendEmailValue) -> tuple[int, Dict[str, Any]]:
        payload: Dict[str, Any] = {
            'from': email.from_email,
            'to': email.to,
            'subject': email.subject,
        }

        if email.cc is not None:
            payload['cc'] = email.cc
        if email.bcc is not None:
            payload['bcc'] = email.bcc
        if email.reply_to is not None:
            payload['reply_to'] = email.reply_to
        if email.html is not None:
            payload['html'] = email.html
        if email.text is not None:
            payload['text'] = email.text
        if email.attachments is not None:
            payload['attachments'] = email.attachments
        if email.headers is not None:
            payload['headers'] = email.headers
        if email.tags is not None:
            payload['tags'] = email.tags

        url = f'{self.base_url}/emails'
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }
        if email.idempotency_key is not None:
            headers['Idempotency-Key'] = email.idempotency_key

        response = requests.post(url, data=json.dumps(payload), headers=headers)
        try:
            data = response.json()
        except ValueError:
            data = {'error': response.text}

        return response.status_code, data
