"""
Main MCP server with tools, resources, and prompts.
"""

import logging
import os
import sys
from typing import Optional
from fastmcp import FastMCP

from .data_layer import KnowledgeBaseLoader, KnowledgeBaseCache
from .business_logic import SearchEngine, RetrievalService, FormattingService
from .models import SearchResult

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Python Best Practices")

# Global variables for components (initialized in main)
cache: Optional[KnowledgeBaseCache] = None
search_engine: Optional[SearchEngine] = None
retrieval_service: Optional[RetrievalService] = None


def initialize_components():
    """Initialize data layer and business logic components."""
    global cache, search_engine, retrieval_service
    
    try:
        # Get configuration from environment
        json_path = os.getenv("BEST_PRACTICES_JSON_PATH", "data/python_best_practices.json")
        
        logger.info(f"Loading best practices from {json_path}")
        
        # Load and cache data
        loader = KnowledgeBaseLoader()
        data = loader.load(json_path)
        cache = KnowledgeBaseCache(data)
        
        # Initialize business logic components
        search_engine = SearchEngine(cache)
        retrieval_service = RetrievalService(cache)
        
        logger.info("Server components initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize server components: {e}")
        print(f"ERROR: Failed to initialize server: {e}", file=sys.stderr)
        sys.exit(1)


# MCP Tools

@mcp.tool()
def search_practices(keywords: str) -> dict:
    """Search for Python best practices by keywords.
    
    Args:
        keywords: Comma-separated keywords to search for
        
    Returns:
        Dictionary containing search results with matched best practices
    """
    try:
        # Parse keywords
        keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]
        
        if not keyword_list:
            return FormattingService.format_error(
                "ValidationError",
                "No keywords provided",
                "Please provide at least one keyword separated by commas"
            )
        
        # Perform search
        results = search_engine.search(keyword_list)
        
        # Check for empty results
        if not results:
            return {
                "success": True,
                "data": [],
                "metadata": {
                    "total_results": 0,
                    "message": "No matches found for the provided keywords"
                }
            }
        
        # Apply max results limit
        max_results = int(os.getenv("MAX_SEARCH_RESULTS", "50"))
        results = results[:max_results]
        
        return FormattingService.format_search_results(results)
        
    except Exception as e:
        logger.error(f"Error in search_practices: {e}")
        return FormattingService.format_error(
            "InternalError",
            "An error occurred while searching",
            "Please try again with different keywords"
        )


@mcp.tool()
def get_topic(topic_name: str, category: Optional[str] = None) -> dict:
    """Get detailed information about a specific best practice topic.
    
    Args:
        topic_name: Name of the topic to retrieve
        category: Optional category to filter by
        
    Returns:
        Dictionary containing topic details with examples
    """
    try:
        # Retrieve topic(s)
        results = retrieval_service.get_topic_by_name(topic_name, category)
        
        if not results:
            # Provide helpful error message
            categories = cache.get_all_categories()
            return FormattingService.format_error(
                "NotFoundError",
                f"Topic '{topic_name}' not found",
                f"Available categories: {', '.join(categories)}"
            )
        
        # Return all matching topics
        return {
            "success": True,
            "data": results,
            "metadata": {
                "total_results": len(results)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in get_topic: {e}")
        return FormattingService.format_error(
            "InternalError",
            "An error occurred while retrieving the topic",
            "Please check the topic name and try again"
        )


@mcp.tool()
def list_categories() -> dict:
    """List all available best practice categories.
    
    Returns:
        Dictionary containing list of all categories with descriptions
    """
    try:
        categories = cache.get_all_categories()
        
        # Build category info with topic counts
        category_info = []
        for cat_name in categories:
            cat_data = cache.get_category(cat_name)
            category_info.append({
                "name": cat_name,
                "topic_count": len(cat_data) if cat_data else 0,
                "topics": list(cat_data.keys()) if cat_data else []
            })
        
        return {
            "success": True,
            "data": category_info,
            "metadata": {
                "total_categories": len(categories)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in list_categories: {e}")
        return FormattingService.format_error(
            "InternalError",
            "An error occurred while listing categories"
        )


@mcp.tool()
def get_category(category_name: str) -> dict:
    """Get all topics within a specific category.
    
    Args:
        category_name: Name of the category to retrieve
        
    Returns:
        Dictionary containing all topics in the category
    """
    try:
        result = retrieval_service.get_category_topics(category_name)
        
        if not result or "topics" not in result:
            # Category not found
            categories = cache.get_all_categories()
            return FormattingService.format_error(
                "NotFoundError",
                f"Category '{category_name}' not found",
                f"Available categories: {', '.join(categories)}"
            )
        
        return {
            "success": True,
            "data": result,
            "metadata": {
                "category": category_name,
                "topic_count": len(result.get("topics", {}))
            }
        }
        
    except Exception as e:
        logger.error(f"Error in get_category: {e}")
        return FormattingService.format_error(
            "InternalError",
            "An error occurred while retrieving the category",
            "Please check the category name and try again"
        )


@mcp.tool()
def list_all_topics() -> dict:
    """List all topics across all categories in a structured format.
    
    Returns:
        Dictionary containing hierarchical structure of all categories and topics
    """
    try:
        result = retrieval_service.list_all_topics()
        
        return {
            "success": True,
            "data": result,
            "metadata": {
                "total_categories": len(result)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in list_all_topics: {e}")
        return FormattingService.format_error(
            "InternalError",
            "An error occurred while listing topics"
        )


# MCP Resources

@mcp.resource("bestpractices://catalog")
def get_catalog() -> str:
    """Get the complete best practices catalog.
    
    Returns:
        Formatted string containing the complete catalog
    """
    try:
        data = cache.get_all_data()
        best_practices = data.get("python_best_practices", {})
        
        # Format catalog for AI consumption
        output = ["# Python Best Practices Catalog\n"]
        
        for category_name, category_data in best_practices.items():
            output.append(f"\n## {category_name.replace('_', ' ').title()}\n")
            
            for topic_name, topic_data in category_data.items():
                output.append(f"\n### {topic_name.replace('_', ' ').title()}\n")
                output.append(f"{topic_data.get('description', '')}\n")
        
        return "\n".join(output)
        
    except Exception as e:
        logger.error(f"Error in get_catalog: {e}")
        return f"Error retrieving catalog: {str(e)}"


@mcp.resource("bestpractices://category/{category_name}")
def get_category_resource(category_name: str) -> str:
    """Get all best practices for a specific category.
    
    Args:
        category_name: Name of the category
        
    Returns:
        Formatted string containing category best practices
    """
    try:
        category_data = cache.get_category(category_name)
        
        if not category_data:
            return f"Category '{category_name}' not found"
        
        # Format category for AI consumption
        output = [f"# {category_name.replace('_', ' ').title()} Best Practices\n"]
        
        for topic_name, topic_data in category_data.items():
            output.append(f"\n## {topic_name.replace('_', ' ').title()}\n")
            output.append(f"{topic_data.get('description', '')}\n")
            
            # Include examples
            examples = topic_data.get("examples", topic_data.get("example", {}))
            if examples:
                output.append("\n### Examples\n")
                if isinstance(examples, dict):
                    for ex_name, ex_code in examples.items():
                        output.append(f"\n**{ex_name.replace('_', ' ').title()}:**\n")
                        output.append(f"```python\n{ex_code}\n```\n")
                elif isinstance(examples, str):
                    output.append(f"```python\n{examples}\n```\n")
        
        return "\n".join(output)
        
    except Exception as e:
        logger.error(f"Error in get_category_resource: {e}")
        return f"Error retrieving category: {str(e)}"


@mcp.resource("bestpractices://topic/{category}/{topic_name}")
def get_topic_resource(category: str, topic_name: str) -> str:
    """Get detailed information about a specific topic.
    
    Args:
        category: Category name
        topic_name: Topic name
        
    Returns:
        Formatted string containing topic details
    """
    try:
        topic_data = cache.get_topic(category, topic_name)
        
        if not topic_data:
            return f"Topic '{topic_name}' not found in category '{category}'"
        
        # Format topic for AI consumption
        output = [f"# {topic_name.replace('_', ' ').title()}\n"]
        output.append(f"**Category:** {category.replace('_', ' ').title()}\n")
        output.append(f"\n## Description\n")
        output.append(f"{topic_data.get('description', '')}\n")
        
        # Include examples
        examples = topic_data.get("examples", topic_data.get("example", {}))
        if examples:
            output.append("\n## Examples\n")
            if isinstance(examples, dict):
                for ex_name, ex_code in examples.items():
                    output.append(f"\n### {ex_name.replace('_', ' ').title()}\n")
                    output.append(f"```python\n{ex_code}\n```\n")
            elif isinstance(examples, str):
                output.append(f"```python\n{examples}\n```\n")
        
        return "\n".join(output)
        
    except Exception as e:
        logger.error(f"Error in get_topic_resource: {e}")
        return f"Error retrieving topic: {str(e)}"


# MCP Prompts

@mcp.prompt()
def review_code(code: str, focus_area: Optional[str] = None) -> str:
    """Generate a prompt for reviewing code against best practices.
    
    Args:
        code: Code snippet to review
        focus_area: Optional area to focus on (e.g., "error_handling", "type_hints")
        
    Returns:
        Prompt string with relevant best practices context
    """
    try:
        # Get relevant best practices
        if focus_area:
            # Search for specific focus area
            results = search_engine.search([focus_area])
        else:
            # Get general coding best practices
            general_coding = cache.get_category("general_coding")
            results = []
            if general_coding:
                for topic_name, topic_data in general_coding.items():
                    results.append(SearchResult(
                        category="general_coding",
                        topic=topic_name,
                        description=topic_data.get("description", ""),
                        examples=topic_data.get("examples", {}),
                        relevance_score=1.0,
                        matched_keywords=[]
                    ))
        
        # Build prompt
        prompt = ["Please review the following Python code against best practices:\n"]
        prompt.append(f"```python\n{code}\n```\n")
        prompt.append("\nRelevant Best Practices:\n")
        
        for result in results[:5]:  # Limit to top 5
            prompt.append(f"\n**{result.topic.replace('_', ' ').title()}:**")
            prompt.append(f"{result.description}\n")
        
        prompt.append("\nPlease provide:")
        prompt.append("1. Issues found in the code")
        prompt.append("2. Specific recommendations for improvement")
        prompt.append("3. Example of improved code if applicable")
        
        return "\n".join(prompt)
        
    except Exception as e:
        logger.error(f"Error in review_code prompt: {e}")
        return f"Error generating review prompt: {str(e)}"


@mcp.prompt()
def suggest_improvements(code: str, category: str) -> str:
    """Generate a prompt for suggesting improvements based on a specific category.
    
    Args:
        code: Code snippet to improve
        category: Category of best practices to apply
        
    Returns:
        Prompt string with category-specific best practices
    """
    try:
        # Get category best practices
        category_data = cache.get_category(category)
        
        if not category_data:
            return f"Category '{category}' not found. Available categories: {', '.join(cache.get_all_categories())}"
        
        # Build prompt
        prompt = [f"Please suggest improvements for the following Python code based on {category.replace('_', ' ').title()} best practices:\n"]
        prompt.append(f"```python\n{code}\n```\n")
        prompt.append(f"\n{category.replace('_', ' ').title()} Best Practices:\n")
        
        for topic_name, topic_data in category_data.items():
            prompt.append(f"\n**{topic_name.replace('_', ' ').title()}:**")
            prompt.append(f"{topic_data.get('description', '')}\n")
        
        prompt.append("\nPlease provide:")
        prompt.append("1. Specific improvements aligned with these best practices")
        prompt.append("2. Refactored code implementing the improvements")
        prompt.append("3. Explanation of why each change improves the code")
        
        return "\n".join(prompt)
        
    except Exception as e:
        logger.error(f"Error in suggest_improvements prompt: {e}")
        return f"Error generating improvements prompt: {str(e)}"


@mcp.prompt()
def explain_practice(topic_name: str) -> str:
    """Generate a prompt for explaining a specific best practice.
    
    Args:
        topic_name: Name of the topic to explain
        
    Returns:
        Prompt string with detailed explanation and examples
    """
    try:
        # Get topic details
        results = retrieval_service.get_topic_by_name(topic_name)
        
        if not results:
            return f"Topic '{topic_name}' not found. Please check the topic name."
        
        # Build prompt with all matching topics
        prompt = [f"Please explain the '{topic_name.replace('_', ' ').title()}' best practice:\n"]
        
        for result in results:
            prompt.append(f"\n**Category:** {result['category'].replace('_', ' ').title()}\n")
            prompt.append(f"**Description:** {result['description']}\n")
            
            examples = result.get('examples', {})
            if examples:
                prompt.append("\n**Examples:**\n")
                if isinstance(examples, dict):
                    for ex_name, ex_code in examples.items():
                        prompt.append(f"\n*{ex_name.replace('_', ' ').title()}:*")
                        prompt.append(f"```python\n{ex_code}\n```\n")
                elif isinstance(examples, str):
                    prompt.append(f"```python\n{examples}\n```\n")
        
        prompt.append("\nPlease provide:")
        prompt.append("1. A clear explanation of this best practice")
        prompt.append("2. Why it's important")
        prompt.append("3. Common mistakes to avoid")
        prompt.append("4. When to apply this practice")
        
        return "\n".join(prompt)
        
    except Exception as e:
        logger.error(f"Error in explain_practice prompt: {e}")
        return f"Error generating explanation prompt: {str(e)}"


def main():
    """Main entry point for the MCP server."""
    try:
        # Initialize components
        initialize_components()
        
        # Run the server
        logger.info("Starting Python Best Practices MCP Server")
        mcp.run()
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
