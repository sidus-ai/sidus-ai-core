import os
import sys
import time

# Add the project root to the python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import sidusai as sai
import sidusai.plugins.twilio as twilio_plugin
from sidusai.plugins.twilio import TwilioRequest

# Mocking environment variables for demonstration if not set
if 'TWILIO_ACCOUNT_SID' not in os.environ:
    print("Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER environment variables.")
    # We will proceed with dummy values for structure verification, but actual calls will fail without valid creds
    os.environ['TWILIO_ACCOUNT_SID'] = 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
    os.environ['TWILIO_AUTH_TOKEN'] = 'your_auth_token'
    os.environ['TWILIO_PHONE_NUMBER'] = '+1234567890'

if 'DEEPSEEK_API_KEY' not in os.environ:
     print("Please set DEEPSEEK_API_KEY environment variable.")
     os.environ['DEEPSEEK_API_KEY'] = 'sk-xxxxxxxx'

def main():
    agent = twilio_plugin.TwilioAiAgent(
        account_sid=os.environ['TWILIO_ACCOUNT_SID'],
        auth_token=os.environ['TWILIO_AUTH_TOKEN'],
        phone_number=os.environ['TWILIO_PHONE_NUMBER'],
        system_prompt="You are a helpful assistant that can send SMS, WhatsApp messages, and place calls.",
        plugins=[]
    )
    
    # Simulate an incoming SMS
    print("Simulating incoming SMS...")
    request = TwilioRequest(body="Hello, can you send me a WhatsApp message saying 'Hi there'?", from_="+1987654321")
    agent.process_message(request)
    
    # In a real application, you would have a web server (like Flask or FastAPI) 
    # listening for webhooks from Twilio and calling agent.process_message(request)
    
    print("Agent is processing. In a real scenario, this would trigger an async task.")
    
    # Keep alive for a bit to allow async tasks to potentially run (though in this simple script they might not without an event loop)
    # Since the agent uses sai.Agent which likely has an internal loop or executor, we might need to start it.
    # However, looking at Telegram plugin, it has a polling loop. Twilio is webhook based.
    # The process_message triggers task_execute.
    
    # For demonstration purposes, we just showed how to initialize and call process_message.

if __name__ == '__main__':
    main()
