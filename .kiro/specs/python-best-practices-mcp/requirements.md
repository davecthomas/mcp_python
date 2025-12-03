# Requirements Document

## Introduction

This document specifies the requirements for a Model Context Protocol (MCP) server that provides Python coding best practices and guidelines to AI assistants. The server will expose interactive tools for searching and retrieving coding standards from a curated knowledge base covering general Python coding and FastAPI development. The target users are software developers using AI assistants like Kiro IDE or other MCP-compatible clients.

## Glossary

- **MCP Server**: A server implementing the Model Context Protocol that exposes tools, resources, and prompts to AI assistants
- **Best Practice**: A coding guideline or standard that represents recommended approaches for writing Python code
- **Category**: A top-level grouping of best practices (e.g., general_coding, fastapi_best_practices)
- **Topic**: A specific subject within a category (e.g., naming_conventions, error_handling)
- **Example**: A code snippet demonstrating a best practice
- **Knowledge Base**: The JSON file containing all best practices data
- **AI Assistant**: The client application (like Kiro IDE) that connects to the MCP server

## Requirements

### Requirement 1

**User Story:** As a developer using an AI assistant, I want to search for Python best practices by keyword, so that I can quickly find relevant coding guidelines for my current task.

#### Acceptance Criteria

1. WHEN a developer provides a search keyword THEN the MCP Server SHALL return all best practices whose topic name, description, or example keys contain the keyword
2. WHEN a search keyword matches multiple topics THEN the MCP Server SHALL return results from all matching topics with category and topic metadata
3. WHEN a search keyword has no matches THEN the MCP Server SHALL return an empty result set with a message indicating no matches were found
4. WHEN a developer provides multiple keywords THEN the MCP Server SHALL return best practices matching any of the keywords
5. THE MCP Server SHALL perform case-insensitive keyword matching

### Requirement 2

**User Story:** As a developer using an AI assistant, I want to retrieve best practices for a specific topic, so that I can get detailed guidance on a particular coding pattern.

#### Acceptance Criteria

1. WHEN a developer requests a specific topic by name THEN the MCP Server SHALL return the complete best practice including description and all examples
2. WHEN a requested topic exists in multiple categories THEN the MCP Server SHALL return all matching topics with their category context
3. WHEN a requested topic does not exist THEN the MCP Server SHALL return an error message indicating the topic was not found
4. THE MCP Server SHALL include all example code snippets in the response
5. THE MCP Server SHALL format code examples with proper syntax highlighting markers

### Requirement 3

**User Story:** As a developer using an AI assistant, I want to browse all available categories and topics, so that I can discover what best practices are available.

#### Acceptance Criteria

1. WHEN a developer requests the list of categories THEN the MCP Server SHALL return all top-level category names
2. WHEN a developer requests topics for a category THEN the MCP Server SHALL return all topic names within that category
3. WHEN a developer requests the complete structure THEN the MCP Server SHALL return a hierarchical view of all categories and their topics
4. THE MCP Server SHALL include topic descriptions in the listing
5. WHEN a requested category does not exist THEN the MCP Server SHALL return an error message

### Requirement 4

**User Story:** As a developer using an AI assistant, I want to retrieve all best practices for a specific category, so that I can learn comprehensive guidelines for a particular domain like FastAPI.

#### Acceptance Criteria

1. WHEN a developer requests a category THEN the MCP Server SHALL return all topics and their content within that category
2. THE MCP Server SHALL include all descriptions and examples for each topic in the category
3. WHEN a category contains nested examples THEN the MCP Server SHALL preserve the hierarchical structure
4. THE MCP Server SHALL format the response for readability with clear topic separations
5. WHEN a category is empty THEN the MCP Server SHALL return an appropriate message

### Requirement 5

**User Story:** As a developer using an AI assistant, I want the MCP server to load best practices from a JSON file, so that the knowledge base can be easily updated without code changes.

#### Acceptance Criteria

1. WHEN the MCP Server starts THEN the System SHALL load best practices from the JSON file at data/python_best_practices.json
2. WHEN the JSON file is malformed THEN the MCP Server SHALL log an error and fail to start with a descriptive message
3. WHEN the JSON file is missing THEN the MCP Server SHALL log an error and fail to start with a descriptive message
4. THE MCP Server SHALL validate the JSON structure matches the expected schema
5. THE MCP Server SHALL cache the loaded data in memory for fast retrieval

### Requirement 6

**User Story:** As a developer using an AI assistant, I want the server to handle errors gracefully, so that I receive helpful feedback when something goes wrong.

#### Acceptance Criteria

1. WHEN an invalid tool parameter is provided THEN the MCP Server SHALL return a structured error response with details about the validation failure
2. WHEN an internal error occurs THEN the MCP Server SHALL log the error and return a user-friendly error message
3. WHEN a tool operation fails THEN the MCP Server SHALL include the error type and suggested corrective actions in the response
4. THE MCP Server SHALL never expose internal implementation details in error messages
5. THE MCP Server SHALL validate all input parameters before processing

### Requirement 7

**User Story:** As a developer using an AI assistant, I want search results to be well-formatted and structured, so that the AI can easily present the information to me.

#### Acceptance Criteria

1. WHEN best practices are returned THEN the MCP Server SHALL structure responses as JSON with consistent field names
2. WHEN code examples are included THEN the MCP Server SHALL preserve formatting including indentation and line breaks
3. WHEN multiple results are returned THEN the MCP Server SHALL include metadata indicating the source category and topic
4. THE MCP Server SHALL include relevance indicators when returning search results
5. THE MCP Server SHALL limit response size to prevent overwhelming the AI assistant with excessive data

### Requirement 8

**User Story:** As a developer using an AI assistant, I want to access best practices through MCP tools, so that I can programmatically query the knowledge base.

#### Acceptance Criteria

1. THE MCP Server SHALL expose a tool named "search_practices" that accepts keyword parameters and returns matching best practices
2. THE MCP Server SHALL expose a tool named "get_topic" that accepts a topic name and optional category, then returns the complete topic details
3. THE MCP Server SHALL expose a tool named "list_categories" that returns all available category names with descriptions
4. THE MCP Server SHALL expose a tool named "get_category" that accepts a category name and returns all topics within that category
5. THE MCP Server SHALL expose a tool named "list_all_topics" that returns a structured overview of all categories and their topics

### Requirement 9

**User Story:** As a developer using an AI assistant, I want to access best practices through MCP resources, so that the AI can proactively reference coding standards.

#### Acceptance Criteria

1. THE MCP Server SHALL expose a resource at "bestpractices://catalog" containing the complete best practices catalog
2. THE MCP Server SHALL expose resources for each major category using the pattern "bestpractices://category/{category_name}"
3. WHEN a resource is accessed THEN the MCP Server SHALL return formatted content suitable for AI consumption
4. THE MCP Server SHALL expose topic-specific resources using the pattern "bestpractices://topic/{category}/{topic_name}"
5. THE MCP Server SHALL update resources dynamically if the underlying data changes

### Requirement 10

**User Story:** As a developer using an AI assistant, I want to use MCP prompts for common coding scenarios, so that I can quickly get contextual best practice guidance.

#### Acceptance Criteria

1. THE MCP Server SHALL provide a prompt named "review_code" that accepts a code snippet and returns a review based on best practices
2. THE MCP Server SHALL provide a prompt named "suggest_improvements" that accepts a code snippet and category, then suggests specific improvements
3. WHEN a prompt is invoked THEN the MCP Server SHALL include relevant best practices from the knowledge base in the prompt context
4. THE MCP Server SHALL provide a prompt named "explain_practice" that accepts a topic name and returns a detailed explanation with examples
5. THE MCP Server SHALL format prompt outputs to guide the AI in providing actionable, specific feedback

### Requirement 11

**User Story:** As a system administrator, I want the MCP server to be easily installable and configurable, so that developers can quickly start using it.

#### Acceptance Criteria

1. THE MCP Server SHALL be installable via uvx command
2. THE MCP Server SHALL provide a clear entry point for execution
3. THE MCP Server SHALL include comprehensive documentation in a README file with setup instructions for both Kiro IDE and Claude Desktop
4. THE MCP Server SHALL follow FastMCP best practices for project structure
5. THE MCP Server SHALL be compatible with both Kiro IDE and Claude Desktop MCP configuration formats

### Requirement 12

**User Story:** As a Claude Desktop user on macOS, I want to configure the MCP server for Claude Desktop, so that I can access Python best practices directly in my conversations.

#### Acceptance Criteria

1. THE MCP Server SHALL provide a configuration example for Claude Desktop in the README
2. THE documentation SHALL specify the exact path to the Claude Desktop configuration file on macOS
3. THE documentation SHALL explain that Claude Desktop requires absolute file paths
4. THE MCP Server SHALL work identically whether accessed from Kiro IDE or Claude Desktop
5. THE README SHALL include troubleshooting steps for common Claude Desktop configuration issues
