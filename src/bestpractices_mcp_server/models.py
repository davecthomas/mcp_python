"""
Data models and Pydantic schemas for the Best Practices MCP Server.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Any, Optional, List, Dict


class SearchResult(BaseModel):
    """Result from a best practices search."""
    category: str = Field(..., description="Category containing the best practice")
    topic: str = Field(..., description="Topic name")
    description: str = Field(..., description="Description of the best practice")
    examples: Dict[str, Any] = Field(default_factory=dict, description="Code examples")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score (0-1)")
    matched_keywords: List[str] = Field(default_factory=list, description="Keywords that matched")
    
    model_config = {"frozen": False}


class TopicResponse(BaseModel):
    """Response containing topic details."""
    category: str = Field(..., description="Category containing the topic")
    topic: str = Field(..., description="Topic name")
    description: str = Field(..., description="Description of the best practice")
    examples: Dict[str, Any] = Field(default_factory=dict, description="Code examples")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    model_config = {"frozen": False}


class CategoryInfo(BaseModel):
    """Information about a category."""
    name: str = Field(..., description="Category name")
    description: str = Field(default="", description="Category description")
    topic_count: int = Field(..., ge=0, description="Number of topics in category")
    topics: List[str] = Field(default_factory=list, description="List of topic names")
    
    model_config = {"frozen": False}


class ErrorResponse(BaseModel):
    """Structured error response."""
    success: bool = Field(default=False, description="Always False for errors")
    error_type: str = Field(..., description="Type of error")
    message: str = Field(..., description="Human-readable error message")
    suggestion: Optional[str] = Field(default=None, description="Suggestion for fixing the error")
    
    @field_validator('message')
    @classmethod
    def message_must_not_contain_internal_details(cls, v: str) -> str:
        """Ensure error messages don't expose internal details."""
        # Check for common internal details patterns
        forbidden_patterns = ['/Users/', '/home/', 'C:\\', 'Traceback', 'File "']
        for pattern in forbidden_patterns:
            if pattern in v:
                raise ValueError("Error message must not contain internal implementation details")
        return v
    
    model_config = {"frozen": False}


class SuccessResponse(BaseModel):
    """Structured success response."""
    success: bool = Field(default=True, description="Always True for success")
    data: Any = Field(default=None, description="Response data")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")
    
    model_config = {"frozen": False}
