import os
import sys

# Ensure the package is in path (optional if running from root, but good for samples)
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

import sidusai as sai
import sidusai.plugins.vercel_ai as vercel_ai

# Configuration
# You can set these in your environment or replace them here
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
# Example: 'openai:gpt-4o' or just 'gpt-4o' if openai is default
MODEL_NAME = os.environ.get('VERCEL_AI_MODEL', 'openai:gpt-4o-mini') 

def main():
    if not OPENAI_API_KEY:
        print("Please set OPENAI_API_KEY environment variable.")
        return

    print(f"Initializing Vercel AI Agent with model: {MODEL_NAME}")
    
    agent = vercel_ai.VercelAIAgent(
        api_key=OPENAI_API_KEY,
        model_name=MODEL_NAME,
        system_prompt="You are a helpful assistant using Vercel AI SDK in Python."
    )

    def on_response(value: sai.ChatAgentValue):
        message = value.last_content()
        print(f"\nAssistant Response:\n{message}")
        agent.halt() # Stop the agent loop after response if needed, although send_to_chat might be one-off

    # Build the agent application
    agent.application_build()
    
    print("Sending message...")
    agent.send_to_chat(
        message="Hello! Can you tell me what makes Vercel AI SDK useful?",
        handler=on_response
    )
    
    # Run the agent loop to process the task
    # Note: send_to_chat calls task_execute which runs in a thread pool.
    # We need to keep the main thread alive or use application_run.
    # DeepSeek example seemingly just called send_to_chat but Agent.task_execute runs in thread.
    # If the script exits immediately, the thread might die.
    # The DeepSeek example didn't have a loop at the end, which is suspicious for a threaded app.
    # But Agent might join threads or the example assumes interactive?
    # I'll use application_run with a short interval or just time.sleep.
    # Better: use agent.application_run() which blocks.
    
    agent.application_run()

if __name__ == '__main__':
    main()
