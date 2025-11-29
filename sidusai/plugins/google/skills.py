from sidusai.core.plugin import ChatAgentValue
from sidusai.plugins.google.components import GoogleAIClientComponent


def google_chat_transform_skill(value: ChatAgentValue, client: GoogleAIClientComponent) -> ChatAgentValue:
    """
    Call Google AI chat and append assistant reply.
    """
    response = client.request(value)
    if response.last_content is not None:
        value.append_assistant(response.last_content)
    return value
