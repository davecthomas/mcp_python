# Implementation Plan

- [x] 1. Set up project structure and dependencies
  - Create directory structure following FastMCP best practices
  - Set up pyproject.toml with dependencies (fastmcp, pydantic, hypothesis for testing)
  - Create __init__.py files for package structure
  - Set up .env.example with configuration variables
  - _Requirements: 11.1, 11.2, 11.4_

- [ ] 2. Implement data layer components
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 2.1 Create Pydantic models for data structures
  - Define SearchResult, TopicResponse, CategoryInfo, ErrorResponse, SuccessResponse models
  - Add validation rules for each model
  - _Requirements: 5.4_

- [x] 2.2 Implement KnowledgeBaseLoader class
  - Create load() method to read JSON file
  - Implement validate_schema() method for JSON structure validation
  - Add error handling for missing files and malformed JSON
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [x]* 2.3 Write property test for JSON validation
  - **Property 11: JSON validation correctness**
  - **Validates: Requirements 5.4**

- [x] 2.4 Implement KnowledgeBaseCache class
  - Create __init__ method to initialize cache with loaded data
  - Implement get_all_categories() method
  - Implement get_category() method
  - Implement get_topic() method
  - Implement get_all_data() method
  - _Requirements: 5.5_

- [x]* 2.5 Write property test for cache consistency
  - **Property 12: Cache consistency**
  - **Validates: Requirements 5.5**

- [ ] 3. Implement business logic layer
  - _Requirements: 1.1, 1.2, 1.4, 1.5, 2.1, 2.2, 3.1, 3.2, 3.3, 4.1_

- [x] 3.1 Implement SearchEngine class
  - Create __init__ method with cache dependency
  - Implement search() method with keyword matching
  - Implement _match_keyword() for case-insensitive matching
  - Implement _calculate_relevance() for result ranking
  - _Requirements: 1.1, 1.4, 1.5_

- [x]* 3.2 Write property test for search completeness
  - **Property 1: Search completeness and correctness**
  - **Validates: Requirements 1.1**

- [x]* 3.3 Write property test for multi-keyword search
  - **Property 2: Multi-keyword OR semantics**
  - **Validates: Requirements 1.4**

- [x]* 3.4 Write property test for case-insensitive search
  - **Property 3: Case-insensitive search consistency**
  - **Validates: Requirements 1.5**

- [x] 3.5 Implement RetrievalService class
  - Create __init__ method with cache dependency
  - Implement get_topic_by_name() method
  - Implement get_category_topics() method
  - Implement list_all_topics() method
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 3.3, 4.1_

- [x]* 3.6 Write property test for topic retrieval completeness
  - **Property 4: Topic retrieval completeness**
  - **Validates: Requirements 2.1**

- [x]* 3.7 Write property test for multi-category topic retrieval
  - **Property 5: Multi-category topic retrieval**
  - **Validates: Requirements 2.2**

- [x]* 3.8 Write property test for category listing
  - **Property 7: Category listing completeness**
  - **Validates: Requirements 3.1**

- [x]* 3.9 Write property test for topic listing
  - **Property 8: Topic listing completeness**
  - **Validates: Requirements 3.2, 3.4**

- [x]* 3.10 Write property test for structure consistency
  - **Property 9: Structure round-trip consistency**
  - **Validates: Requirements 3.3**

- [x]* 3.11 Write property test for category retrieval
  - **Property 10: Category retrieval completeness**
  - **Validates: Requirements 4.1, 4.2, 4.3**

- [x] 3.12 Implement FormattingService class
  - Create format_search_results() static method
  - Create format_topic() static method
  - Create format_code_example() static method with syntax highlighting
  - Create format_error() static method
  - _Requirements: 2.5, 6.1, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4_

- [x]* 3.13 Write property test for code formatting preservation
  - **Property 6: Code formatting preservation**
  - **Validates: Requirements 2.5, 7.2**

- [x]* 3.14 Write property test for response structure consistency
  - **Property 15: Response structure consistency**
  - **Validates: Requirements 7.1**

- [x]* 3.15 Write property test for error message safety
  - **Property 14: Error message safety**
  - **Validates: Requirements 6.4**

- [ ] 4. Implement MCP server with tools
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 4.1 Create main server.py with FastMCP initialization
  - Import FastMCP and create server instance
  - Initialize data layer components (loader, cache)
  - Initialize business logic components (search engine, retrieval service, formatter)
  - Add error handling for startup failures
  - _Requirements: 5.1, 5.2, 5.3_

- [x] 4.2 Implement search_practices tool
  - Create @mcp.tool() decorated function
  - Accept keywords parameter (comma-separated string)
  - Call SearchEngine.search() and format results
  - Handle empty results and errors
  - _Requirements: 8.1, 1.1, 1.2, 1.3, 1.4, 1.5_

- [x]* 4.3 Write property test for invalid parameter handling
  - **Property 13: Invalid parameter error handling**
  - **Validates: Requirements 6.1, 6.3**

- [x] 4.4 Implement get_topic tool
  - Create @mcp.tool() decorated function
  - Accept topic_name and optional category parameters
  - Call RetrievalService.get_topic_by_name() and format results
  - Handle not found errors
  - _Requirements: 8.2, 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 4.5 Implement list_categories tool
  - Create @mcp.tool() decorated function
  - Call cache.get_all_categories() and format results
  - _Requirements: 8.3, 3.1_

- [x] 4.6 Implement get_category tool
  - Create @mcp.tool() decorated function
  - Accept category_name parameter
  - Call RetrievalService.get_category_topics() and format results
  - Handle not found errors
  - _Requirements: 8.4, 4.1, 4.2, 4.3, 4.5_

- [x] 4.7 Implement list_all_topics tool
  - Create @mcp.tool() decorated function
  - Call RetrievalService.list_all_topics() and format results
  - _Requirements: 8.5, 3.3, 3.4_

- [x]* 4.8 Write property test for search result metadata
  - **Property 16: Search result metadata completeness**
  - **Validates: Requirements 7.3, 7.4**

- [x]* 4.9 Write property test for response size limiting
  - **Property 17: Response size limiting**
  - **Validates: Requirements 7.5**

- [ ] 5. Implement MCP resources
  - _Requirements: 9.1, 9.2, 9.4_

- [x] 5.1 Implement catalog resource
  - Create @mcp.resource("bestpractices://catalog") decorated function
  - Return complete best practices catalog
  - Format for AI consumption
  - _Requirements: 9.1_

- [x] 5.2 Implement category resources
  - Create @mcp.resource("bestpractices://category/{category_name}") decorated function
  - Return category-specific practices
  - Handle dynamic category names
  - _Requirements: 9.2_

- [x]* 5.3 Write property test for category resource availability
  - **Property 18: Resource availability for categories**
  - **Validates: Requirements 9.2**

- [x] 5.4 Implement topic resources
  - Create @mcp.resource("bestpractices://topic/{category}/{topic_name}") decorated function
  - Return topic-specific content
  - Handle dynamic category and topic names
  - _Requirements: 9.4_

- [x]* 5.5 Write property test for topic resource availability
  - **Property 19: Resource availability for topics**
  - **Validates: Requirements 9.4**

- [ ] 6. Implement MCP prompts
  - _Requirements: 10.1, 10.2, 10.3, 10.4_

- [x] 6.1 Implement review_code prompt
  - Create @mcp.prompt() decorated function
  - Accept code snippet and optional focus_area parameters
  - Retrieve relevant best practices from knowledge base
  - Generate review prompt with best practices context
  - _Requirements: 10.1, 10.3_

- [x] 6.2 Implement suggest_improvements prompt
  - Create @mcp.prompt() decorated function
  - Accept code snippet and category parameters
  - Retrieve category-specific best practices
  - Generate improvement suggestions prompt
  - _Requirements: 10.2, 10.3_

- [x] 6.3 Implement explain_practice prompt
  - Create @mcp.prompt() decorated function
  - Accept topic_name parameter
  - Retrieve topic details with examples
  - Generate explanation prompt
  - _Requirements: 10.4, 10.3_

- [x]* 6.4 Write property test for prompt context inclusion
  - **Property 20: Prompt context inclusion**
  - **Validates: Requirements 10.3**

- [ ] 7. Create configuration files and documentation
  - _Requirements: 11.3, 11.5, 12.1, 12.2, 12.3, 12.5_

- [x] 7.1 Create example Kiro IDE configuration
  - Create config/kiro_mcp.json with example configuration
  - Include environment variable examples
  - Add comments explaining each field
  - _Requirements: 11.5_

- [x] 7.2 Create example Claude Desktop configuration
  - Create config/claude_desktop_config.json with example configuration
  - Use absolute paths in examples
  - Add comments explaining macOS-specific requirements
  - _Requirements: 12.1, 12.2, 12.3_

- [x] 7.3 Write comprehensive README
  - Add overview and features section
  - Add installation instructions via uvx
  - Add Kiro IDE configuration section with example
  - Add Claude Desktop configuration section with macOS path
  - Add usage examples for each tool
  - Add troubleshooting section for both Kiro and Claude Desktop
  - Add development setup instructions
  - _Requirements: 11.3, 12.1, 12.2, 12.3, 12.5_

- [x] 7.4 Create pyproject.toml entry point
  - Define [project.scripts] section
  - Create entry point for bestpractices-mcp-server command
  - _Requirements: 11.1, 11.2_

- [x] 8. Final checkpoint - Ensure all tests pass
  - Run all unit tests
  - Run all property-based tests
  - Verify server starts successfully
  - Test with MCP inspector if available
  - Ask the user if questions arise
