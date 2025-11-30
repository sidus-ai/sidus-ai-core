import os
import sidusai.plugins.resend as rs

def print_result(value: rs.components.ResendEmailValue):
    print(f'Status: {value.status_code}')
    print(f'Email ID: {value.email_id}')
    print(f'Error: {value.error}')

def main():
    api_key = os.environ.get('RESEND_API_KEY')
    if api_key is None:
        raise EnvironmentError('Please set RESEND_API_KEY')

    from_email = os.environ.get('RESEND_FROM', 'Example <sender@example.com>')
    to_email = os.environ.get('RESEND_TO', 'receiver@example.com')

    agent = rs.ResendEmailAgent(api_key=api_key)
    agent.application_build()

    agent.send_email(
        from_email=from_email,
        to=[to_email],
        subject='Hello from SidusAI Resend plugin',
        text='This is a test email sent via the Resend plugin.',
        handler=print_result
    )


if __name__ == '__main__':
    main()
