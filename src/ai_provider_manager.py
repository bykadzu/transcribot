"""
AI Provider Manager Module
Handles AI-powered text enhancement via multiple providers
"""

import requests
import json
import time
from typing import Optional, Dict, Any, Callable


class AIProviderManager:
    """Manages AI provider integrations for text enhancement"""
    
    # Provider configurations
    PROVIDERS = {
        'openrouter': {
            'name': 'OpenRouter',
            'endpoint': 'https://openrouter.ai/api/v1/chat/completions',
            'default_model': 'openai/gpt-4o-mini',
            'models': [
                'openai/gpt-4o-mini',
                'openai/gpt-4o',
                'openai/gpt-4.1',
                'openai/gpt-4.1-mini',
                'anthropic/claude-opus-4.1',
                'anthropic/claude-sonnet-4.5',
                'anthropic/claude-sonnet-4',
                'anthropic/claude-haiku-3.5',
                'google/gemini-2.5-pro',
                'google/gemini-2.5-flash',
                'meta-llama/llama-4-maverick:free',
                'meta-llama/llama-3.3-70b-instruct',
                'qwen/qwen-2.5-72b-instruct'
            ]
        },
        'openai': {
            'name': 'OpenAI',
            'endpoint': 'https://api.openai.com/v1/chat/completions',
            'default_model': 'gpt-4o-mini',
            'models': [
                'gpt-4o-mini',
                'gpt-4o',
                'gpt-4.1',
                'gpt-4.1-mini',
                'gpt-4.1-nano',
                'gpt-4-turbo',
                'gpt-3.5-turbo'
            ]
        },
        'anthropic': {
            'name': 'Anthropic Claude',
            'endpoint': 'https://api.anthropic.com/v1/messages',
            'default_model': 'claude-sonnet-4',
            'models': [
                'claude-opus-4.1',
                'claude-sonnet-4.5',
                'claude-sonnet-4',
                'claude-haiku-3.5',
                'claude-haiku-3'
            ]
        },
        'google': {
            'name': 'Google Gemini',
            'endpoint': 'https://generativelanguage.googleapis.com/v1beta2/models',
            'default_model': 'gemini-2.5-pro',
            'models': [
                'gemini-2.5-pro',
                'gemini-2.5-flash',
                'gemini-1.5-pro',
                'gemini-1.5-flash'
            ]
        },
        'lmstudio': {
            'name': 'LM Studio (Local)',
            'endpoint': 'http://localhost:1234/v1/chat/completions',
            'default_model': 'local-model',
            'models': ['local-model']  # Will be populated dynamically
        }
    }
    
    # System prompt for grammar/writing correction
    CORRECTION_PROMPT = """You are a professional transcription editor. Your task is to correct grammar, punctuation, capitalization, and writing issues in the provided transcription while:

1. Preserving the original meaning and content exactly
2. Maintaining all technical terms, proper nouns, and domain-specific jargon
3. Keeping the same structure and paragraph breaks
4. NOT adding or removing any information
5. NOT changing the tone or style significantly
6. Fixing obvious transcription errors (misheard words)

Return ONLY the corrected text without any explanations, comments, or meta-text."""

    def __init__(self, settings_manager):
        """Initialize AI Provider Manager"""
        self.settings_manager = settings_manager
        self.timeout = 60  # 60 second timeout for API calls
        self.max_retries = 3
        
    def get_provider_config(self, provider: str) -> Optional[Dict]:
        """Get configuration for a specific provider"""
        return self.PROVIDERS.get(provider)
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a provider from settings"""
        key_name = f"ai_{provider}_api_key"
        return self.settings_manager.get_setting(key_name)
    
    def get_selected_model(self, provider: str) -> str:
        """Get selected model for a provider"""
        model_key = f"ai_{provider}_model"
        config = self.get_provider_config(provider)
        default = config['default_model'] if config else None
        return self.settings_manager.get_setting(model_key, default)
    
    def validate_api_key(self, provider: str, api_key: str) -> tuple[bool, str]:
        """
        Validate an API key by making a test request
        Returns (success, message)
        """
        try:
            # Make a minimal test request
            test_text = "Hello world"
            result = self._make_request(provider, test_text, api_key, test_mode=True)
            
            if result['success']:
                return True, "API key is valid"
            else:
                return False, result.get('error', 'Unknown error')
                
        except Exception as e:
            return False, str(e)
    
    def enhance_text(
        self, 
        text: str, 
        provider: str,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Dict[str, Any]:
        """
        Enhance text using the specified AI provider
        
        Args:
            text: The text to enhance
            provider: Provider ID (openrouter, openai, anthropic, google, lmstudio)
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dict with 'success', 'text', 'error', 'tokens_used' keys
        """
        # Validate provider
        if provider not in self.PROVIDERS:
            return {
                'success': False,
                'error': f'Unknown provider: {provider}'
            }
        
        # Get API key
        api_key = self.get_api_key(provider)
        if not api_key:
            return {
                'success': False,
                'error': f'No API key configured for {self.PROVIDERS[provider]["name"]}'
            }
        
        # Update progress
        if progress_callback:
            progress_callback(f"Connecting to {self.PROVIDERS[provider]['name']}...")
        
        # Check text length and chunk if necessary
        chunks = self._chunk_text_if_needed(text, provider)
        
        if len(chunks) > 1 and progress_callback:
            progress_callback(f"Processing {len(chunks)} chunks...")
        
        # Process each chunk
        results = []
        for i, chunk in enumerate(chunks):
            if progress_callback and len(chunks) > 1:
                progress_callback(f"Processing chunk {i+1}/{len(chunks)}...")
            
            result = self._make_request(provider, chunk, api_key)
            
            if not result['success']:
                return result
            
            results.append(result['text'])
        
        # Combine results
        final_text = '\n\n'.join(results)
        
        return {
            'success': True,
            'text': final_text,
            'tokens_used': sum(r.get('tokens_used', 0) for r in [result] if isinstance(result, dict))
        }
    
    def _chunk_text_if_needed(self, text: str, provider: str) -> list[str]:
        """
        Split text into chunks if it exceeds model context limits
        Returns list of text chunks
        """
        # Rough token estimation: 1 token ≈ 4 characters
        estimated_tokens = len(text) // 4
        
        # Context limits by provider (conservative estimates)
        limits = {
            'openrouter': 4000,  # Depends on model
            'openai': 4000,      # gpt-3.5-turbo default
            'anthropic': 100000, # Claude has huge context
            'google': 30000,     # Gemini Pro
            'lmstudio': 4000     # Depends on local model
        }
        
        limit = limits.get(provider, 4000)
        
        # If within limit, return as single chunk
        if estimated_tokens < limit * 0.8:  # Use 80% of limit for safety
            return [text]
        
        # Split into chunks by paragraphs
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for para in paragraphs:
            para_length = len(para) // 4
            
            if current_length + para_length > limit * 0.8:
                # Save current chunk and start new one
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_length = para_length
            else:
                current_chunk.append(para)
                current_length += para_length
        
        # Add final chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    def _make_request(
        self, 
        provider: str, 
        text: str, 
        api_key: str,
        test_mode: bool = False
    ) -> Dict[str, Any]:
        """Make API request to provider with retry logic"""
        
        for attempt in range(self.max_retries):
            try:
                if provider == 'openrouter':
                    return self._request_openrouter(text, api_key, test_mode)
                elif provider == 'openai':
                    return self._request_openai(text, api_key, test_mode)
                elif provider == 'anthropic':
                    return self._request_anthropic(text, api_key, test_mode)
                elif provider == 'google':
                    return self._request_google(text, api_key, test_mode)
                elif provider == 'lmstudio':
                    return self._request_lmstudio(text, api_key, test_mode)
                    
            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return {
                    'success': False,
                    'error': 'Request timed out. Please try again.'
                }
            except requests.exceptions.ConnectionError:
                return {
                    'success': False,
                    'error': f'Could not connect to {self.PROVIDERS[provider]["name"]}. Check your internet connection.'
                }
            except Exception as e:
                return {
                    'success': False,
                    'error': f'Unexpected error: {str(e)}'
                }
        
        return {
            'success': False,
            'error': 'Max retries exceeded'
        }
    
    def _request_openrouter(self, text: str, api_key: str, test_mode: bool = False) -> Dict:
        """Make request to OpenRouter API"""
        model = self.get_selected_model('openrouter')
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': self.CORRECTION_PROMPT},
                {'role': 'user', 'content': text}
            ],
            'temperature': 0.0
        }
        
        if test_mode:
            payload['max_tokens'] = 10  # Minimal for testing
        
        response = requests.post(
            self.PROVIDERS['openrouter']['endpoint'],
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        return self._parse_openai_style_response(response, 'OpenRouter')
    
    def _request_openai(self, text: str, api_key: str, test_mode: bool = False) -> Dict:
        """Make request to OpenAI API"""
        model = self.get_selected_model('openai')
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': self.CORRECTION_PROMPT},
                {'role': 'user', 'content': text}
            ],
            'temperature': 0.0
        }
        
        if test_mode:
            payload['max_tokens'] = 10
        
        response = requests.post(
            self.PROVIDERS['openai']['endpoint'],
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        return self._parse_openai_style_response(response, 'OpenAI')
    
    def _request_anthropic(self, text: str, api_key: str, test_mode: bool = False) -> Dict:
        """Make request to Anthropic Claude API"""
        model = self.get_selected_model('anthropic')
        
        headers = {
            'x-api-key': api_key,
            'anthropic-version': '2023-06-01',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': model,
            'messages': [
                {'role': 'user', 'content': f"{self.CORRECTION_PROMPT}\n\n{text}"}
            ],
            'max_tokens': 10 if test_mode else 10000,
            'temperature': 0.0
        }
        
        response = requests.post(
            self.PROVIDERS['anthropic']['endpoint'],
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            return self._parse_error_response(response, 'Anthropic')
        
        data = response.json()
        
        # Anthropic returns content as array of segments
        corrected_text = ''.join(
            segment.get('text', '') 
            for segment in data.get('content', [])
            if segment.get('type') == 'text'
        )
        
        return {
            'success': True,
            'text': corrected_text,
            'tokens_used': data.get('usage', {}).get('input_tokens', 0) + 
                          data.get('usage', {}).get('output_tokens', 0)
        }
    
    def _request_google(self, text: str, api_key: str, test_mode: bool = False) -> Dict:
        """Make request to Google Gemini API"""
        model = self.get_selected_model('google')
        
        # Google uses API key as query parameter
        url = f"{self.PROVIDERS['google']['endpoint']}/{model}:generateText?key={api_key}"
        
        prompt_text = f"{self.CORRECTION_PROMPT}\n\n{text}"
        
        payload = {
            'prompt': {'text': prompt_text},
            'temperature': 0.0,
            'maxOutputTokens': 100 if test_mode else 10240,
            'candidateCount': 1
        }
        
        response = requests.post(
            url,
            json=payload,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            return self._parse_error_response(response, 'Google Gemini')
        
        data = response.json()
        
        # Check for safety filters
        if not data.get('candidates'):
            return {
                'success': False,
                'error': 'Content was blocked by safety filters'
            }
        
        corrected_text = data['candidates'][0].get('output', '')
        
        return {
            'success': True,
            'text': corrected_text,
            'tokens_used': 0  # Google doesn't return token count in this format
        }
    
    def _request_lmstudio(self, text: str, api_key: str, test_mode: bool = False) -> Dict:
        """Make request to LM Studio (local, OpenAI-compatible)"""
        # LM Studio uses OpenAI-compatible API
        # API key might not be required for local, but we'll include it if provided
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        if api_key and api_key != 'not-needed':
            headers['Authorization'] = f'Bearer {api_key}'
        
        # Get custom endpoint if configured
        custom_endpoint = self.settings_manager.get_setting('ai_lmstudio_endpoint')
        endpoint = custom_endpoint or self.PROVIDERS['lmstudio']['endpoint']
        
        payload = {
            'messages': [
                {'role': 'system', 'content': self.CORRECTION_PROMPT},
                {'role': 'user', 'content': text}
            ],
            'temperature': 0.0
        }
        
        if test_mode:
            payload['max_tokens'] = 10
        
        response = requests.post(
            endpoint,
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        return self._parse_openai_style_response(response, 'LM Studio')
    
    def _parse_openai_style_response(self, response: requests.Response, provider_name: str) -> Dict:
        """Parse OpenAI-style API response (used by OpenRouter, OpenAI, LM Studio)"""
        if response.status_code != 200:
            return self._parse_error_response(response, provider_name)
        
        try:
            data = response.json()
            corrected_text = data['choices'][0]['message']['content']
            tokens_used = data.get('usage', {}).get('total_tokens', 0)
            
            return {
                'success': True,
                'text': corrected_text,
                'tokens_used': tokens_used
            }
        except (KeyError, IndexError) as e:
            return {
                'success': False,
                'error': f'Unexpected response format from {provider_name}'
            }
    
    def _parse_error_response(self, response: requests.Response, provider_name: str) -> Dict:
        """Parse error response from API"""
        try:
            error_data = response.json()
            error_msg = error_data.get('error', {})
            
            if isinstance(error_msg, dict):
                message = error_msg.get('message', str(error_msg))
            else:
                message = str(error_msg)
            
            # Handle common errors with user-friendly messages
            if response.status_code == 401:
                message = f'Invalid API key for {provider_name}'
            elif response.status_code == 429:
                message = f'Rate limit exceeded for {provider_name}. Please try again later.'
            elif response.status_code == 402:
                message = f'Insufficient credits for {provider_name}'
            elif response.status_code == 403:
                message = f'Access denied. Check your {provider_name} API key permissions.'
            elif response.status_code == 404:
                message = f'Model not found or not available for {provider_name}'
            
            return {
                'success': False,
                'error': message
            }
        except:
            return {
                'success': False,
                'error': f'{provider_name} error: {response.status_code}'
            }
