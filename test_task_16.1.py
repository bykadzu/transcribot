"""
Test Script for Task 16.1: History Search Implementation
Tests search by text content, date range, and language filtering
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from history_manager import HistoryManager
from datetime import datetime, timedelta


def test_history_search():
    """Test the history search functionality"""
    print("=" * 60)
    print("Task 16.1: History Search Implementation Test")
    print("=" * 60)
    
    # Create a test history manager
    history_manager = HistoryManager()
    
    # Clear existing history for clean test
    history_manager.clear_history()
    
    # Add test entries with different languages and dates
    print("\n1. Adding test entries...")
    
    test_entries = [
        {
            "text": "This is a test transcription about Python programming",
            "duration": 30,
            "language": "English"
        },
        {
            "text": "Another transcription discussing machine learning algorithms",
            "duration": 45,
            "language": "English"
        },
        {
            "text": "Esta es una transcripción en español sobre inteligencia artificial",
            "duration": 25,
            "language": "Spanish"
        },
        {
            "text": "Ceci est une transcription en français sur la technologie",
            "duration": 35,
            "language": "French"
        },
        {
            "text": "Python is a great programming language for data science",
            "duration": 20,
            "language": "English"
        }
    ]
    
    for entry_data in test_entries:
        entry = history_manager.add_entry(
            entry_data["text"],
            entry_data["duration"],
            entry_data["language"]
        )
        if entry:
            print(f"   ✓ Added: {entry_data['language']} - {entry_data['text'][:50]}...")
    
    total_entries = len(history_manager.get_entries())
    print(f"\n   Total entries in history: {total_entries}")
    
    # Test 1: Search by text content
    print("\n2. Testing text search...")
    print("   Searching for 'Python'...")
    results = history_manager.search_entries(query="Python")
    print(f"   Found {len(results)} results:")
    for result in results:
        print(f"      - {result['text'][:60]}...")
    
    assert len(results) == 2, f"Expected 2 results for 'Python', got {len(results)}"
    print("   ✓ Text search working correctly")
    
    # Test 2: Search by language
    print("\n3. Testing language filter...")
    print("   Filtering by 'Spanish'...")
    results = history_manager.search_entries(language="Spanish")
    print(f"   Found {len(results)} results:")
    for result in results:
        print(f"      - {result['language']}: {result['text'][:60]}...")
    
    assert len(results) == 1, f"Expected 1 Spanish result, got {len(results)}"
    assert results[0]['language'] == "Spanish", "Result should be in Spanish"
    print("   ✓ Language filter working correctly")
    
    # Test 3: Search by date range
    print("\n4. Testing date range filter...")
    
    # Get today's date
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    tomorrow = today + timedelta(days=1)
    
    print(f"   Filtering from {today.strftime('%Y-%m-%d')} to {tomorrow.strftime('%Y-%m-%d')}...")
    results = history_manager.search_entries(
        date_from=today.strftime("%Y-%m-%d"),
        date_to=tomorrow.strftime("%Y-%m-%d")
    )
    print(f"   Found {len(results)} results (all entries should be from today)")
    
    assert len(results) == total_entries, f"Expected {total_entries} results for today, got {len(results)}"
    print("   ✓ Date range filter working correctly")
    
    # Test 4: Combined search
    print("\n5. Testing combined search (text + language)...")
    print("   Searching for 'transcription' in English...")
    results = history_manager.search_entries(query="transcription", language="English")
    print(f"   Found {len(results)} results:")
    for result in results:
        print(f"      - {result['language']}: {result['text'][:60]}...")
    
    assert len(results) == 2, f"Expected 2 English results with 'transcription', got {len(results)}"
    print("   ✓ Combined search working correctly")
    
    # Test 5: Case-insensitive search
    print("\n6. Testing case-insensitive search...")
    print("   Searching for 'PYTHON' (uppercase)...")
    results = history_manager.search_entries(query="PYTHON")
    print(f"   Found {len(results)} results")
    
    assert len(results) == 2, f"Expected 2 results for case-insensitive search, got {len(results)}"
    print("   ✓ Case-insensitive search working correctly")
    
    # Test 6: No results
    print("\n7. Testing search with no results...")
    print("   Searching for 'nonexistent'...")
    results = history_manager.search_entries(query="nonexistent")
    print(f"   Found {len(results)} results")
    
    assert len(results) == 0, f"Expected 0 results, got {len(results)}"
    print("   ✓ Empty results handled correctly")
    
    # Test 7: All filters combined
    print("\n8. Testing all filters combined...")
    print("   Searching for 'programming' in English from today...")
    results = history_manager.search_entries(
        query="programming",
        language="English",
        date_from=today.strftime("%Y-%m-%d")
    )
    print(f"   Found {len(results)} results:")
    for result in results:
        print(f"      - {result['text'][:60]}...")
    
    assert len(results) == 2, f"Expected 2 results, got {len(results)}"
    print("   ✓ All filters combined working correctly")
    
    print("\n" + "=" * 60)
    print("✓ All Task 16.1 tests passed successfully!")
    print("=" * 60)
    print("\nFeatures implemented:")
    print("  • Search by text content (case-insensitive)")
    print("  • Filter by language")
    print("  • Filter by date range (from/to)")
    print("  • Combined filters support")
    print("  • Empty results handling")
    print("\nUI Components added:")
    print("  • Search bar with real-time filtering")
    print("  • Language dropdown filter")
    print("  • Date range inputs (from/to)")
    print("  • Clear search button")
    print("  • Clear all filters button")
    print("  • Results count display")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_history_search()
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
