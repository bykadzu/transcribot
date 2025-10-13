"""
Test script for Magic Wand (AI Enhancement) feature
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from settings_manager import SettingsManager
from ai_provider_manager import AIProviderManager


def test_settings():
    """Test that AI settings are properly initialized"""
    print("Testing AI settings initialization...")
    settings = SettingsManager()
    
    # Check default AI settings exist (or set them if not)
    ai_provider = settings.get_setting("ai_provider")
    if ai_provider is None:
        print("  Note: AI settings not in existing config, using defaults")
        defaults = settings.get_default_settings()
        assert defaults["ai_provider"] == "openrouter"
        assert defaults["ai_openrouter_model"] == "openai/gpt-3.5-turbo"
        print("✓ AI settings defaults are correct")
    else:
        assert ai_provider == "openrouter"
        print("✓ AI settings initialized correctly")


def test_provider_manager():
    """Test AI Provider Manager initialization"""
    print("\nTesting AI Provider Manager...")
    settings = SettingsManager()
    ai_manager = AIProviderManager(settings)
    
    # Test provider configurations
    assert "openrouter" in ai_manager.PROVIDERS
    assert "openai" in ai_manager.PROVIDERS
    assert "anthropic" in ai_manager.PROVIDERS
    assert "google" in ai_manager.PROVIDERS
    assert "lmstudio" in ai_manager.PROVIDERS
    
    print("✓ All providers configured")
    
    # Test provider config retrieval
    openrouter_config = ai_manager.get_provider_config("openrouter")
    assert openrouter_config is not None
    assert openrouter_config['endpoint'] == 'https://openrouter.ai/api/v1/chat/completions'
    
    print("✓ Provider configurations accessible")


def test_text_chunking():
    """Test text chunking for long inputs"""
    print("\nTesting text chunking...")
    settings = SettingsManager()
    ai_manager = AIProviderManager(settings)
    
    # Short text - should not chunk
    short_text = "This is a short test."
    chunks = ai_manager._chunk_text_if_needed(short_text, "openai")
    assert len(chunks) == 1
    print("✓ Short text not chunked")
    
    # Very long text - should chunk
    long_text = "Test paragraph.\n\n" * 5000  # ~10k words
    chunks = ai_manager._chunk_text_if_needed(long_text, "openai")
    assert len(chunks) > 1
    print(f"✓ Long text chunked into {len(chunks)} parts")
    
    # Claude with huge context - should not chunk even for long text
    chunks_claude = ai_manager._chunk_text_if_needed(long_text, "anthropic")
    assert len(chunks_claude) == 1
    print("✓ Claude handles long text without chunking")


def test_error_handling():
    """Test error handling for missing API keys"""
    print("\nTesting error handling...")
    settings = SettingsManager()
    ai_manager = AIProviderManager(settings)
    
    # Try to enhance without API key
    result = ai_manager.enhance_text("Test text", "openrouter")
    assert result['success'] == False
    assert 'API key' in result['error']
    print("✓ Missing API key handled correctly")
    
    # Invalid provider
    result = ai_manager.enhance_text("Test text", "invalid_provider")
    assert result['success'] == False
    assert 'Unknown provider' in result['error']
    print("✓ Invalid provider handled correctly")


def test_prompt_quality():
    """Test that the correction prompt is well-formed"""
    print("\nTesting AI prompt...")
    settings = SettingsManager()
    ai_manager = AIProviderManager(settings)
    
    prompt = ai_manager.CORRECTION_PROMPT
    
    # Check prompt contains key instructions
    assert "grammar" in prompt.lower()
    assert "punctuation" in prompt.lower()
    assert "preserv" in prompt.lower()  # preserve/preserving
    assert "NOT" in prompt  # Emphasis on what not to do
    
    print("✓ Correction prompt is comprehensive")
    print(f"\nPrompt preview:\n{prompt[:200]}...")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Magic Wand Feature Tests")
    print("=" * 60)
    
    try:
        test_settings()
        test_provider_manager()
        test_text_chunking()
        test_error_handling()
        test_prompt_quality()
        
        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Add an API key in Settings > AI Enhancement")
        print("2. Transcribe some audio")
        print("3. Click the ✨ Magic Wand button to enhance")
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
