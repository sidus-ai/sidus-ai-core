import os
import sidusai as sai
import sidusai.plugins.google as ga


def print_response(value: sai.ChatAgentValue):
    message = value.last_content()
    print(f'Assistant:\n{message}')


def main():
    api_key = os.environ.get('GOOGLE_API_KEY')
    if api_key is None:
        raise EnvironmentError('Please set GOOGLE_API_KEY')

    agent = ga.GoogleAISingleChatAgent(
        api_key=api_key,
        model_name="gemini-2.5-flash",
        system_prompt='You are a concise assistant.',
    )

    agent.application_build()
    agent.send_to_chat('Give me one interesting fact about the Moon.', print_response)


if __name__ == '__main__':
    main()
