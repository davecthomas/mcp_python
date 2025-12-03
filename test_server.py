#!/usr/bin/env python3
"""
Simple test script to verify the MCP server components work correctly.
"""

import os
os.environ['BEST_PRACTICES_JSON_PATH'] = 'data/python_best_practices.json'

import bestpractices_mcp_server.server as server

def test_components():
    """Test all server components."""
    print("Testing Python Best Practices MCP Server Components\n")
    print("=" * 60)
    
    # Initialize
    print("\n1. Initializing components...")
    server.initialize_components()
    print("   ✓ Components initialized successfully")
    
    # Test cache
    print("\n2. Testing cache...")
    categories = server.cache.get_all_categories()
    print(f"   ✓ Found {len(categories)} categories: {', '.join(categories)}")
    
    # Test search
    print("\n3. Testing search engine...")
    results = server.search_engine.search(['type', 'hints'])
    print(f"   ✓ Search for 'type hints' returned {len(results)} results")
    if results:
        print(f"   - First result: {results[0].category}/{results[0].topic}")
    
    # Test retrieval
    print("\n4. Testing retrieval service...")
    topics = server.retrieval_service.get_topic_by_name('type_hints')
    print(f"   ✓ Retrieved {len(topics)} topic(s) for 'type_hints'")
    
    # Test category retrieval
    print("\n5. Testing category retrieval...")
    cat_data = server.retrieval_service.get_category_topics('general_coding')
    print(f"   ✓ Retrieved category with {len(cat_data.get('topics', {}))} topics")
    
    # Test list all topics
    print("\n6. Testing list all topics...")
    all_topics = server.retrieval_service.list_all_topics()
    total_topics = sum(cat['topic_count'] for cat in all_topics.values())
    print(f"   ✓ Found {total_topics} total topics across all categories")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed! Server is ready to run.")
    print("\nTo start the server, run:")
    print("  bestpractices-mcp-server")
    print("\nOr with uvx:")
    print("  uvx bestpractices-mcp-server")

if __name__ == "__main__":
    try:
        test_components()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
