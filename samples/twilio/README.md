# Twilio Agent Sample

This sample demonstrates how to use the SidusAI Twilio plugin to create an agent that can interact via SMS, WhatsApp, and Voice.

## Prerequisites

1.  **Python 3.10+**
2.  **Twilio Account**: You need a Twilio account with an active phone number.
3.  **Twilio Python Library**:
    ```bash
    pip install twilio
    ```

## Environment Variables

Set the following environment variables before running the sample:

-   `TWILIO_ACCOUNT_SID`: Your Twilio Account SID.
-   `TWILIO_AUTH_TOKEN`: Your Twilio Auth Token.
-   `TWILIO_PHONE_NUMBER`: Your Twilio Phone Number (E.164 format, e.g., `+1234567890`).
-   `DEEPSEEK_API_KEY`: Your DeepSeek API Key (or other LLM provider key).

## Running the Sample

1.  Navigate to the project root directory.
2.  Run the sample script:

    ```bash
    python samples/twilio/main.py
    ```

## Features Demonstrated

-   **SMS**: Sending and receiving SMS messages.
-   **WhatsApp**: Sending and receiving WhatsApp messages.
-   **Voice**: Placing calls and handling voicemails (transcription).
-   **Agent Integration**: Using the `TwilioAiAgent` to process natural language requests and trigger Twilio actions.

## Note on Webhooks

In a production environment, Twilio uses webhooks to notify your application of incoming messages. This sample uses a simplified flow or manual invocation (`process_message`) for demonstration. To handle real incoming traffic, you would need to wrap the `agent.process_message` call in a web server endpoint (e.g., using Flask or FastAPI) and configure your Twilio phone number's webhook URL to point to that endpoint.
