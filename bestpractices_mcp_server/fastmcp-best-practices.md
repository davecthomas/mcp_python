---
inclusion: always
---

# FastMCP Development Best Practices & Guide

This steering document provides best practices and development guidelines for creating MCP (Model Context Protocol) servers using FastMCP.

## Overview

FastMCP is a Python framework that simplifies building MCP servers. It provides decorators and utilities to quickly expose tools, resources, and prompts to AI assistants.

## Project Structure

```
your-mcp-server/
├── src/
│   └── your_server/
│       ├── __init__.py
│       └── server.py
├── pyproject.toml
├── README.md
└── .env (optional, for configuration)
```

## Core Concepts

### 1. Server Initialization

```python
from fastmcp import FastMCP

# Create server instance with descriptive name
mcp = FastMCP("Your Server Name")
```

### 2. Tools (Functions)

Tools are functions that the AI can call to perform actions:

```python
@mcp.tool()
def tool_name(param: str) -> str:
    """Clear, concise description of what this tool does.
    
    Args:
        param: Description of the parameter
        
    Returns:
        Description of return value
    """
    return result
```

**Best Practices for Tools:**
- Use clear, descriptive function names (snake_case)
- Always include comprehensive docstrings
- Use type hints for all parameters and return values
- Keep tools focused on a single responsibility
- Handle errors gracefully with try/except blocks
- Return structured data when possible (dicts, lists)
- Validate input parameters
- Use Pydantic models for complex parameters

### 3. Resources

Resources provide data that can be read by the AI:

```python
@mcp.resource("resource://type/identifier")
def get_resource() -> str:
    """Description of the resource."""
    return "Resource content"
```

**Best Practices for Resources:**
- Use clear URI schemes (resource://category/name)
- Keep resource content focused and relevant
- Update resources dynamically when needed
- Consider caching for expensive operations

### 4. Prompts

Prompts are reusable templates for common AI interactions:

```python
@mcp.prompt()
def prompt_name(context: str) -> str:
    """Description of the prompt template."""
    return f"Prompt template with {context}"
```

## Development Best Practices

### Error Handling

Always wrap operations in try/except blocks:

```python
@mcp.tool()
def safe_operation(input: str) -> dict:
    """Safely performs an operation."""
    try:
        result = perform_operation(input)
        return {"success": True, "data": result}
    except ValueError as e:
        return {"success": False, "error": f"Invalid input: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}
```

### Input Validation

Validate inputs before processing:

```python
from pydantic import BaseModel, Field

class ToolInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    count: int = Field(..., ge=1, le=1000)

@mcp.tool()
def validated_tool(input: ToolInput) -> str:
    """Tool with validated input."""
    return f"Processing {input.name} {input.count} times"
```

### Logging

Use proper logging for debugging:

```python
import logging

logger = logging.getLogger(__name__)

@mcp.tool()
def logged_operation(param: str) -> str:
    """Operation with logging."""
    logger.info(f"Starting operation with param: {param}")
    try:
        result = process(param)
        logger.info("Operation completed successfully")
        return result
    except Exception as e:
        logger.error(f"Operation failed: {str(e)}")
        raise
```

### Configuration Management

Use environment variables for configuration:

```python
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL", "https://default.api.com")

@mcp.tool()
def api_call(endpoint: str) -> dict:
    """Makes API call using configured credentials."""
    # Use API_KEY and BASE_URL
    pass
```

### Async Operations

Use async/await for I/O-bound operations:

```python
import asyncio
import httpx

@mcp.tool()
async def fetch_data(url: str) -> dict:
    """Asynchronously fetches data from URL."""
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()
```

## Testing

### Unit Tests

Write tests for your tools:

```python
import pytest
from your_server.server import mcp

def test_tool_name():
    """Test tool functionality."""
    result = mcp.tool_name("test_input")
    assert result == expected_output

@pytest.mark.asyncio
async def test_async_tool():
    """Test async tool."""
    result = await mcp.async_tool("input")
    assert result["success"] is True
```

### Manual Testing

Test your server using the MCP inspector:

```bash
# Install inspector
npm install -g @modelcontextprotocol/inspector

# Run inspector
mcp-inspector uvx your-mcp-server
```

## Packaging & Distribution

### pyproject.toml

Configure your project properly:

```toml
[project]
name = "your-mcp-server"
version = "0.1.0"
description = "Description of your MCP server"
dependencies = [
    "fastmcp>=0.1.0",
    # other dependencies
]

[project.scripts]
your-server = "your_server.server:main"
```

### Entry Point

Provide a clean entry point:

```python
def main():
    """Main entry point for the server."""
    mcp.run()

if __name__ == "__main__":
    main()
```

## Security Best Practices

1. **Never hardcode secrets** - Use environment variables
2. **Validate all inputs** - Don't trust user input
3. **Limit resource access** - Only expose necessary functionality
4. **Rate limiting** - Implement rate limits for expensive operations
5. **Sanitize outputs** - Don't leak sensitive information in error messages

## Performance Optimization

1. **Cache expensive operations** - Use memoization or caching libraries
2. **Use async for I/O** - Don't block on network or file operations
3. **Batch operations** - Process multiple items together when possible
4. **Lazy loading** - Load resources only when needed
5. **Connection pooling** - Reuse connections for external services

## Documentation

### README.md Structure

```markdown
# Your MCP Server

Brief description of what your server does.

## Features

- Feature 1
- Feature 2

## Installation

\`\`\`bash
uvx your-mcp-server
\`\`\`

## Configuration

Environment variables needed:
- `API_KEY`: Your API key
- `BASE_URL`: Base URL for API

## Available Tools

### tool_name
Description of what the tool does and when to use it.

## Development

Instructions for local development.
```

### Tool Documentation

Each tool should have:
- Clear description in docstring
- Parameter descriptions
- Return value description
- Usage examples in comments or README

## Common Patterns

### API Wrapper Pattern

```python
class APIClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = httpx.Client()
    
    def call_api(self, endpoint: str) -> dict:
        # API logic here
        pass

api_client = APIClient(API_KEY)

@mcp.tool()
def api_tool(param: str) -> dict:
    """Wraps API functionality."""
    return api_client.call_api(f"/endpoint/{param}")
```

### State Management Pattern

```python
from typing import Dict

class ServerState:
    def __init__(self):
        self.cache: Dict[str, any] = {}
    
    def get(self, key: str) -> any:
        return self.cache.get(key)
    
    def set(self, key: str, value: any):
        self.cache[key] = value

state = ServerState()

@mcp.tool()
def stateful_operation(key: str, value: str) -> str:
    """Operation that maintains state."""
    state.set(key, value)
    return f"Stored {key}"
```

## Debugging Tips

1. **Use logging extensively** - Log inputs, outputs, and errors
2. **Test with MCP inspector** - Visual debugging of tool calls
3. **Check environment variables** - Ensure configuration is loaded
4. **Validate JSON responses** - Ensure proper serialization
5. **Monitor resource usage** - Watch for memory leaks or performance issues

## Deployment Considerations

1. **Use uvx for distribution** - Simplest deployment method
2. **Document dependencies** - Clear installation instructions
3. **Version your releases** - Use semantic versioning
4. **Provide examples** - Include usage examples in README
5. **Handle graceful shutdown** - Clean up resources on exit

## Quick Reference

### Common FastMCP Decorators

- `@mcp.tool()` - Expose a function as a tool
- `@mcp.resource(uri)` - Expose data as a resource
- `@mcp.prompt()` - Create a reusable prompt template

### Running Your Server

```bash
# Development
python -m your_server.server

# Production (via uvx)
uvx your-mcp-server

# With MCP inspector
mcp-inspector uvx your-mcp-server
```

### Kiro MCP Configuration

Add to `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "your-server": {
      "command": "uvx",
      "args": ["your-mcp-server"],
      "env": {
        "API_KEY": "your-key-here"
      }
    }
  }
}
```

## Additional Resources

- FastMCP Documentation: https://github.com/jlowin/fastmcp
- MCP Specification: https://modelcontextprotocol.io
- Example Servers: https://github.com/modelcontextprotocol/servers
