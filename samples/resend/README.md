### Resend email sample

Send an email with the Resend plugin using a simple agent/task.

### Dependencies

The default kernel is lightweight and does not bundle plugin deps. Install what you need in your project:

```requirements
requests==2.32.3
```

```commandline
pip install requests
```

### Environments

Set these before running the sample so the agent can reach Resend:

```properties
RESEND_API_KEY=xx-XXXXXXXXXXXXXXXXXXXXXXXXXX
RESEND_FROM="Your Name <sender@yourdomain.com>"
RESEND_TO=recipient@example.com
```

### Run

```commandline
PYTHONPATH=. python samples/resend/main.py
```
