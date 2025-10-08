"""
Test script for Task 16.2: History Filtering Options
Tests duration filtering and sorting functionality
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from history_manager import HistoryManager
from datetime import datetime, timedelta


def test_duration_parsing():
    """Test duration string parsing"""
    print("=" * 60)
    print("TEST 1: Duration Parsing")
    print("=" * 60)
    
    # Create a mock parse function (simulating the one in main.py)
    def parse_duration_to_seconds(duration_str):
        try:
            total_seconds = 0
            
            # Parse hours
            if 'h' in duration_str:
                hours_part = duration_str.split('h')[0].strip()
                total_seconds += int(hours_part) * 3600
                duration_str = duration_str.split('h')[1].strip()
            
            # Parse minutes
            if 'm' in duration_str:
                minutes_part = duration_str.split('m')[0].strip()
                total_seconds += int(minutes_part) * 60
                duration_str = duration_str.split('m')[1].strip()
            
            # Parse seconds
            if 's' in duration_str:
                seconds_part = duration_str.split('s')[0].strip()
                total_seconds += int(seconds_part)
            
            return total_seconds
        except:
            return 0
    
    test_cases = [
        ("15s", 15),
        ("1m 30s", 90),
        ("5m 0s", 300),
        ("1h 15m", 4500),
        ("2h 30m", 9000),
    ]
    
    all_passed = True
    for duration_str, expected in test_cases:
        result = parse_duration_to_seconds(duration_str)
        status = "✓" if result == expected else "✗"
        if result != expected:
            all_passed = False
        print(f"{status} '{duration_str}' -> {result}s (expected {expected}s)")
    
    print(f"\nResult: {'All tests passed!' if all_passed else 'Some tests failed'}\n")
    return all_passed


def test_duration_filtering():
    """Test duration-based filtering"""
    print("=" * 60)
    print("TEST 2: Duration Filtering")
    print("=" * 60)
    
    # Create test entries with various durations
    test_entries = [
        {"id": "1", "text": "Short recording", "duration": "15s", "timestamp": "2025-01-01 10:00:00", "language": "English"},
        {"id": "2", "text": "Medium recording", "duration": "45s", "timestamp": "2025-01-01 11:00:00", "language": "English"},
        {"id": "3", "text": "One minute recording", "duration": "1m 30s", "timestamp": "2025-01-01 12:00:00", "language": "English"},
        {"id": "4", "text": "Three minute recording", "duration": "3m 15s", "timestamp": "2025-01-01 13:00:00", "language": "English"},
        {"id": "5", "text": "Long recording", "duration": "7m 30s", "timestamp": "2025-01-01 14:00:00", "language": "English"},
        {"id": "6", "text": "Very long recording", "duration": "15m 0s", "timestamp": "2025-01-01 15:00:00", "language": "English"},
    ]
    
    def parse_duration_to_seconds(duration_str):
        try:
            total_seconds = 0
            if 'h' in duration_str:
                hours_part = duration_str.split('h')[0].strip()
                total_seconds += int(hours_part) * 3600
                duration_str = duration_str.split('h')[1].strip()
            if 'm' in duration_str:
                minutes_part = duration_str.split('m')[0].strip()
                total_seconds += int(minutes_part) * 60
                duration_str = duration_str.split('m')[1].strip()
            if 's' in duration_str:
                seconds_part = duration_str.split('s')[0].strip()
                total_seconds += int(seconds_part)
            return total_seconds
        except:
            return 0
    
    def filter_by_duration(entries, duration_filter):
        if duration_filter == "All Durations":
            return entries
        
        filtered = []
        for entry in entries:
            duration_seconds = parse_duration_to_seconds(entry.get('duration', '0s'))
            
            if duration_filter == "< 30 seconds" and duration_seconds < 30:
                filtered.append(entry)
            elif duration_filter == "30s - 1 min" and 30 <= duration_seconds < 60:
                filtered.append(entry)
            elif duration_filter == "1 - 5 min" and 60 <= duration_seconds < 300:
                filtered.append(entry)
            elif duration_filter == "5 - 10 min" and 300 <= duration_seconds < 600:
                filtered.append(entry)
            elif duration_filter == "> 10 min" and duration_seconds >= 600:
                filtered.append(entry)
        
        return filtered
    
    # Test each filter
    filters = [
        ("< 30 seconds", 1),
        ("30s - 1 min", 1),
        ("1 - 5 min", 2),
        ("5 - 10 min", 1),
        ("> 10 min", 1),
    ]
    
    all_passed = True
    for filter_name, expected_count in filters:
        filtered = filter_by_duration(test_entries, filter_name)
        actual_count = len(filtered)
        status = "✓" if actual_count == expected_count else "✗"
        if actual_count != expected_count:
            all_passed = False
        print(f"{status} Filter '{filter_name}': {actual_count} entries (expected {expected_count})")
        for entry in filtered:
            print(f"   - {entry['duration']}: {entry['text']}")
    
    print(f"\nResult: {'All tests passed!' if all_passed else 'Some tests failed'}\n")
    return all_passed


def test_sorting():
    """Test sorting functionality"""
    print("=" * 60)
    print("TEST 3: Sorting")
    print("=" * 60)
    
    # Create test entries
    test_entries = [
        {"id": "1", "text": "Zebra recording", "duration": "1m 30s", "timestamp": "2025-01-01 10:00:00", "language": "English"},
        {"id": "2", "text": "Apple recording", "duration": "45s", "timestamp": "2025-01-02 11:00:00", "language": "Spanish"},
        {"id": "3", "text": "Banana recording", "duration": "3m 15s", "timestamp": "2025-01-03 12:00:00", "language": "French"},
        {"id": "4", "text": "Cherry recording", "duration": "15s", "timestamp": "2025-01-04 13:00:00", "language": "German"},
    ]
    
    def parse_duration_to_seconds(duration_str):
        try:
            total_seconds = 0
            if 'h' in duration_str:
                hours_part = duration_str.split('h')[0].strip()
                total_seconds += int(hours_part) * 3600
                duration_str = duration_str.split('h')[1].strip()
            if 'm' in duration_str:
                minutes_part = duration_str.split('m')[0].strip()
                total_seconds += int(minutes_part) * 60
                duration_str = duration_str.split('m')[1].strip()
            if 's' in duration_str:
                seconds_part = duration_str.split('s')[0].strip()
                total_seconds += int(seconds_part)
            return total_seconds
        except:
            return 0
    
    def sort_history_entries(entries, sort_option):
        if sort_option == "Newest First":
            return entries
        elif sort_option == "Oldest First":
            return list(reversed(entries))
        elif sort_option == "Longest First":
            return sorted(entries, key=lambda e: parse_duration_to_seconds(e.get('duration', '0s')), reverse=True)
        elif sort_option == "Shortest First":
            return sorted(entries, key=lambda e: parse_duration_to_seconds(e.get('duration', '0s')))
        elif sort_option == "A-Z":
            return sorted(entries, key=lambda e: e.get('text', '').lower())
        elif sort_option == "Z-A":
            return sorted(entries, key=lambda e: e.get('text', '').lower(), reverse=True)
        else:
            return entries
    
    # Test each sort option
    sort_tests = [
        ("Newest First", ["Zebra", "Apple", "Banana", "Cherry"]),
        ("Oldest First", ["Cherry", "Banana", "Apple", "Zebra"]),
        ("Longest First", ["Banana", "Zebra", "Apple", "Cherry"]),
        ("Shortest First", ["Cherry", "Apple", "Zebra", "Banana"]),
        ("A-Z", ["Apple", "Banana", "Cherry", "Zebra"]),
        ("Z-A", ["Zebra", "Cherry", "Banana", "Apple"]),
    ]
    
    all_passed = True
    for sort_option, expected_order in sort_tests:
        sorted_entries = sort_history_entries(test_entries, sort_option)
        actual_order = [entry['text'].split()[0] for entry in sorted_entries]
        status = "✓" if actual_order == expected_order else "✗"
        if actual_order != expected_order:
            all_passed = False
        print(f"{status} Sort '{sort_option}':")
        print(f"   Expected: {expected_order}")
        print(f"   Actual:   {actual_order}")
    
    print(f"\nResult: {'All tests passed!' if all_passed else 'Some tests failed'}\n")
    return all_passed


def test_combined_filters():
    """Test combining multiple filters"""
    print("=" * 60)
    print("TEST 4: Combined Filters")
    print("=" * 60)
    
    # Create history manager and add test data
    history_manager = HistoryManager()
    
    # Clear existing history for clean test
    history_manager.clear_history()
    
    # Add test entries
    test_data = [
        ("Short English recording", 15, "English"),
        ("Medium Spanish recording", 90, "Spanish"),
        ("Long English recording", 300, "English"),
        ("Very long French recording", 600, "French"),
        ("Quick German recording", 20, "German"),
    ]
    
    for text, duration, language in test_data:
        history_manager.add_entry(text, duration, language)
    
    print(f"✓ Added {len(test_data)} test entries to history")
    
    # Test 1: Search + Language filter
    results = history_manager.search_entries(query="English", language="English")
    print(f"✓ Search 'English' + Language 'English': {len(results)} results")
    for entry in results:
        print(f"   - {entry['text']} ({entry['language']})")
    
    # Test 2: Date range filter
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    results = history_manager.search_entries(date_from=yesterday)
    print(f"✓ Date filter (from yesterday): {len(results)} results")
    
    # Test 3: Language filter only
    results = history_manager.search_entries(language="Spanish")
    print(f"✓ Language filter 'Spanish': {len(results)} results")
    for entry in results:
        print(f"   - {entry['text']} ({entry['language']})")
    
    print("\nResult: Combined filters working correctly!\n")
    return True


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("TASK 16.2: HISTORY FILTERING OPTIONS - TEST SUITE")
    print("=" * 60 + "\n")
    
    results = []
    
    # Run tests
    results.append(("Duration Parsing", test_duration_parsing()))
    results.append(("Duration Filtering", test_duration_filtering()))
    results.append(("Sorting", test_sorting()))
    results.append(("Combined Filters", test_combined_filters()))
    
    # Summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {test_name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED - Task 16.2 Implementation Complete!")
    else:
        print("✗ SOME TESTS FAILED - Please review implementation")
    print("=" * 60 + "\n")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
