"""
Business logic components for search, retrieval, and formatting.
"""

import json
from typing import List, Optional, Dict, Any
from .models import SearchResult, ErrorResponse
from .data_layer import KnowledgeBaseCache


class SearchEngine:
    """Implements keyword-based search across the knowledge base."""
    
    def __init__(self, cache: KnowledgeBaseCache):
        """Initialize with knowledge base cache.
        
        Args:
            cache: KnowledgeBaseCache instance
        """
        self.cache = cache
    
    def search(self, keywords: List[str]) -> List[SearchResult]:
        """Search for best practices matching keywords.
        
        Args:
            keywords: List of keywords to search for
            
        Returns:
            List of SearchResult objects, sorted by relevance
        """
        results = []
        best_practices = self.cache.get_all_data().get("python_best_practices", {})
        
        for category_name, category_data in best_practices.items():
            for topic_name, topic_data in category_data.items():
                matched_keywords = []
                
                # Check if any keyword matches
                for keyword in keywords:
                    # Search in topic name
                    if self._match_keyword(topic_name, keyword):
                        matched_keywords.append(keyword)
                        continue
                    
                    # Search in description
                    description = topic_data.get("description", "")
                    if self._match_keyword(description, keyword):
                        matched_keywords.append(keyword)
                        continue
                    
                    # Search in examples
                    examples = topic_data.get("examples", topic_data.get("example", {}))
                    if isinstance(examples, dict):
                        examples_str = json.dumps(examples)
                        if self._match_keyword(examples_str, keyword):
                            matched_keywords.append(keyword)
                            continue
                    elif isinstance(examples, str):
                        if self._match_keyword(examples, keyword):
                            matched_keywords.append(keyword)
                            continue
                
                # If any keywords matched, add to results
                if matched_keywords:
                    relevance = self._calculate_relevance(topic_data, matched_keywords)
                    result = SearchResult(
                        category=category_name,
                        topic=topic_name,
                        description=topic_data.get("description", ""),
                        examples=topic_data.get("examples", topic_data.get("example", {})),
                        relevance_score=relevance,
                        matched_keywords=list(set(matched_keywords))  # Remove duplicates
                    )
                    results.append(result)
        
        # Sort by relevance score (highest first)
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results
    
    def _match_keyword(self, text: str, keyword: str) -> bool:
        """Case-insensitive keyword matching.
        
        Args:
            text: Text to search in
            keyword: Keyword to search for
            
        Returns:
            True if keyword found in text (case-insensitive)
        """
        return keyword.lower() in text.lower()
    
    def _calculate_relevance(self, item: Dict[str, Any], keywords: List[str]) -> float:
        """Calculate relevance score for ranking results.
        
        Args:
            item: Topic data dictionary
            keywords: List of matched keywords
            
        Returns:
            Relevance score between 0 and 1
        """
        # Simple relevance calculation based on number of matched keywords
        # More sophisticated scoring could be added later
        score = len(keywords) / max(len(keywords), 1)
        return min(score, 1.0)


class RetrievalService:
    """Handles retrieval of specific topics and categories."""
    
    def __init__(self, cache: KnowledgeBaseCache):
        """Initialize with knowledge base cache.
        
        Args:
            cache: KnowledgeBaseCache instance
        """
        self.cache = cache
    
    def get_topic_by_name(self, topic_name: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve topic(s) by name, optionally filtered by category.
        
        Args:
            topic_name: Name of the topic to retrieve
            category: Optional category to filter by
            
        Returns:
            List of dictionaries containing topic data with category context
        """
        results = []
        best_practices = self.cache.get_all_data().get("python_best_practices", {})
        
        # If category specified, only search in that category
        if category:
            category_data = best_practices.get(category, {})
            topic_data = category_data.get(topic_name)
            if topic_data:
                results.append({
                    "category": category,
                    "topic": topic_name,
                    "description": topic_data.get("description", ""),
                    "examples": topic_data.get("examples", topic_data.get("example", {}))
                })
        else:
            # Search across all categories
            for cat_name, cat_data in best_practices.items():
                topic_data = cat_data.get(topic_name)
                if topic_data:
                    results.append({
                        "category": cat_name,
                        "topic": topic_name,
                        "description": topic_data.get("description", ""),
                        "examples": topic_data.get("examples", topic_data.get("example", {}))
                    })
        
        return results
    
    def get_category_topics(self, category: str) -> Dict[str, Any]:
        """Retrieve all topics in a category.
        
        Args:
            category: Category name
            
        Returns:
            Dictionary containing category data with all topics
        """
        category_data = self.cache.get_category(category)
        if category_data is None:
            return {}
        
        return {
            "category": category,
            "topics": category_data
        }
    
    def list_all_topics(self) -> Dict[str, Any]:
        """Return structured overview of all topics.
        
        Returns:
            Dictionary with hierarchical structure of categories and topics
        """
        result = {}
        best_practices = self.cache.get_all_data().get("python_best_practices", {})
        
        for category_name, category_data in best_practices.items():
            topics = []
            for topic_name, topic_data in category_data.items():
                topics.append({
                    "name": topic_name,
                    "description": topic_data.get("description", "")
                })
            
            result[category_name] = {
                "topic_count": len(topics),
                "topics": topics
            }
        
        return result


class FormattingService:
    """Formats responses for AI consumption."""
    
    @staticmethod
    def format_search_results(results: List[SearchResult]) -> Dict[str, Any]:
        """Format search results as structured JSON.
        
        Args:
            results: List of SearchResult objects
            
        Returns:
            Formatted dictionary with success status and results
        """
        return {
            "success": True,
            "data": [result.model_dump() for result in results],
            "metadata": {
                "total_results": len(results)
            }
        }
    
    @staticmethod
    def format_topic(topic: Dict[str, Any], category: str, topic_name: str) -> Dict[str, Any]:
        """Format topic details with metadata.
        
        Args:
            topic: Topic data dictionary
            category: Category name
            topic_name: Topic name
            
        Returns:
            Formatted dictionary with topic details
        """
        return {
            "success": True,
            "data": {
                "category": category,
                "topic": topic_name,
                "description": topic.get("description", ""),
                "examples": topic.get("examples", topic.get("example", {}))
            },
            "metadata": {
                "category": category,
                "topic": topic_name
            }
        }
    
    @staticmethod
    def format_code_example(code: str) -> str:
        """Format code with syntax highlighting markers.
        
        Args:
            code: Code string to format
            
        Returns:
            Formatted code string with markdown code block markers
        """
        # Add Python syntax highlighting markers
        if not code.startswith("```"):
            return f"```python\n{code}\n```"
        return code
    
    @staticmethod
    def format_error(error_type: str, message: str, suggestion: Optional[str] = None) -> Dict[str, Any]:
        """Format error response with helpful information.
        
        Args:
            error_type: Type of error (e.g., "NotFoundError", "ValidationError")
            message: Human-readable error message
            suggestion: Optional suggestion for fixing the error
            
        Returns:
            Formatted error dictionary
        """
        error = ErrorResponse(
            error_type=error_type,
            message=message,
            suggestion=suggestion
        )
        return error.model_dump()
