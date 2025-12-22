# SidusAI HTTP Plugin Sample

This sample demonstrates the comprehensive capabilities of the SidusAI HTTP plugin for making HTTP API requests.

## Overview

The HTTP plugin provides a complete solution for making HTTP requests within the SidusAI framework, including:

- **All HTTP Methods**: GET, POST, PUT, DELETE, PATCH
- **Request Configuration**: Headers, query parameters, request body
- **Response Handling**: Status codes, headers, JSON parsing
- **Error Handling**: Graceful error handling and timeout management
- **Builder Pattern**: Fluent API for constructing requests

## Features Demonstrated

This sample showcases 9 different examples:

1. **Simple GET Request** - Fetch a single resource
2. **POST Request with JSON** - Create a new resource with JSON body
3. **PUT Request** - Update an existing resource
4. **DELETE Request** - Delete a resource
5. **GET with Query Parameters** - Filter results using query params
6. **Custom Headers** - Add custom headers to requests
7. **PATCH Request** - Partially update a resource
8. **Error Handling** - Handle 404 and other errors gracefully
9. **Builder Pattern** - Use HttpRequestValue builder for complex requests

## Installation

The HTTP plugin is included in the SidusAI framework. Ensure you have the required dependencies:

```bash
pip install requests>=2.31.0
```

Or install the full framework:

```bash
pip install git+https://github.com/sidus-ai/sidus-ai-core.git
```

## Usage

### Basic Usage with HttpAgent

```python
import sidusai.plugins.http as http

# Create an HTTP agent
agent = http.HttpAgent(
    base_url='https://api.example.com'
)

# Build the agent
agent.application_build()

# Make a GET request
def handle_response(value: http.HttpResponseValue):
    if value.is_success():
        data = value.json()
        print(f"Response: {data}")
    else:
        print(f"Error: {value.error}")

agent.get('/endpoint', handler=handle_response)
```

### Using HttpPlugin with Custom Agent

```python
import sidusai as sai
import sidusai.plugins.http as http

# Create custom agent
agent = sai.Agent('my_agent')

# Apply HTTP plugin
http_plugin = http.HttpPlugin(
    base_url='https://api.example.com',
    default_headers={'Authorization': 'Bearer token'},
    timeout=30
)
http_plugin.apply_plugin(agent)

# Build and use
agent.application_build()
```

### Builder Pattern for Complex Requests

```python
request = http.HttpRequestValue() \
    .with_url('https://api.example.com/data') \
    .with_method('POST') \
    .with_json({'key': 'value'}) \
    .with_header('Authorization', 'Bearer token') \
    .with_params({'filter': 'active'}) \
    .with_timeout(60)

agent.send_request(request, handle_response)
```

## Configuration Options

### HttpAgent / HttpPlugin Parameters

- **base_url**: Optional base URL prepended to all requests
- **default_headers**: Headers included in every request
- **timeout**: Default timeout in seconds (default: 30)
- **verify_ssl**: Whether to verify SSL certificates (default: True)

### HttpRequestValue Methods

- `with_url(url)`: Set the request URL
- `with_method(method)`: Set HTTP method (GET, POST, etc.)
- `with_headers(headers)`: Add multiple headers
- `with_header(key, value)`: Add a single header
- `with_params(params)`: Add query parameters
- `with_param(key, value)`: Add a single query parameter
- `with_body(body)`: Set raw request body
- `with_json(data)`: Set JSON request body
- `with_timeout(seconds)`: Set request timeout

### HttpResponseValue Methods

- `is_success()`: Check if status is 2xx
- `is_error()`: Check if there was an error
- `json()`: Parse response body as JSON
- `text()`: Get response body as text
- `get_header(key)`: Get a specific header value

## Running the Sample

```bash
cd samples/http
python main.py
```

The sample uses [JSONPlaceholder](https://jsonplaceholder.typicode.com), a free fake REST API for testing, so no authentication is required.

## Expected Output

The sample will execute all 9 examples and display:

- Request method and URL
- Response status code
- Parsed response data
- Error handling demonstrations

Each example is clearly separated with visual dividers for easy reading.

## Error Handling

The plugin handles various error scenarios:

```python
def handle_response(value: http.HttpResponseValue):
    if value.is_error():
        if value.status_code == 404:
            print("Resource not found")
        elif value.status_code >= 500:
            print("Server error")
        elif value.error:
            print(f"Request failed: {value.error}")
    else:
        # Process successful response
        data = value.json()
```

## Advanced Usage

### Chaining Requests

```python
def handle_first_response(value: http.HttpResponseValue):
    if value.is_success():
        data = value.json()
        # Use data from first request in second request
        agent.post(
            '/endpoint',
            json_data={'id': data['id']},
            handler=handle_second_response
        )
```

### Custom Skills

You can create custom skills that use HTTP requests:

```python
from sidusai.plugins.http.values import HttpRequestValue, HttpResponseValue
from sidusai.plugins.http.components import HttpClientComponent

def my_custom_skill(value: HttpRequestValue, 
                   client: HttpClientComponent) -> HttpResponseValue:
    # Add custom logic before request
    value.with_header('X-Custom', 'MyValue')
    
    # Execute request
    response = client.request(value)
    
    # Add custom logic after request
    if response.is_success():
        # Process response
        pass
    
    return response
```

## API Reference

See the [SidusAI documentation](https://github.com/sidus-ai/sidus-ai-core) for complete API reference.

## License

Apache License 2.0 - See LICENSE file for details.
