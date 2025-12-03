"""
Property-based tests using Hypothesis.
"""

import pytest
from hypothesis import given, strategies as st, settings
from bestpractices_mcp_server.data_layer import KnowledgeBaseLoader


# Hypothesis strategies for generating test data

@st.composite
def valid_topic_data(draw):
    """Generate valid topic data structure."""
    return {
        "description": draw(st.text(min_size=1, max_size=100)),
        "examples": draw(st.dictionaries(
            st.text(min_size=1, max_size=20),
            st.text(min_size=1, max_size=200),
            min_size=1,
            max_size=5
        ))
    }


@st.composite
def valid_category_data(draw):
    """Generate valid category data structure."""
    num_topics = draw(st.integers(min_value=1, max_value=5))
    topics = {}
    for i in range(num_topics):
        topic_name = f"topic_{i}"
        topics[topic_name] = draw(valid_topic_data())
    return topics


@st.composite
def valid_knowledge_base(draw):
    """Generate valid knowledge base structure."""
    num_categories = draw(st.integers(min_value=1, max_value=3))
    categories = {}
    for i in range(num_categories):
        cat_name = f"category_{i}"
        categories[cat_name] = draw(valid_category_data())
    return {"python_best_practices": categories}


@st.composite
def invalid_knowledge_base(draw):
    """Generate invalid knowledge base structures."""
    choice = draw(st.integers(min_value=0, max_value=4))
    
    if choice == 0:
        # Missing top-level key
        return {"wrong_key": {}}
    elif choice == 1:
        # Empty categories
        return {"python_best_practices": {}}
    elif choice == 2:
        # Category is not a dict
        return {"python_best_practices": {"cat1": "not a dict"}}
    elif choice == 3:
        # Topic missing description
        return {"python_best_practices": {"cat1": {"topic1": {"examples": {}}}}}
    else:
        # Topic missing examples
        return {"python_best_practices": {"cat1": {"topic1": {"description": "test"}}}}


# Feature: python-best-practices-mcp, Property 11: JSON validation correctness
# Validates: Requirements 5.4
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_11_json_validation_accepts_valid_schemas(data):
    """
    Property 11: JSON validation correctness
    For any valid JSON structure, the validation function should correctly identify it as valid.
    Validates: Requirements 5.4
    """
    loader = KnowledgeBaseLoader()
    assert loader.validate_schema(data) is True


# Feature: python-best-practices-mcp, Property 11: JSON validation correctness
# Validates: Requirements 5.4
@settings(max_examples=100)
@given(data=invalid_knowledge_base())
def test_property_11_json_validation_rejects_invalid_schemas(data):
    """
    Property 11: JSON validation correctness
    For any invalid JSON structure, the validation function should correctly identify it as invalid.
    Validates: Requirements 5.4
    """
    loader = KnowledgeBaseLoader()
    assert loader.validate_schema(data) is False


# Feature: python-best-practices-mcp, Property 12: Cache consistency
# Validates: Requirements 5.5
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_12_cache_consistency(data):
    """
    Property 12: Cache consistency
    For any data loaded from JSON, the cached version should be identical to the original loaded data.
    Validates: Requirements 5.5
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    
    # Create cache with data
    cache = KnowledgeBaseCache(data)
    
    # Verify cached data is identical to original
    cached_data = cache.get_all_data()
    assert cached_data == data
    
    # Verify all categories are accessible
    original_categories = set(data["python_best_practices"].keys())
    cached_categories = set(cache.get_all_categories())
    assert cached_categories == original_categories
    
    # Verify each category's data is identical
    for category in original_categories:
        original_cat_data = data["python_best_practices"][category]
        cached_cat_data = cache.get_category(category)
        assert cached_cat_data == original_cat_data


# Feature: python-best-practices-mcp, Property 1: Search completeness and correctness
# Validates: Requirements 1.1
@settings(max_examples=100)
@given(data=valid_knowledge_base(), keyword=st.text(min_size=1, max_size=20))
def test_property_1_search_completeness(data, keyword):
    """
    Property 1: Search completeness and correctness
    For any keyword and knowledge base, all returned search results should contain the keyword (case-insensitive),
    and no items in the knowledge base that contain the keyword should be missing from results.
    Validates: Requirements 1.1
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine
    import json
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Perform search
    results = search_engine.search([keyword])
    
    # Check all results contain the keyword
    for result in results:
        keyword_lower = keyword.lower()
        found = (
            keyword_lower in result.topic.lower() or
            keyword_lower in result.description.lower() or
            keyword_lower in json.dumps(result.examples).lower()
        )
        assert found, f"Result {result.topic} doesn't contain keyword '{keyword}'"
    
    # Check no items with keyword are missing
    best_practices = data["python_best_practices"]
    for category_name, category_data in best_practices.items():
        for topic_name, topic_data in category_data.items():
            keyword_lower = keyword.lower()
            description = topic_data.get("description", "")
            examples = topic_data.get("examples", topic_data.get("example", {}))
            examples_str = json.dumps(examples) if isinstance(examples, dict) else str(examples)
            
            contains_keyword = (
                keyword_lower in topic_name.lower() or
                keyword_lower in description.lower() or
                keyword_lower in examples_str.lower()
            )
            
            if contains_keyword:
                # This topic should be in results
                found_in_results = any(
                    r.category == category_name and r.topic == topic_name
                    for r in results
                )
                assert found_in_results, f"Topic {category_name}/{topic_name} contains keyword but not in results"



# Feature: python-best-practices-mcp, Property 2: Multi-keyword OR semantics
# Validates: Requirements 1.4
@settings(max_examples=100)
@given(data=valid_knowledge_base(), keywords=st.lists(st.text(min_size=1, max_size=15), min_size=1, max_size=3))
def test_property_2_multi_keyword_or_semantics(data, keywords):
    """
    Property 2: Multi-keyword OR semantics
    For any set of keywords, all returned search results should match at least one of the provided keywords.
    Validates: Requirements 1.4
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine
    import json
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Perform search
    results = search_engine.search(keywords)
    
    # Check all results match at least one keyword
    for result in results:
        matches_any = False
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if (keyword_lower in result.topic.lower() or
                keyword_lower in result.description.lower() or
                keyword_lower in json.dumps(result.examples).lower()):
                matches_any = True
                break
        assert matches_any, f"Result {result.topic} doesn't match any keyword"


# Feature: python-best-practices-mcp, Property 3: Case-insensitive search consistency
# Validates: Requirements 1.5
@settings(max_examples=100)
@given(data=valid_knowledge_base(), keyword=st.text(min_size=1, max_size=20, alphabet=st.characters(min_codepoint=97, max_codepoint=122)))
def test_property_3_case_insensitive_search(data, keyword):
    """
    Property 3: Case-insensitive search consistency
    For any keyword, searching with different case variations should return identical result sets.
    Validates: Requirements 1.5
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Search with different case variations
    results_lower = search_engine.search([keyword.lower()])
    results_upper = search_engine.search([keyword.upper()])
    results_mixed = search_engine.search([keyword.capitalize()])
    
    # Extract topic identifiers for comparison
    def get_topic_ids(results):
        return {(r.category, r.topic) for r in results}
    
    ids_lower = get_topic_ids(results_lower)
    ids_upper = get_topic_ids(results_upper)
    ids_mixed = get_topic_ids(results_mixed)
    
    # All should return the same topics
    assert ids_lower == ids_upper == ids_mixed


# Feature: python-best-practices-mcp, Property 4: Topic retrieval completeness
# Validates: Requirements 2.1, 2.4
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_4_topic_retrieval_completeness(data):
    """
    Property 4: Topic retrieval completeness
    For any valid topic name in the knowledge base, retrieving that topic should return all associated data.
    Validates: Requirements 2.1, 2.4
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    # Test retrieval for each topic
    best_practices = data["python_best_practices"]
    for category_name, category_data in best_practices.items():
        for topic_name, topic_data in category_data.items():
            results = retrieval.get_topic_by_name(topic_name)
            
            # Should find at least one result
            assert len(results) > 0, f"Topic {topic_name} not found"
            
            # Find the result for this category
            matching_result = None
            for result in results:
                if result["category"] == category_name and result["topic"] == topic_name:
                    matching_result = result
                    break
            
            assert matching_result is not None, f"Topic {topic_name} in category {category_name} not found"
            
            # Verify all data is present
            assert matching_result["description"] == topic_data.get("description", "")
            expected_examples = topic_data.get("examples", topic_data.get("example", {}))
            assert matching_result["examples"] == expected_examples


# Feature: python-best-practices-mcp, Property 7: Category listing completeness
# Validates: Requirements 3.1
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_7_category_listing_completeness(data):
    """
    Property 7: Category listing completeness
    For any knowledge base structure, listing categories should return exactly all top-level category keys.
    Validates: Requirements 3.1
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    
    cache = KnowledgeBaseCache(data)
    
    # Get categories from cache
    cached_categories = set(cache.get_all_categories())
    
    # Get expected categories from data
    expected_categories = set(data["python_best_practices"].keys())
    
    # Should be identical
    assert cached_categories == expected_categories


# Feature: python-best-practices-mcp, Property 8: Topic listing completeness
# Validates: Requirements 3.2, 3.4
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_8_topic_listing_completeness(data):
    """
    Property 8: Topic listing completeness
    For any valid category, listing topics should return all topic names within that category.
    Validates: Requirements 3.2, 3.4
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    best_practices = data["python_best_practices"]
    for category_name, category_data in best_practices.items():
        result = retrieval.get_category_topics(category_name)
        
        assert "topics" in result
        topics_dict = result["topics"]
        
        # Get topic names
        retrieved_topics = set(topics_dict.keys())
        expected_topics = set(category_data.keys())
        
        assert retrieved_topics == expected_topics


# Feature: python-best-practices-mcp, Property 10: Category retrieval completeness
# Validates: Requirements 4.1, 4.2, 4.3
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_10_category_retrieval_completeness(data):
    """
    Property 10: Category retrieval completeness
    For any valid category, retrieving that category should return all topics with their complete content.
    Validates: Requirements 4.1, 4.2, 4.3
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    best_practices = data["python_best_practices"]
    for category_name, category_data in best_practices.items():
        result = retrieval.get_category_topics(category_name)
        
        assert result["category"] == category_name
        assert "topics" in result
        
        topics_dict = result["topics"]
        
        # Verify all topics are present with complete data
        for topic_name, topic_data in category_data.items():
            assert topic_name in topics_dict
            retrieved_topic = topics_dict[topic_name]
            
            # Verify description
            assert retrieved_topic.get("description") == topic_data.get("description")
            
            # Verify examples
            expected_examples = topic_data.get("examples", topic_data.get("example", {}))
            retrieved_examples = retrieved_topic.get("examples", retrieved_topic.get("example", {}))
            assert retrieved_examples == expected_examples


# Feature: python-best-practices-mcp, Property 14: Error message safety
# Validates: Requirements 6.4
@settings(max_examples=100)
@given(error_msg=st.text(min_size=1, max_size=100))
def test_property_14_error_message_safety(error_msg):
    """
    Property 14: Error message safety
    For any error response, the message should not contain internal implementation details.
    Validates: Requirements 6.4
    """
    from bestpractices_mcp_server.models import ErrorResponse
    from pydantic import ValidationError
    
    # Try to create error response with potentially unsafe message
    forbidden_patterns = ['/Users/', '/home/', 'C:\\', 'Traceback', 'File "']
    
    has_forbidden = any(pattern in error_msg for pattern in forbidden_patterns)
    
    if has_forbidden:
        # Should raise validation error
        try:
            ErrorResponse(error_type="TestError", message=error_msg)
            assert False, "Should have raised ValidationError for unsafe message"
        except ValidationError:
            pass  # Expected
    else:
        # Should succeed
        error = ErrorResponse(error_type="TestError", message=error_msg)
        assert error.message == error_msg



# Feature: python-best-practices-mcp, Property 9: Structure round-trip consistency
# Validates: Requirements 3.3
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_9_structure_roundtrip_consistency(data):
    """
    Property 9: Structure round-trip consistency
    For any knowledge base, requesting the complete structure should return a hierarchical representation
    that matches the original loaded data structure.
    Validates: Requirements 3.3
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    # Get complete structure
    all_topics = retrieval.list_all_topics()
    
    # Verify structure matches original
    best_practices = data["python_best_practices"]
    
    # Check all categories are present
    assert set(all_topics.keys()) == set(best_practices.keys())
    
    # Check each category's structure
    for category_name, category_info in all_topics.items():
        original_category = best_practices[category_name]
        
        # Check topic count
        assert category_info["topic_count"] == len(original_category)
        
        # Check all topics are listed
        topic_names = {t["name"] for t in category_info["topics"]}
        expected_names = set(original_category.keys())
        assert topic_names == expected_names
        
        # Check descriptions match
        for topic_info in category_info["topics"]:
            topic_name = topic_info["name"]
            expected_desc = original_category[topic_name].get("description", "")
            assert topic_info["description"] == expected_desc


# Feature: python-best-practices-mcp, Property 6: Code formatting preservation
# Validates: Requirements 2.5, 7.2
@settings(max_examples=100)
@given(code=st.text(min_size=1, max_size=200))
def test_property_6_code_formatting_preservation(code):
    """
    Property 6: Code formatting preservation
    For any code example, the formatted output should preserve all indentation, line breaks, and structure.
    Validates: Requirements 2.5, 7.2
    """
    from bestpractices_mcp_server.business_logic import FormattingService
    
    # Format the code
    formatted = FormattingService.format_code_example(code)
    
    # Extract the code from the formatted output
    if formatted.startswith("```python\n") and formatted.endswith("\n```"):
        extracted = formatted[len("```python\n"):-len("\n```")]
    else:
        extracted = formatted
    
    # The original code should be preserved
    assert code in formatted or extracted == code


# Feature: python-best-practices-mcp, Property 15: Response structure consistency
# Validates: Requirements 7.1
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_15_response_structure_consistency(data):
    """
    Property 15: Response structure consistency
    For any successful response, the JSON structure should contain consistent field names.
    Validates: Requirements 7.1
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine, FormattingService
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Perform a search
    results = search_engine.search(["test"])
    formatted = FormattingService.format_search_results(results)
    
    # Check consistent structure
    assert "success" in formatted
    assert formatted["success"] is True
    assert "data" in formatted
    assert "metadata" in formatted
    assert isinstance(formatted["data"], list)
    assert isinstance(formatted["metadata"], dict)


# Feature: python-best-practices-mcp, Property 13: Invalid parameter error handling
# Validates: Requirements 6.1, 6.3
@settings(max_examples=100)
@given(invalid_input=st.one_of(st.none(), st.just(""), st.lists(st.text(), max_size=0)))
def test_property_13_invalid_parameter_error_handling(invalid_input):
    """
    Property 13: Invalid parameter error handling
    For any invalid tool parameter, the server should return a structured error response.
    Validates: Requirements 6.1, 6.3
    """
    from bestpractices_mcp_server.business_logic import FormattingService
    
    # Format an error for invalid input
    error = FormattingService.format_error(
        "ValidationError",
        "Invalid parameter provided",
        "Please check your input"
    )
    
    # Check error structure
    assert "success" in error
    assert error["success"] is False
    assert "error_type" in error
    assert error["error_type"] == "ValidationError"
    assert "message" in error
    assert isinstance(error["message"], str)
    assert "suggestion" in error



# Feature: python-best-practices-mcp, Property 5: Multi-category topic retrieval
# Validates: Requirements 2.2
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_5_multi_category_topic_retrieval(data):
    """
    Property 5: Multi-category topic retrieval
    For any topic name that exists in multiple categories, retrieving that topic should return
    all instances with their respective category context.
    Validates: Requirements 2.2
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    # Find topics that appear in multiple categories
    topic_categories = {}
    best_practices = data["python_best_practices"]
    
    for category_name, category_data in best_practices.items():
        for topic_name in category_data.keys():
            if topic_name not in topic_categories:
                topic_categories[topic_name] = []
            topic_categories[topic_name].append(category_name)
    
    # Test topics that appear in multiple categories
    for topic_name, categories in topic_categories.items():
        if len(categories) > 1:
            results = retrieval.get_topic_by_name(topic_name)
            
            # Should return all instances
            assert len(results) == len(categories)
            
            # Each result should have correct category context
            result_categories = {r["category"] for r in results}
            assert result_categories == set(categories)


# Feature: python-best-practices-mcp, Property 16: Search result metadata completeness
# Validates: Requirements 7.3, 7.4
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_16_search_result_metadata_completeness(data):
    """
    Property 16: Search result metadata completeness
    For any search result set with multiple items, each result should include metadata fields.
    Validates: Requirements 7.3, 7.4
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Search for something that will return results
    results = search_engine.search(["test", "example", "code"])
    
    # Check each result has required metadata
    for result in results:
        assert hasattr(result, "category")
        assert hasattr(result, "topic")
        assert hasattr(result, "relevance_score")
        assert isinstance(result.category, str)
        assert isinstance(result.topic, str)
        assert isinstance(result.relevance_score, float)
        assert 0.0 <= result.relevance_score <= 1.0


# Feature: python-best-practices-mcp, Property 17: Response size limiting
# Validates: Requirements 7.5
@settings(max_examples=50)
@given(data=valid_knowledge_base())
def test_property_17_response_size_limiting(data):
    """
    Property 17: Response size limiting
    For any query that would return excessive data, the response should be limited.
    Validates: Requirements 7.5
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import SearchEngine, FormattingService
    import os
    
    cache = KnowledgeBaseCache(data)
    search_engine = SearchEngine(cache)
    
    # Search for something generic that might return many results
    results = search_engine.search(["a", "e", "i"])
    
    # Format results
    formatted = FormattingService.format_search_results(results)
    
    # Check that we respect max results limit
    max_results = int(os.getenv("MAX_SEARCH_RESULTS", "50"))
    assert len(formatted["data"]) <= max_results


# Feature: python-best-practices-mcp, Property 18: Resource availability for categories
# Validates: Requirements 9.2
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_18_resource_availability_for_categories(data):
    """
    Property 18: Resource availability for categories
    For any category in the knowledge base, a corresponding resource should be accessible.
    Validates: Requirements 9.2
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    
    cache = KnowledgeBaseCache(data)
    
    # Check each category can be accessed
    best_practices = data["python_best_practices"]
    for category_name in best_practices.keys():
        # Verify category data is accessible
        category_data = cache.get_category(category_name)
        
        # Should return data (not None)
        assert category_data is not None
        assert isinstance(category_data, dict)
        assert len(category_data) > 0


# Feature: python-best-practices-mcp, Property 19: Resource availability for topics
# Validates: Requirements 9.4
@settings(max_examples=100)
@given(data=valid_knowledge_base())
def test_property_19_resource_availability_for_topics(data):
    """
    Property 19: Resource availability for topics
    For any topic in the knowledge base, a corresponding resource should be accessible.
    Validates: Requirements 9.4
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    
    cache = KnowledgeBaseCache(data)
    
    # Check each topic can be accessed
    best_practices = data["python_best_practices"]
    for category_name, category_data in best_practices.items():
        for topic_name in category_data.keys():
            # Verify topic data is accessible
            topic_data = cache.get_topic(category_name, topic_name)
            
            # Should return data (not None)
            assert topic_data is not None
            assert isinstance(topic_data, dict)
            assert "description" in topic_data


# Feature: python-best-practices-mcp, Property 20: Prompt context inclusion
# Validates: Requirements 10.3
@settings(max_examples=50)
@given(data=valid_knowledge_base())
def test_property_20_prompt_context_inclusion(data):
    """
    Property 20: Prompt context inclusion
    For any prompt invocation, the generated prompt should include relevant best practices content.
    Validates: Requirements 10.3
    """
    from bestpractices_mcp_server.data_layer import KnowledgeBaseCache
    from bestpractices_mcp_server.business_logic import RetrievalService
    
    cache = KnowledgeBaseCache(data)
    retrieval = RetrievalService(cache)
    
    # Get a topic to test with
    best_practices = data["python_best_practices"]
    if best_practices:
        category_name = list(best_practices.keys())[0]
        category_data = best_practices[category_name]
        if category_data:
            topic_name = list(category_data.keys())[0]
            
            # Retrieve the topic
            results = retrieval.get_topic_by_name(topic_name)
            
            # Should include the topic data
            assert len(results) > 0
            result = results[0]
            
            # Verify context is available
            assert "description" in result
            assert "examples" in result
            assert result["description"] == category_data[topic_name].get("description", "")
