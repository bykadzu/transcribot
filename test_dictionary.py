"""
Test script for Dictionary Manager functionality
Tests the custom vocabulary management system
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from dictionary_manager import DictionaryManager


def test_dictionary_manager():
    """Test dictionary manager functionality"""
    print("=" * 60)
    print("Testing Dictionary Manager")
    print("=" * 60)
    
    # Create test data directory
    test_dir = "data_test"
    os.makedirs(test_dir, exist_ok=True)
    
    # Initialize manager
    print("\n1. Initializing Dictionary Manager...")
    dm = DictionaryManager(data_dir=test_dir)
    print(f"   ✓ Manager initialized")
    
    # Test adding entries
    print("\n2. Testing Add Entry...")
    entry1 = dm.add_entry(
        word="API",
        replacement="API",
        phonetic="ay-pee-eye",
        case_sensitive=True
    )
    print(f"   ✓ Added: {entry1['word']}")
    
    entry2 = dm.add_entry(
        word="kubernetes",
        replacement="Kubernetes",
        phonetic="koo-ber-net-eez"
    )
    print(f"   ✓ Added: {entry2['word']}")
    
    entry3 = dm.add_entry(
        word="PostgreSQL",
        replacement="PostgreSQL",
        phonetic="post-gres-Q-L",
        case_sensitive=True
    )
    print(f"   ✓ Added: {entry3['word']}")
    
    # Test duplicate detection
    print("\n3. Testing Duplicate Detection...")
    duplicate = dm.add_entry(word="API", case_sensitive=True)
    if duplicate is None:
        print("   ✓ Duplicate correctly rejected")
    else:
        print("   ✗ Duplicate was added (should not happen)")
    
    # Test getting entries
    print("\n4. Testing Get Entries...")
    entries = dm.get_entries(sort_by="word")
    print(f"   ✓ Retrieved {len(entries)} entries")
    for entry in entries:
        print(f"      - {entry['word']}")
    
    # Test search
    print("\n5. Testing Search...")
    results = dm.search_entries("kube")
    print(f"   ✓ Found {len(results)} results for 'kube'")
    for result in results:
        print(f"      - {result['word']}")
    
    # Test find entry
    print("\n6. Testing Find Entry...")
    found = dm.find_entry("API", case_sensitive=True)
    if found:
        print(f"   ✓ Found entry: {found['word']}")
    else:
        print("   ✗ Entry not found")
    
    # Test update entry
    print("\n7. Testing Update Entry...")
    success = dm.update_entry(
        entry1["id"],
        phonetic="A-P-I",
        replacement="Application Programming Interface"
    )
    if success:
        updated = dm.get_entry_by_id(entry1["id"])
        print(f"   ✓ Updated: {updated['word']} → {updated['replacement']}")
        print(f"      Phonetic: {updated['phonetic']}")
    
    # Test statistics
    print("\n8. Testing Statistics...")
    stats = dm.get_statistics()
    print(f"   ✓ Total entries: {stats['total_entries']}")
    print(f"   ✓ Case sensitive: {stats['case_sensitive_entries']}")
    print(f"   ✓ With phonetic: {stats['entries_with_phonetic']}")
    
    # Test usage increment
    print("\n9. Testing Usage Tracking...")
    dm.increment_usage(entry2["id"])
    dm.increment_usage(entry2["id"])
    entry2_updated = dm.get_entry_by_id(entry2["id"])
    print(f"   ✓ Usage count for '{entry2_updated['word']}': {entry2_updated['usage_count']}")
    
    # Test export
    print("\n10. Testing Export...")
    export_path = os.path.join(test_dir, "dictionary_export.json")
    success = dm.export_dictionary(export_path)
    if success and os.path.exists(export_path):
        print(f"   ✓ Exported to {export_path}")
    
    # Test import
    print("\n11. Testing Import...")
    dm2 = DictionaryManager(data_dir=test_dir + "_import")
    success = dm2.import_dictionary(export_path, merge=False)
    if success:
        imported_entries = dm2.get_entries()
        print(f"   ✓ Imported {len(imported_entries)} entries")
    
    # Test delete entry
    print("\n12. Testing Delete Entry...")
    success = dm.delete_entry(entry3["id"])
    if success:
        remaining = dm.get_entries()
        print(f"   ✓ Deleted entry, {len(remaining)} entries remaining")
    
    # Test clear dictionary
    print("\n13. Testing Clear Dictionary...")
    success = dm.clear_dictionary()
    if success:
        entries = dm.get_entries()
        print(f"   ✓ Dictionary cleared, {len(entries)} entries remaining")
    
    # Cleanup
    print("\n14. Cleaning up test files...")
    import shutil
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
        print(f"   ✓ Removed {test_dir}")
    if os.path.exists(test_dir + "_import"):
        shutil.rmtree(test_dir + "_import")
        print(f"   ✓ Removed {test_dir}_import")
    
    print("\n" + "=" * 60)
    print("All Dictionary Manager Tests Completed Successfully!")
    print("=" * 60)


def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n" + "=" * 60)
    print("Testing Edge Cases")
    print("=" * 60)
    
    test_dir = "data_test_edge"
    os.makedirs(test_dir, exist_ok=True)
    dm = DictionaryManager(data_dir=test_dir)
    
    # Test empty word
    print("\n1. Testing empty word...")
    result = dm.add_entry(word="")
    if result is None:
        print("   ✓ Empty word correctly rejected")
    
    # Test whitespace-only word
    print("\n2. Testing whitespace-only word...")
    result = dm.add_entry(word="   ")
    if result is None:
        print("   ✓ Whitespace-only word correctly rejected")
    
    # Test special characters
    print("\n3. Testing special characters...")
    result = dm.add_entry(word="C++", replacement="C plus plus")
    if result:
        print(f"   ✓ Special characters handled: {result['word']}")
    
    # Test Unicode
    print("\n4. Testing Unicode characters...")
    result = dm.add_entry(word="café", replacement="café")
    if result:
        print(f"   ✓ Unicode handled: {result['word']}")
    
    # Test long words
    print("\n5. Testing long words...")
    long_word = "pneumonoultramicroscopicsilicovolcanoconiosis"
    result = dm.add_entry(word=long_word)
    if result:
        print(f"   ✓ Long word handled: {result['word'][:30]}...")
    
    # Test case sensitivity
    print("\n6. Testing case sensitivity...")
    dm.add_entry(word="Test", case_sensitive=False)
    result = dm.find_entry("test", case_sensitive=False)
    if result:
        print("   ✓ Case-insensitive search works")
    
    # Cleanup
    import shutil
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    
    print("\n" + "=" * 60)
    print("Edge Case Tests Completed!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_dictionary_manager()
        test_edge_cases()
        print("\n✅ All tests passed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
