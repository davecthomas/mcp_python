"""
Data layer components for loading and caching best practices.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class KnowledgeBaseLoader:
    """Loads and validates best practices from JSON file."""
    
    def load(self, file_path: str) -> Dict[str, Any]:
        """Load and validate best practices from JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Loaded and validated data dictionary
            
        Raises:
            FileNotFoundError: If the JSON file doesn't exist
            json.JSONDecodeError: If the JSON is malformed
            ValueError: If the schema validation fails
        """
        path = Path(file_path)
        
        # Check if file exists
        if not path.exists():
            error_msg = f"Best practices JSON file not found at: {file_path}"
            logger.error(error_msg)
            print(f"ERROR: {error_msg}", file=sys.stderr)
            sys.exit(1)
        
        # Load JSON file
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Successfully loaded best practices from {file_path}")
        except json.JSONDecodeError as e:
            error_msg = f"Malformed JSON in {file_path}: {e}"
            logger.error(error_msg)
            print(f"ERROR: {error_msg}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            error_msg = f"Error reading file {file_path}: {e}"
            logger.error(error_msg)
            print(f"ERROR: {error_msg}", file=sys.stderr)
            sys.exit(1)
        
        # Validate schema
        if not self.validate_schema(data):
            error_msg = f"Invalid schema in {file_path}"
            logger.error(error_msg)
            print(f"ERROR: {error_msg}", file=sys.stderr)
            sys.exit(1)
        
        return data
    
    def validate_schema(self, data: Dict[str, Any]) -> bool:
        """Validate JSON structure matches expected schema.
        
        Expected structure:
        {
            "python_best_practices": {
                "category_name": {
                    "topic_name": {
                        "description": "...",
                        "examples": {...}
                    }
                }
            }
        }
        
        Args:
            data: Data dictionary to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check top-level key
            if "python_best_practices" not in data:
                logger.error("Missing 'python_best_practices' key in JSON")
                return False
            
            best_practices = data["python_best_practices"]
            if not isinstance(best_practices, dict):
                logger.error("'python_best_practices' must be a dictionary")
                return False
            
            # Check categories
            if len(best_practices) == 0:
                logger.error("No categories found in best practices")
                return False
            
            for category_name, category_data in best_practices.items():
                if not isinstance(category_data, dict):
                    logger.error(f"Category '{category_name}' must be a dictionary")
                    return False
                
                # Check topics in category
                if len(category_data) == 0:
                    logger.warning(f"Category '{category_name}' has no topics")
                    continue
                
                for topic_name, topic_data in category_data.items():
                    if not isinstance(topic_data, dict):
                        logger.error(f"Topic '{topic_name}' in category '{category_name}' must be a dictionary")
                        return False
                    
                    # Check required fields
                    if "description" not in topic_data:
                        logger.error(f"Topic '{topic_name}' in category '{category_name}' missing 'description'")
                        return False
                    
                    if "examples" not in topic_data and "example" not in topic_data:
                        logger.error(f"Topic '{topic_name}' in category '{category_name}' missing 'examples' or 'example'")
                        return False
            
            logger.info("Schema validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Schema validation error: {e}")
            return False


class KnowledgeBaseCache:
    """In-memory cache for fast retrieval of best practices."""
    
    def __init__(self, data: Dict[str, Any]):
        """Initialize cache with loaded data.
        
        Args:
            data: Validated data dictionary from KnowledgeBaseLoader
        """
        self._data = data
        self._best_practices = data.get("python_best_practices", {})
        logger.info(f"Cache initialized with {len(self._best_practices)} categories")
    
    def get_all_categories(self) -> List[str]:
        """Return list of all category names.
        
        Returns:
            List of category names
        """
        return list(self._best_practices.keys())
    
    def get_category(self, category: str) -> Optional[Dict[str, Any]]:
        """Return all topics in a category.
        
        Args:
            category: Category name
            
        Returns:
            Dictionary of topics in the category, or None if not found
        """
        return self._best_practices.get(category)
    
    def get_topic(self, category: str, topic: str) -> Optional[Dict[str, Any]]:
        """Return specific topic details.
        
        Args:
            category: Category name
            topic: Topic name
            
        Returns:
            Topic data dictionary, or None if not found
        """
        category_data = self._best_practices.get(category)
        if category_data is None:
            return None
        return category_data.get(topic)
    
    def get_all_data(self) -> Dict[str, Any]:
        """Return complete knowledge base.
        
        Returns:
            Complete data dictionary
        """
        return self._data
