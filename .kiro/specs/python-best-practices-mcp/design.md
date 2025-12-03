# Design Document

## Overview

The Python Best Practices MCP Server is a FastMCP-based service that provides AI assistants with access to curated Python coding standards and guidelines. The server exposes tools for querying best practices, resources for proactive reference, and prompts for contextual guidance. The knowledge base is loaded from a JSON file and cached in memory for fast retrieval.

The server follows a layered architecture with clear separation between data loading, business logic, and MCP interface layers. All operations are designed to be fast, returning results in under 100ms for typical queries.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AI Assistant (Kiro)                   │
└────────────────────┬────────────────────────────────────┘
                     │ MCP Protocol
┌────────────────────▼────────────────────────────────────┐
│                  MCP Server Layer                        │
│  ┌──────────┐  ┌───────────┐  ┌──────────────┐        │
│  │  Tools   │  │ Resources │  │   Prompts    │        │
│  └────┬─────┘  └─────┬─────┘  └──────┬───────┘        │
└───────┼──────────────┼────────────────┼────────────────┘
        │              │                │
┌───────▼──────────────▼────────────────▼────────────────┐
│              Business Logic Layer                       │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐  │
│  │   Search     │  │  Retrieval   │  │  Formatting │  │
│  │   Engine     │  │   Service    │  │   Service   │  │
│  └──────────────┘  └──────────────┘  └─────────────┘  │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│                  Data Layer                             │
│  ┌──────────────────────────────────────────────────┐  │
│  │         In-Memory Knowledge Base Cache           │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│         JSON File (python_best_practices.json)         │
└────────────────────────────────────────────────────────┘
```

### Component Responsibilities

1. **MCP Server Layer**: Exposes FastMCP decorators (@mcp.tool, @mcp.resource, @mcp.prompt) and handles protocol communication
2. **Business Logic Layer**: Implements search, retrieval, and formatting logic
3. **Data Layer**: Manages knowledge base loading, validation, and caching
4. **JSON File**: Persistent storage of best practices data

## Components and Interfaces

### 1. Data Layer Components

#### KnowledgeBaseLoader
Responsible for loading and validating the JSON file.

```python
class KnowledgeBaseLoader:
    def load(self, file_path: str) -> dict:
        """Load and validate best practices from JSON file."""
        
    def validate_schema(self, data: dict) -> bool:
        """Validate JSON structure matches expected schema."""
```

#### KnowledgeBaseCache
In-memory cache for fast retrieval.

```python
class KnowledgeBaseCache:
    def __init__(self, data: dict):
        """Initialize cache with loaded data."""
        
    def get_all_categories(self) -> List[str]:
        """Return list of all category names."""
        
    def get_category(self, category: str) -> Optional[dict]:
        """Return all topics in a category."""
        
    def get_topic(self, category: str, topic: str) -> Optional[dict]:
        """Return specific topic details."""
        
    def get_all_data(self) -> dict:
        """Return complete knowledge base."""
```

### 2. Business Logic Components

#### SearchEngine
Implements keyword-based search across the knowledge base.

```python
class SearchEngine:
    def __init__(self, cache: KnowledgeBaseCache):
        """Initialize with knowledge base cache."""
        
    def search(self, keywords: List[str]) -> List[SearchResult]:
        """Search for best practices matching keywords."""
        
    def _match_keyword(self, text: str, keyword: str) -> bool:
        """Case-insensitive keyword matching."""
        
    def _calculate_relevance(self, item: dict, keywords: List[str]) -> float:
        """Calculate relevance score for ranking results."""
```

#### RetrievalService
Handles retrieval of specific topics and categories.

```python
class RetrievalService:
    def __init__(self, cache: KnowledgeBaseCache):
        """Initialize with knowledge base cache."""
        
    def get_topic_by_name(self, topic_name: str, category: Optional[str] = None) -> List[dict]:
        """Retrieve topic(s) by name, optionally filtered by category."""
        
    def get_category_topics(self, category: str) -> dict:
        """Retrieve all topics in a category."""
        
    def list_all_topics(self) -> dict:
        """Return structured overview of all topics."""
```

#### FormattingService
Formats responses for AI consumption.

```python
class FormattingService:
    @staticmethod
    def format_search_results(results: List[SearchResult]) -> dict:
        """Format search results as structured JSON."""
        
    @staticmethod
    def format_topic(topic: dict, category: str, topic_name: str) -> dict:
        """Format topic details with metadata."""
        
    @staticmethod
    def format_code_example(code: str) -> str:
        """Format code with syntax highlighting markers."""
        
    @staticmethod
    def format_error(error_type: str, message: str, suggestion: str = None) -> dict:
        """Format error response with helpful information."""
```

### 3. MCP Server Layer

#### Tools
Five tools exposed via @mcp.tool() decorator:

1. **search_practices(keywords: str)**: Search by keywords (comma-separated)
2. **get_topic(topic_name: str, category: Optional[str])**: Get specific topic
3. **list_categories()**: List all categories
4. **get_category(category_name: str)**: Get all topics in category
5. **list_all_topics()**: Get complete structure

#### Resources
Three resource types exposed via @mcp.resource() decorator:

1. **bestpractices://catalog**: Complete best practices catalog
2. **bestpractices://category/{category_name}**: Category-specific practices
3. **bestpractices://topic/{category}/{topic_name}**: Specific topic

#### Prompts
Three prompts exposed via @mcp.prompt() decorator:

1. **review_code(code: str, focus_area: Optional[str])**: Review code against best practices
2. **suggest_improvements(code: str, category: str)**: Suggest specific improvements
3. **explain_practice(topic_name: str)**: Explain a best practice with examples

## Data Models

### SearchResult
```python
@dataclass
class SearchResult:
    category: str
    topic: str
    description: str
    examples: dict
    relevance_score: float
    matched_keywords: List[str]
```

### TopicResponse
```python
@dataclass
class TopicResponse:
    category: str
    topic: str
    description: str
    examples: dict
    metadata: dict  # Contains source info, last updated, etc.
```

### CategoryInfo
```python
@dataclass
class CategoryInfo:
    name: str
    description: str
    topic_count: int
    topics: List[str]
```

### ErrorResponse
```python
@dataclass
class ErrorResponse:
    success: bool = False
    error_type: str
    message: str
    suggestion: Optional[str] = None
```

### SuccessResponse
```python
@dataclass
class SuccessResponse:
    success: bool = True
    data: Any
    metadata: Optional[dict] = None
```

## Data Flow

### Tool Invocation Flow
```
AI Assistant → MCP Tool → Business Logic → Data Cache → Response Formatting → AI Assistant
```

### Resource Access Flow
```
AI Assistant → MCP Resource → Data Cache → Response Formatting → AI Assistant
```

### Prompt Invocation Flow
```
AI Assistant → MCP Prompt → Retrieval Service → Template Rendering → AI Assistant
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Search completeness and correctness
*For any* keyword and knowledge base, all returned search results should contain the keyword (case-insensitive), and no items in the knowledge base that contain the keyword should be missing from results.
**Validates: Requirements 1.1**

### Property 2: Multi-keyword OR semantics
*For any* set of keywords, all returned search results should match at least one of the provided keywords.
**Validates: Requirements 1.4**

### Property 3: Case-insensitive search consistency
*For any* keyword, searching with different case variations (uppercase, lowercase, mixed) should return identical result sets.
**Validates: Requirements 1.5**

### Property 4: Topic retrieval completeness
*For any* valid topic name in the knowledge base, retrieving that topic should return all associated data including description and all examples.
**Validates: Requirements 2.1, 2.4**

### Property 5: Multi-category topic retrieval
*For any* topic name that exists in multiple categories, retrieving that topic should return all instances with their respective category context.
**Validates: Requirements 2.2**

### Property 6: Code formatting preservation
*For any* code example in the knowledge base, the formatted output should preserve all indentation, line breaks, and structure from the original.
**Validates: Requirements 2.5, 7.2**

### Property 7: Category listing completeness
*For any* knowledge base structure, listing categories should return exactly all top-level category keys with no additions or omissions.
**Validates: Requirements 3.1**

### Property 8: Topic listing completeness
*For any* valid category, listing topics should return all topic names within that category with their descriptions.
**Validates: Requirements 3.2, 3.4**

### Property 9: Structure round-trip consistency
*For any* knowledge base, requesting the complete structure should return a hierarchical representation that matches the original loaded data structure.
**Validates: Requirements 3.3**

### Property 10: Category retrieval completeness
*For any* valid category, retrieving that category should return all topics with their complete content including nested structures.
**Validates: Requirements 4.1, 4.2, 4.3**

### Property 11: JSON validation correctness
*For any* JSON structure, the validation function should correctly identify whether it matches the expected schema (valid schemas pass, invalid schemas fail).
**Validates: Requirements 5.4**

### Property 12: Cache consistency
*For any* data loaded from JSON, the cached version should be identical to the original loaded data.
**Validates: Requirements 5.5**

### Property 13: Invalid parameter error handling
*For any* invalid tool parameter, the server should return a structured error response containing error type, message, and validation details.
**Validates: Requirements 6.1, 6.3**

### Property 14: Error message safety
*For any* error response, the message should not contain internal implementation details such as file paths, stack traces, or variable names.
**Validates: Requirements 6.4**

### Property 15: Response structure consistency
*For any* successful response, the JSON structure should contain consistent field names (success, data, metadata) across all tools.
**Validates: Requirements 7.1**

### Property 16: Search result metadata completeness
*For any* search result set with multiple items, each result should include metadata fields for category, topic, and relevance score.
**Validates: Requirements 7.3, 7.4**

### Property 17: Response size limiting
*For any* query that would return excessive data, the response should be truncated or paginated to stay within a maximum size limit.
**Validates: Requirements 7.5**

### Property 18: Resource availability for categories
*For any* category in the knowledge base, a corresponding resource at "bestpractices://category/{category_name}" should be accessible.
**Validates: Requirements 9.2**

### Property 19: Resource availability for topics
*For any* topic in the knowledge base, a corresponding resource at "bestpractices://topic/{category}/{topic_name}" should be accessible.
**Validates: Requirements 9.4**

### Property 20: Prompt context inclusion
*For any* prompt invocation, the generated prompt should include relevant best practices content from the knowledge base.
**Validates: Requirements 10.3**

## Error Handling

### Error Categories

1. **Validation Errors**: Invalid input parameters, malformed requests
2. **Not Found Errors**: Requested topic/category doesn't exist
3. **Data Loading Errors**: JSON file missing, malformed, or invalid schema
4. **Internal Errors**: Unexpected exceptions during processing

### Error Response Format

All errors follow a consistent structure:

```python
{
    "success": false,
    "error_type": "ValidationError" | "NotFoundError" | "DataLoadingError" | "InternalError",
    "message": "Human-readable error description",
    "suggestion": "Optional suggestion for fixing the error",
    "details": {}  # Optional additional context
}
```

### Error Handling Strategy

1. **Input Validation**: Validate all parameters before processing using Pydantic models
2. **Graceful Degradation**: Return partial results when possible rather than failing completely
3. **Logging**: Log all errors with appropriate severity levels
4. **User-Friendly Messages**: Never expose internal details; provide actionable guidance
5. **Fail Fast**: Fail at startup if critical resources (JSON file) are unavailable

### Specific Error Scenarios

- **Missing JSON File**: Log error and exit with code 1 at startup
- **Malformed JSON**: Log error with line number and exit with code 1 at startup
- **Invalid Schema**: Log validation errors and exit with code 1 at startup
- **Topic Not Found**: Return NotFoundError with suggestions for similar topics
- **Category Not Found**: Return NotFoundError with list of valid categories
- **Invalid Keywords**: Return ValidationError with parameter requirements
- **Empty Search Results**: Return success with empty data array and helpful message

## Testing Strategy

### Unit Testing

Unit tests will verify specific functionality of individual components:

- **KnowledgeBaseLoader**: Test loading valid JSON, handling malformed JSON, handling missing files
- **SearchEngine**: Test keyword matching, relevance scoring, case-insensitivity
- **RetrievalService**: Test topic retrieval, category retrieval, handling non-existent items
- **FormattingService**: Test response formatting, code formatting, error formatting
- **Tool Functions**: Test each MCP tool with valid and invalid inputs
- **Resource Functions**: Test each MCP resource returns expected content
- **Prompt Functions**: Test each MCP prompt generates appropriate output

### Property-Based Testing

Property-based tests will verify universal properties across many randomly generated inputs using the Hypothesis library for Python. Each property test will run a minimum of 100 iterations.

**Property Test Implementation Requirements**:
- Use Hypothesis library for property-based testing
- Configure each test to run minimum 100 iterations
- Tag each test with format: `# Feature: python-best-practices-mcp, Property {number}: {property_text}`
- Each correctness property must be implemented by a single property-based test

**Key Property Tests**:
- Search completeness across random keywords and knowledge bases
- Case-insensitive consistency across random case variations
- Retrieval completeness across random topic selections
- Structure preservation across random data transformations
- Error handling consistency across random invalid inputs

### Integration Testing

Integration tests will verify end-to-end functionality:

- Server startup and initialization
- Tool invocation through MCP protocol
- Resource access through MCP protocol
- Prompt invocation through MCP protocol
- Error propagation through all layers

### Test Data Strategy

- **Real Data**: Use actual python_best_practices.json for integration tests
- **Synthetic Data**: Generate random knowledge base structures for property tests
- **Edge Cases**: Create minimal and maximal data sets for boundary testing
- **Invalid Data**: Create malformed JSON and invalid schemas for error testing

## Implementation Notes

### Performance Considerations

1. **In-Memory Caching**: All data loaded at startup and cached in memory
2. **Search Optimization**: Use efficient string matching algorithms (consider using regex compilation)
3. **Response Size**: Implement pagination or truncation for large result sets
4. **Lazy Loading**: Consider lazy loading for resources if memory becomes a concern

### Security Considerations

1. **Input Sanitization**: Validate and sanitize all user inputs
2. **Error Message Safety**: Never expose file paths, stack traces, or internal state
3. **Resource Limits**: Implement limits on search result sizes to prevent DoS
4. **JSON Validation**: Strictly validate JSON schema to prevent injection attacks

### Extensibility Considerations

1. **Plugin Architecture**: Design to allow additional best practice categories
2. **Custom Formatters**: Allow custom formatting for different output types
3. **Search Algorithms**: Abstract search to allow different implementations
4. **Data Sources**: Design to potentially support multiple data sources beyond JSON

### Dependencies

- **fastmcp**: Core MCP server framework (>=0.1.0)
- **pydantic**: Data validation and settings management (>=2.0.0)
- **hypothesis**: Property-based testing (>=6.0.0, dev dependency)
- **pytest**: Unit testing framework (>=7.0.0, dev dependency)

### Configuration

The server will support configuration through environment variables:

- `BEST_PRACTICES_JSON_PATH`: Path to JSON file (default: "data/python_best_practices.json")
- `MAX_SEARCH_RESULTS`: Maximum number of search results (default: 50)
- `LOG_LEVEL`: Logging level (default: "INFO")
- `ENABLE_CACHING`: Enable/disable caching (default: true)

## Deployment

### Installation

```bash
# Install via uvx
uvx bestpractices-mcp-server

# Or install from source
pip install -e .
```

### Kiro IDE Configuration

Add to `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "python-best-practices": {
      "command": "uvx",
      "args": ["bestpractices-mcp-server"],
      "env": {
        "BEST_PRACTICES_JSON_PATH": "data/python_best_practices.json",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

### Claude Desktop Configuration (macOS)

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "python-best-practices": {
      "command": "uvx",
      "args": ["bestpractices-mcp-server"],
      "env": {
        "BEST_PRACTICES_JSON_PATH": "/absolute/path/to/data/python_best_practices.json",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

**Note**: Claude Desktop requires absolute paths for file references. Ensure the `BEST_PRACTICES_JSON_PATH` points to the full path of your JSON file.

### Project Structure

```
bestpractices_mcp_server/
├── src/
│   └── bestpractices_mcp_server/
│       ├── __init__.py
│       ├── server.py              # Main MCP server with tools/resources/prompts
│       ├── data_layer.py          # KnowledgeBaseLoader and Cache
│       ├── business_logic.py      # SearchEngine, RetrievalService, FormattingService
│       └── models.py              # Pydantic models and dataclasses
├── tests/
│   ├── __init__.py
│   ├── test_data_layer.py
│   ├── test_business_logic.py
│   ├── test_server.py
│   └── test_properties.py         # Property-based tests
├── data/
│   └── python_best_practices.json
├── config/
│   ├── kiro_mcp.json              # Example Kiro IDE configuration
│   └── claude_desktop_config.json # Example Claude Desktop configuration
├── pyproject.toml
├── README.md
└── .env.example
```

### README Documentation Requirements

The README must include:

1. **Overview**: Brief description of the MCP server and its purpose
2. **Features**: List of available tools, resources, and prompts
3. **Installation**: Step-by-step installation via uvx
4. **Configuration**:
   - Kiro IDE setup with example configuration
   - Claude Desktop setup with example configuration (macOS specific)
   - Environment variable documentation
5. **Usage Examples**: Examples of using each tool
6. **Troubleshooting**: Common issues and solutions for both Kiro and Claude Desktop
7. **Development**: Instructions for local development and testing
