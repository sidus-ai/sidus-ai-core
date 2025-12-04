import sidusai.core.plugin as _cp
import sidusai.plugins.twilio.components as components


def send_sms(agent, to: str, message: str):
    """
    Sends an SMS message to a specified phone number.
    
    :param agent: The agent instance.
    :param to: The recipient's phone number (E.164 format).
    :param message: The text message content.
    """
    client: components.TwilioClient = agent.get_component(components.TwilioClient)
    return client.send_sms(to, message)


def send_whatsapp(agent, to: str, message: str):
    """
    Sends a WhatsApp message to a specified phone number.
    
    :param agent: The agent instance.
    :param to: The recipient's phone number (E.164 format).
    :param message: The text message content.
    """
    client: components.TwilioClient = agent.get_component(components.TwilioClient)
    return client.send_whatsapp(to, message)


def place_call(agent, to: str, message: str = None, twiml: str = None):
    """
    Places a voice call to a specified phone number.
    
    :param agent: The agent instance.
    :param to: The recipient's phone number (E.164 format).
    :param message: A text message to say (converted to TwiML <Say>).
    :param twiml: Custom TwiML for the call. If provided, 'message' is ignored.
    """
    client: components.TwilioClient = agent.get_component(components.TwilioClient)
    
    if twiml is None and message is not None:
        twiml = f'<Response><Say>{message}</Say></Response>'
        
    return client.place_call(to, twiml=twiml)


def get_transcriptions(agent, limit: int = 5):
    """
    Retrieves a list of recent voicemail transcriptions.
    
    :param agent: The agent instance.
    :param limit: The maximum number of transcriptions to retrieve.
    """
    client: components.TwilioClient = agent.get_component(components.TwilioClient)
    transcriptions = client.get_transcriptions(limit=limit)
    return [t.transcription_text for t in transcriptions]


twilio_send_sms_skill = _cp.TaskSkill(
    name='send_sms',
    func=send_sms,
    description='Send an SMS message to a phone number.'
)

twilio_send_whatsapp_skill = _cp.TaskSkill(
    name='send_whatsapp',
    func=send_whatsapp,
    description='Send a WhatsApp message to a phone number.'
)

twilio_place_call_skill = _cp.TaskSkill(
    name='place_call',
    func=place_call,
    description='Place a voice call to a phone number with a message or TwiML.'
)

twilio_get_transcriptions_skill = _cp.TaskSkill(
    name='get_transcriptions',
    func=get_transcriptions,
    description='Get recent voicemail transcriptions.'
)
