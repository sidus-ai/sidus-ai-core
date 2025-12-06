"""
SidusAI HTTP Plugin - Comprehensive Sample

This sample demonstrates all features of the HTTP plugin including:
- GET, POST, PUT, DELETE, PATCH requests
- Query parameters and custom headers
- JSON request/response handling
- Error handling
- Response processing
"""

import sidusai as sai
import sidusai.plugins.http as http
import time


def print_separator(title: str):
    """Print a visual separator for better output readability"""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}\n")


# ============================================================================
# Example 1: Simple GET Request
# ============================================================================

def handle_get_response(value: http.HttpResponseValue):
    """Handler for GET request response"""
    print_separator("Example 1: GET Request")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        print(f"✓ URL: {value.url}")
        
        # Parse JSON response
        data = value.json()
        if data:
            print(f"✓ Post ID: {data.get('id')}")
            print(f"✓ Title: {data.get('title')}")
            print(f"✓ Body: {data.get('body')[:100]}...")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 2: POST Request with JSON Body
# ============================================================================

def handle_post_response(value: http.HttpResponseValue):
    """Handler for POST request response"""
    print_separator("Example 2: POST Request with JSON")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        
        data = value.json()
        if data:
            print(f"✓ Created Post ID: {data.get('id')}")
            print(f"✓ Title: {data.get('title')}")
            print(f"✓ Body: {data.get('body')}")
            print(f"✓ User ID: {data.get('userId')}")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 3: PUT Request to Update Resource
# ============================================================================

def handle_put_response(value: http.HttpResponseValue):
    """Handler for PUT request response"""
    print_separator("Example 3: PUT Request to Update")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        
        data = value.json()
        if data:
            print(f"✓ Updated Post ID: {data.get('id')}")
            print(f"✓ New Title: {data.get('title')}")
            print(f"✓ New Body: {data.get('body')}")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 4: DELETE Request
# ============================================================================

def handle_delete_response(value: http.HttpResponseValue):
    """Handler for DELETE request response"""
    print_separator("Example 4: DELETE Request")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        print(f"✓ Resource deleted successfully")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 5: GET Request with Query Parameters
# ============================================================================

def handle_get_with_params_response(value: http.HttpResponseValue):
    """Handler for GET request with query parameters"""
    print_separator("Example 5: GET with Query Parameters")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        print(f"✓ URL: {value.url}")
        
        data = value.json()
        if data and isinstance(data, list):
            print(f"✓ Found {len(data)} posts for user 1")
            for post in data[:3]:  # Show first 3
                print(f"  - Post {post.get('id')}: {post.get('title')[:50]}...")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 6: Request with Custom Headers
# ============================================================================

def handle_custom_headers_response(value: http.HttpResponseValue):
    """Handler for request with custom headers"""
    print_separator("Example 6: Request with Custom Headers")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        print(f"✓ Content-Type: {value.get_header('Content-Type')}")
        
        data = value.json()
        if data:
            print(f"✓ Successfully fetched post with custom headers")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 7: PATCH Request for Partial Update
# ============================================================================

def handle_patch_response(value: http.HttpResponseValue):
    """Handler for PATCH request response"""
    print_separator("Example 7: PATCH Request for Partial Update")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        
        data = value.json()
        if data:
            print(f"✓ Patched Post ID: {data.get('id')}")
            print(f"✓ Updated Title: {data.get('title')}")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Example 8: Error Handling - 404 Not Found
# ============================================================================

def handle_error_response(value: http.HttpResponseValue):
    """Handler for error response"""
    print_separator("Example 8: Error Handling (404)")
    
    if value.is_error():
        print(f"✓ Correctly handled error")
        print(f"✓ Status: {value.status_code}")
        print(f"✓ This demonstrates proper error handling")
    else:
        print(f"✗ Expected error but got success")


# ============================================================================
# Example 9: Using HttpRequestValue Builder Pattern
# ============================================================================

def handle_builder_response(value: http.HttpResponseValue):
    """Handler for builder pattern request"""
    print_separator("Example 9: Builder Pattern Request")
    
    if value.is_success():
        print(f"✓ Status: {value.status_code}")
        print(f"✓ Successfully used builder pattern")
        
        data = value.json()
        if data and isinstance(data, list):
            print(f"✓ Fetched {len(data)} comments")
            for comment in data[:2]:  # Show first 2
                print(f"  - {comment.get('name')[:50]}...")
    else:
        print(f"✗ Error: {value.error}")


# ============================================================================
# Main Execution
# ============================================================================

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  SidusAI HTTP Plugin - Comprehensive Demo")
    print("  Testing all HTTP methods and features")
    print("=" * 60)
    
    # Create HTTP agent with base URL
    agent = http.HttpAgent(
        base_url='https://jsonplaceholder.typicode.com'
    )
    
    # Build the agent application
    agent.application_build()
    
    # Example 1: Simple GET request
    agent.get(
        url='/posts/1',
        handler=handle_get_response
    )
    time.sleep(1)  # Wait for async execution
    
    # Example 2: POST request with JSON body
    agent.post(
        url='/posts',
        json_data={
            'title': 'SidusAI HTTP Plugin Test',
            'body': 'This is a test post created by the SidusAI HTTP plugin',
            'userId': 1
        },
        handler=handle_post_response
    )
    time.sleep(1)
    
    # Example 3: PUT request to update
    agent.put(
        url='/posts/1',
        json_data={
            'id': 1,
            'title': 'Updated Title via SidusAI',
            'body': 'Updated body content',
            'userId': 1
        },
        handler=handle_put_response
    )
    time.sleep(1)
    
    # Example 4: DELETE request
    agent.delete(
        url='/posts/1',
        handler=handle_delete_response
    )
    time.sleep(1)
    
    # Example 5: GET with query parameters
    agent.get(
        url='/posts',
        params={'userId': '1'},
        handler=handle_get_with_params_response
    )
    time.sleep(1)
    
    # Example 6: Request with custom headers
    agent.get(
        url='/posts/1',
        headers={
            'X-Custom-Header': 'SidusAI-Test',
            'Accept': 'application/json'
        },
        handler=handle_custom_headers_response
    )
    time.sleep(1)
    
    # Example 7: PATCH request
    agent.patch(
        url='/posts/1',
        json_data={
            'title': 'Partially Updated Title'
        },
        handler=handle_patch_response
    )
    time.sleep(1)
    
    # Example 8: Error handling - 404
    agent.get(
        url='/posts/99999',  # Non-existent resource
        handler=handle_error_response
    )
    time.sleep(1)
    
    # Example 9: Using builder pattern with HttpRequestValue
    request = http.HttpRequestValue() \
        .with_url('https://jsonplaceholder.typicode.com/comments') \
        .with_method('GET') \
        .with_params({'postId': '1'}) \
        .with_header('Accept', 'application/json')
    
    agent.send_request(request, handle_builder_response)
    time.sleep(1)
    
    print_separator("Demo Complete")
    print("All HTTP plugin features demonstrated successfully!")
    print("\nNote: This demo uses JSONPlaceholder (https://jsonplaceholder.typicode.com)")
    print("which is a free fake REST API for testing and prototyping.\n")
    
    # Give time for all async operations to complete
    time.sleep(2)
