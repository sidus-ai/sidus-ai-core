from sidusai.plugins.resend.components import ResendClientComponent, ResendEmailValue

def resend_send_email_skill(value: ResendEmailValue, client: ResendClientComponent) -> ResendEmailValue:
    """
    Send an email via Resend and populate the result fields.
    """
    status_code, data = client.send_email(value)
    value.status_code = status_code
    value.email_id = data.get('id') if isinstance(data, dict) else None
    value.error = data.get('error') if isinstance(data, dict) else None
    value.raw_response = data if isinstance(data, dict) else None
    return value
