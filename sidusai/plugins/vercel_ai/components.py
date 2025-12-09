import sidusai as sai

# Attempt to import from ai_sdk. 
# Note: The user specified https://github.com/repomirrorhq/ai-sdk-python
# which likely installs as 'ai_sdk' or 'ai'. 
# We will use a try-except block or assume 'ai_sdk' based on search.
try:
    import ai_sdk
    from ai_sdk import generate_text, stream_text, generate_object
    # Import providers - currently assuming openai is available in the sdk
    from ai_sdk import openai as openai_provider
except ImportError:
    # Fallback or error handling if the package isn't installed
    ai_sdk = None
    pass
    

class VercelAIClientComponent:
    
    def __init__(self, api_key: str = None, model_name: str = 'openai:gpt-4o', **kwargs):
        self.api_key = api_key
        self.model_name = model_name
        self.options = kwargs
        
    def _resolve_model(self, model_identifier: str):
        """
        Resolves a string identifier 'provider:model_name' to a Vercel AI SDK model object.
        """
        if ':' in model_identifier:
            provider, model = model_identifier.split(':', 1)
        else:
            # Default to openai if no provider specified, or handle as is
            provider = 'openai'
            model = model_identifier
            
        if provider == 'openai':
            return openai_provider(model)
        
        # TODO: Add other providers here (anthropic, mock, etc.)
        # For now, default to openai
        return openai_provider(model)

    def request(self, chat: sai.ChatAgentValue):
        """
        Standard request method compatible with SidusAI skills.
        Uses ai_sdk.generate_text.
        """
        messages = []
        for msg in chat.messages:
            messages.append({
                "role": msg['role'],
                "content": msg['content']
            })
            
        model = self._resolve_model(self.model_name)
        
        # Call generate_text
        # Note: ai_sdk.generate_text(model=..., messages=...)
        response = generate_text(
            model=model,
            messages=messages,
            **self.options
        )
        
        return response

    def stream_request(self, chat: sai.ChatAgentValue):
        """
        Streaming request method.
        """
        messages = [{'role': m['role'], 'content': m['content']} for m in chat.messages]
        model = self._resolve_model(self.model_name)
        
        return stream_text(
            model=model,
            messages=messages,
            **self.options
        )

    def generate_object(self, chat: sai.ChatAgentValue, schema):
        """
        Generate structured object.
        """
        messages = [{'role': m['role'], 'content': m['content']} for m in chat.messages]
        model = self._resolve_model(self.model_name)
        
        return generate_object(
            model=model,
            messages=messages,
            schema=schema,
            **self.options
        )
