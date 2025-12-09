from sidusai.core.types import ChatAgentValue
from sidusai.plugins.vercel_ai.components import VercelAIClientComponent

def vercel_ai_chat_transform_skill(value: ChatAgentValue, client: VercelAIClientComponent) -> ChatAgentValue:
    """
    Skill to transform chat history into a new response using Vercel AI SDK.
    """
    # Call the client
    response = client.request(value)
    
    # Extract text from response. Assuming response has a 'text' attribute as per Vercel AI SDK standards.
    # If the response is a simple string (unlikely for SDK), handling that too.
    content = ""
    if hasattr(response, 'text'):
        content = response.text
    elif isinstance(response, str):
        content = response
    elif isinstance(response, dict) and 'text' in response:
        content = response['text']
    else:
        # Fallback inspection
        content = str(response)

    if content:
        value.append_assistant(content)

    return value
