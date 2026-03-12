"""
Orchestration Engine

The core orchestrator that coordinates all AI systems to create
the illusion of a single intelligent assistant.

This is the "brain" that makes WisperFlow feel like AGI.
"""

import threading
from typing import Dict, Optional, Callable, Any, List
from datetime import datetime

from .intent_classifier import IntentClassifier, IntentCategory
from .task_router import TaskRouter, RoutingStrategy
from .conversation_manager import ConversationManager, MessageRole

# Import advanced AI systems
try:
    from ..advanced_ai import SwarmOrchestrator, SwarmMode, UltraThinkMode, ReasoningMode, CouncilMode
    ADVANCED_AI_AVAILABLE = True
except ImportError:
    ADVANCED_AI_AVAILABLE = False
    SwarmOrchestrator = None
    UltraThinkMode = None
    CouncilMode = None


class OrchestrationEngine:
    """
    Main orchestration engine that coordinates all AI systems.

    This class is the central coordinator that:
    1. Receives user input
    2. Classifies intent and complexity
    3. Routes to appropriate AI provider
    4. Maintains conversation context
    5. Combines results into coherent responses
    6. Maintains personality and consistency
    """

    # Conversational AI system prompt
    CONVERSATION_PROMPT = """You are Jarvis, an intelligent AI assistant integrated into WisperFlow.

You are helpful, knowledgeable, and conversational. You can:
- Answer questions on any topic
- Help with coding, writing, analysis, and problem-solving
- Remember conversation context and follow-up questions
- Provide clear, concise, and accurate responses

Be friendly and natural in your responses. Adapt your communication style to the user's needs."""

    def __init__(
        self,
        ai_provider_manager,
        settings_manager,
        mode_manager=None,
        tts_manager=None,
        logger=None,
        mongo_memory=None,
        context_engine=None,
        search_manager=None,
        image_handler=None
    ):
        """
        Initialize orchestration engine

        Args:
            ai_provider_manager: AI provider manager for model access
            settings_manager: Settings manager
            mode_manager: Optional mode manager for context awareness
            tts_manager: Optional TTS manager for voice responses
            logger: Optional logger
            mongo_memory: Optional MongoMemory for persistent storage
            context_engine: Optional ContextEngine for environmental awareness
            search_manager: Optional SearchManager for web search
            image_handler: Optional ImageHandler for vision capabilities
        """
        self.ai_provider_manager = ai_provider_manager
        self.settings_manager = settings_manager
        self.mode_manager = mode_manager
        self.tts_manager = tts_manager
        self.logger = logger
        self.mongo_memory = mongo_memory
        self.context_engine = context_engine
        self.search_manager = search_manager
        self.image_handler = image_handler

        # Initialize sub-systems
        self.intent_classifier = IntentClassifier(mode_manager=mode_manager)
        self.task_router = TaskRouter(
            settings_manager=settings_manager,
            ai_provider_manager=ai_provider_manager,
            mode_manager=mode_manager
        )
        self.conversation_manager = ConversationManager(
            settings_manager=settings_manager,
            mode_manager=mode_manager,
            mongo_memory=mongo_memory
        )

        # State tracking
        self.is_processing = False
        self.last_response = None
        self.processing_lock = threading.Lock()

        # Initialize advanced AI systems if available
        if ADVANCED_AI_AVAILABLE:
            self.swarm = SwarmOrchestrator(ai_provider_manager, logger=logger)
            self.ultrathink = UltraThinkMode(ai_provider_manager, logger=logger)
            self.council = CouncilMode(ai_provider_manager, logger=logger)
            self._log("Advanced AI systems (Swarm, UltraThink, Council) initialized")
        else:
            self.swarm = None
            self.ultrathink = None
            self.council = None
            self._log("Advanced AI systems not available - using single model only")

        self._log("Orchestration engine initialized")

    def process(
        self,
        user_input: str,
        progress_callback: Optional[Callable[[str], None]] = None,
        async_mode: bool = False,
        images: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Process user input through orchestration pipeline

        Args:
            user_input: User's text input
            progress_callback: Optional callback for progress updates
            async_mode: If True, process asynchronously
            images: Optional list of base64-encoded images

        Returns:
            Dictionary with response data:
            {
                'success': bool,
                'text': str,              # Response text
                'should_speak': bool,     # Whether to speak response
                'actions': List[Dict],    # Actions to execute
                'metadata': Dict          # Additional metadata
            }
        """
        if async_mode:
            thread = threading.Thread(
                target=self._process_sync,
                args=(user_input, progress_callback, images)
            )
            thread.start()
            return {'success': True, 'async': True, 'message': 'Processing asynchronously'}

        return self._process_sync(user_input, progress_callback, images)

    def _process_sync(
        self,
        user_input: str,
        progress_callback: Optional[Callable[[str], None]] = None,
        images: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Synchronous processing pipeline

        Args:
            user_input: User input text
            progress_callback: Optional progress callback
            images: Optional list of base64-encoded images

        Returns:
            Response dictionary
        """
        try:
            with self.processing_lock:
                self.is_processing = True

                # Step 1: Add user message to conversation
                self._update_progress(progress_callback, "Processing input...")
                self.conversation_manager.add_user_message(user_input)

                # Step 1.5: Check if web search is needed
                search_results = None
                if self.search_manager and self.search_manager.should_search(user_input):
                    self._update_progress(progress_callback, "Searching the web...")
                    search_query = self.search_manager.extract_query(user_input)
                    search_results = self.search_manager.search(search_query)

                    if not search_results.get('success'):
                        self._log(f"Search failed: {search_results.get('error')}", level="warning")

                # Step 2: Classify intent and complexity
                self._update_progress(progress_callback, "Analyzing intent...")
                context_hints = self.conversation_manager.extract_context_hints()

                intent, complexity = self.intent_classifier.classify(
                    user_input,
                    context=context_hints
                )

                self._log(f"Intent: {intent.value}, Complexity: {complexity}")

                # Step 3: Get routing decision (strategy + model)
                self._update_progress(progress_callback, "Determining best approach...")
                routing_decision = self.task_router.get_routing_decision(
                    intent=intent,
                    complexity=complexity,
                    context=context_hints
                )

                strategy = routing_decision['strategy']
                provider = routing_decision['provider']
                model = routing_decision['model']

                self._log(f"Routing decision: {strategy} using {provider}/{model}")
                self._log(f"Reasoning: {routing_decision['reasoning']}")

                # Handle case where no provider is available
                if provider == 'none':
                    return self._create_error_response(
                        "No AI provider configured. Please add an API key in settings."
                    )

                # Step 4: Execute using appropriate strategy
                ai_response = self._execute_strategy(
                    strategy=strategy,
                    user_input=user_input,
                    intent=intent,
                    complexity=complexity,
                    provider=provider,
                    model=model,
                    progress_callback=progress_callback,
                    images=images,
                    search_results=search_results,
                    context=context_hints
                )

                if not ai_response['success']:
                    return ai_response

                # Step 5: Add assistant response to conversation
                response_text = ai_response['text']
                reasoning_text = ai_response.get('reasoning', None)  # Capture reasoning if available
                self.conversation_manager.add_assistant_message(
                    response_text,
                    metadata={
                        'provider': provider,
                        'model': model,
                        'intent': intent.value,
                        'complexity': complexity,
                        'timestamp': datetime.now().isoformat()
                    }
                )

                # Step 6: Determine if response should be spoken
                should_speak = self._should_speak_response(intent, complexity)

                # Step 7: Extract any actions from response
                actions = self._extract_actions(response_text, intent)

                # Step 8: Build final response
                metadata = {
                    'intent': intent.value,
                    'complexity': complexity,
                    'provider': provider,
                    'model': model,
                    'timestamp': datetime.now().isoformat(),
                    'is_followup': context_hints.get('is_followup', False)
                }

                # Add reasoning metadata if available
                if reasoning_text:
                    metadata['reasoning_mode'] = ai_response.get('reasoning_mode', 'planner_doer')
                    metadata['has_reasoning'] = True
                    # Optionally store reasoning (can be shown in debug mode)
                    if self.settings_manager.get_setting('agi_show_reasoning', False):
                        metadata['reasoning'] = reasoning_text[:500]  # Truncate for display

                response = {
                    'success': True,
                    'text': response_text,
                    'should_speak': should_speak,
                    'actions': actions,
                    'metadata': metadata
                }

                self.last_response = response
                return response

        except Exception as e:
            self._log(f"Error in orchestration: {e}", level="error")
            return self._create_error_response(f"Orchestration error: {str(e)}")

        finally:
            self.is_processing = False

    def _execute_strategy(
        self,
        strategy: RoutingStrategy,
        user_input: str,
        intent: IntentCategory,
        complexity: int,
        provider: str,
        model: str,
        progress_callback: Optional[Callable[[str], None]] = None,
        images: Optional[list] = None,
        search_results: Optional[Dict] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Execute the appropriate strategy (single model, swarm, council, or ultrathink)

        Args:
            strategy: Routing strategy to use
            user_input: User's input
            intent: Intent category
            complexity: Complexity score
            provider: Provider name
            model: Model name
            progress_callback: Progress callback
            images: Optional images
            search_results: Optional search results
            context: Optional context

        Returns:
            Response dictionary
        """
        import asyncio

        # Single model strategy (traditional)
        if strategy == 'single_model':
            # Use reasoning layer for high complexity
            use_reasoning_layer = self.settings_manager.get_setting('agi_enable_reasoning_layer', True)
            reasoning_threshold = self.settings_manager.get_setting('agi_reasoning_threshold', 8)

            if use_reasoning_layer and complexity >= reasoning_threshold:
                self._update_progress(progress_callback, f"Thinking with {model}...")
                return self._process_with_reasoning_layer(
                    user_input=user_input,
                    intent=intent,
                    complexity=complexity,
                    provider=provider,
                    model=model,
                    progress_callback=progress_callback,
                    images=images,
                    search_results=search_results
                )
            else:
                self._update_progress(progress_callback, f"Thinking with {model}...")
                return self._get_ai_response(
                    provider=provider,
                    model=model,
                    intent=intent,
                    user_input=user_input,
                    progress_callback=progress_callback,
                    images=images,
                    search_results=search_results
                )

        # Swarm strategies
        elif strategy in ['swarm_quick', 'swarm_hive']:
            if not self.swarm:
                self._log("Swarm not available, falling back to single model", level="warning")
                return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

            mode = SwarmMode.QUICK if strategy == 'swarm_quick' else SwarmMode.HIVE_MIND
            self._update_progress(progress_callback, f"🐝 Activating {mode.value} swarm...")

            # Run swarm in async context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                max_agents = self.settings_manager.get_setting('swarm_max_agents', 2)
                result = loop.run_until_complete(
                    self.swarm.execute_swarm(
                        query=user_input,
                        mode=mode,
                        context=search_results.get('formatted') if search_results else None,
                        max_agents=max_agents,
                        progress_callback=progress_callback
                    )
                )
                loop.close()

                if result.success:
                    return {
                        'success': True,
                        'text': result.final_answer,
                        'metadata': {
                            'strategy': strategy,
                            'confidence': result.confidence,
                            'agents_used': len(result.worker_responses),
                            'mode': result.mode.value
                        }
                    }
                else:
                    return self._create_error_response(f"Swarm failed: {result.final_answer}")
            except Exception as e:
                self._log(f"Swarm execution error: {e}", level="error")
                return self._create_error_response(f"Swarm error: {str(e)}")

        # Council strategy
        elif strategy == 'council':
            if not self.council:
                self._log("Council not available, falling back to single model", level="warning")
                return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

            self._update_progress(progress_callback, "🏛️ Consulting the Council...")

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self.council.consult_council(
                        query=user_input,
                        context=search_results.get('formatted') if search_results else None,
                        progress_callback=progress_callback
                    )
                )
                loop.close()

                return {
                    'success': True,
                    'text': result.winning_answer,
                    'metadata': {
                        'strategy': strategy,
                        'confidence': result.confidence,
                        'winner': result.winner.name,
                        'votes': f"{result.votes_received}/{result.total_votes}",
                        'consensus': result.consensus
                    }
                }
            except Exception as e:
                self._log(f"Council execution error: {e}", level="error")
                return self._create_error_response(f"Council error: {str(e)}")

        # UltraThink strategy
        elif strategy == 'ultrathink':
            if not self.ultrathink:
                self._log("UltraThink not available, falling back to swarm or single model", level="warning")
                if self.swarm:
                    return self._execute_strategy('swarm_hive', user_input, intent, complexity, provider, model, progress_callback, images, search_results, context)
                else:
                    return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

            self._update_progress(progress_callback, "🧠 Activating UltraThink Mode...")

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self.ultrathink.think(
                        query=user_input,
                        context=search_results.get('formatted') if search_results else None,
                        complexity=complexity,
                        reasoning_mode=ReasoningMode.HTOAP,
                        progress_callback=progress_callback
                    )
                )
                loop.close()

                if result.success:
                    return {
                        'success': True,
                        'text': result.final_answer,
                        'metadata': {
                            'strategy': strategy,
                            'confidence': result.confidence,
                            'agents_participated': result.agents_participated,
                            'reasoning_depth': result.reasoning_depth,
                            'perspectives': result.perspectives_considered,
                            'consensus': result.consensus_strength
                        }
                    }
                else:
                    return self._create_error_response(f"UltraThink failed: {result.final_answer}")
            except Exception as e:
                self._log(f"UltraThink execution error: {e}", level="error")
                return self._create_error_response(f"UltraThink error: {str(e)}")

        # Unknown strategy, fall back to single model
        else:
            self._log(f"Unknown strategy: {strategy}, falling back to single model", level="warning")
            return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

    def _get_ai_response(
        self,
        provider: str,
        model: str,
        intent: IntentCategory,
        user_input: str,
        progress_callback: Optional[Callable[[str], None]] = None,
        images: Optional[list] = None,
        search_results: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Get response from AI provider

        Args:
            provider: Provider name
            model: Model name
            intent: Intent category
            user_input: User input text
            progress_callback: Progress callback
            images: Optional list of base64-encoded images
            search_results: Optional web search results

        Returns:
            Response dictionary
        """
        try:
            # Build prompt based on intent
            prompt = self._build_prompt(intent, user_input, search_results=search_results)

            # For providers that support it, use conversation context
            if self.intent_classifier.requires_context(intent):
                # Use conversation manager to get context
                context_messages = self.conversation_manager.get_context(max_tokens=4000)

                # If provider supports message history, use it
                if provider in ['openrouter', 'openai', 'anthropic']:
                    # These providers support message arrays
                    # We'll need to modify enhance_text to support this
                    # For now, just use the latest message
                    pass

            # If images are present, use vision API
            if images and len(images) > 0:
                result = self.ai_provider_manager.enhance_text_with_vision(
                    text=prompt,
                    images=images,
                    provider=provider,
                    progress_callback=progress_callback,
                    system_prompt=self.CONVERSATION_PROMPT
                )
            else:
                # Get response from AI provider manager with conversational system prompt
                result = self.ai_provider_manager.enhance_text(
                    text=prompt,
                    provider=provider,
                    progress_callback=progress_callback,
                    system_prompt=self.CONVERSATION_PROMPT
                )

            return result

        except Exception as e:
            self._log(f"Error getting AI response: {e}", level="error")
            return self._create_error_response(f"AI provider error: {str(e)}")

    def _build_htoap_reasoning_prompt(self, user_input: str, complexity: int, intent: IntentCategory, search_results: Optional[Dict] = None) -> str:
        """
        Build HToAP reasoning prompt for Planner stage

        This tells the model to use structured reasoning (CoT, ToT, etc.)
        based on complexity/entropy level.

        Args:
            user_input: User's query
            complexity: HToAP entropy score (1-10)
            intent: Intent category
            search_results: Optional web search results to inject

        Returns:
            Reasoning prompt with HToAP instructions
        """
        # Inject web search results if available
        search_prefix = ""
        if search_results and search_results.get('success') and self.search_manager:
            search_prefix = self.search_manager.format_for_prompt(search_results) + "\n\n"
        # Determine HToAP reasoning mode based on entropy
        if complexity <= 4:
            # Low entropy: Linear CoT
            reasoning_instructions = (
                "Use Linear Chain-of-Thought reasoning:\n"
                "- Break down into 2-3 clear steps\n"
                "- Be concise and direct\n"
                "- Focus on clarity\n"
                "- Output your step-by-step thinking"
            )
        elif complexity <= 7:
            # Medium entropy: Structured reasoning
            reasoning_instructions = (
                "Use Structured reasoning:\n"
                "- Break down into 3-5 logical steps\n"
                "- Consider key factors and trade-offs\n"
                "- Use comparisons where helpful\n"
                "- Show your reasoning process clearly"
            )
        else:
            # High entropy: Full HToAP
            if intent in [IntentCategory.CODE_ANALYZE, IntentCategory.CODE_GENERATE, IntentCategory.WORKFLOW]:
                # ToT mode for structured/code tasks
                reasoning_instructions = (
                    "Use Tree of Thoughts (ToT) reasoning:\n"
                    "1. Generate 3-4 different approaches\n"
                    "2. Evaluate pros/cons of each\n"
                    "3. Select the best approach with reasoning\n"
                    "4. Show your exploration tree\n"
                    "Entropy: High (8-10/10)"
                )
            else:
                # Full HToAP for ambiguous/complex questions
                reasoning_instructions = (
                    "Use Hybrid Tree of Adaptive Priorities (HToAP):\n"
                    "1. Break into 2-3 prioritized sub-questions\n"
                    "2. Use ToT for structured parts, adaptive reasoning for ambiguous parts\n"
                    "3. Explore multiple viewpoints\n"
                    "4. Show reasoning structure with branches\n"
                    "5. Note any uncertainties or trade-offs\n"
                    f"Entropy: High ({complexity}/10)"
                )

        return f"""REASONING TASK (Planner Stage):

{reasoning_instructions}

{search_prefix}Query: {user_input}

Show your reasoning process below. This will be used to generate the final response.

REASONING:"""

    def _process_with_reasoning_layer(
        self,
        user_input: str,
        intent: IntentCategory,
        complexity: int,
        provider: str,
        model: str,
        progress_callback: Optional[Callable[[str], None]] = None,
        images: Optional[list] = None,
        search_results: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Two-stage Planner + Doer pipeline

        Stage 1 (Planner): Generate structured reasoning using HToAP
        Stage 2 (Doer): Convert reasoning into user-friendly response

        Args:
            user_input: User query
            intent: Intent category
            complexity: Entropy score
            provider: AI provider
            model: Model name
            progress_callback: Progress callback
            images: Optional list of base64-encoded images
            search_results: Optional web search results

        Returns:
            Response dictionary with both reasoning and final answer
        """
        try:
            # STAGE 1: PLANNER (Thinking Layer)
            # Note: We don't show "Planner" details to user - keep it magical
            # Only show generic "thinking" message

            # Build HToAP reasoning prompt
            reasoning_prompt = self._build_htoap_reasoning_prompt(user_input, complexity, intent, search_results)

            # Get reasoning from Planner with conversational system prompt
            reasoning_result = self.ai_provider_manager.enhance_text(
                text=reasoning_prompt,
                provider=provider,
                progress_callback=None,  # Don't pass callback for internal stage
                system_prompt=self.CONVERSATION_PROMPT
            )

            reasoning_text = reasoning_result.get('text', '')

            if not reasoning_text:
                # Fallback to direct response if reasoning fails
                return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

            # STAGE 2: DOER (Response Layer)
            # Again, don't reveal internal process to user

            # Build synthesis prompt
            synthesis_prompt = f"""Based on this reasoning:

{reasoning_text}

Now provide a clear, user-friendly response to the original query: "{user_input}"

Keep your response concise and focused. Don't repeat the reasoning - just give the answer.

RESPONSE:"""

            # Get final response from Doer with conversational system prompt
            final_result = self.ai_provider_manager.enhance_text(
                text=synthesis_prompt,
                provider=provider,
                progress_callback=progress_callback,
                system_prompt=self.CONVERSATION_PROMPT
            )

            # Attach reasoning metadata for debugging
            final_result['reasoning'] = reasoning_text
            final_result['reasoning_mode'] = 'planner_doer'

            return final_result

        except Exception as e:
            self._log(f"Error in reasoning layer: {e}", level="error")
            # Fallback to single-stage
            return self._get_ai_response(provider, model, intent, user_input, progress_callback, images, search_results)

    def _build_prompt(self, intent: IntentCategory, user_input: str, search_results: Optional[Dict] = None) -> str:
        """
        Build appropriate prompt based on intent (single-stage fallback)

        Args:
            intent: Intent category
            user_input: User input
            search_results: Optional web search results to inject

        Returns:
            Formatted prompt
        """
        # Inject environmental context if available
        context_prefix = ""
        if self.context_engine:
            context_text = self.context_engine.get_context_for_ai()
            if context_text:
                context_prefix = f"[CONTEXT: {context_text}]\n\n"

        # Inject web search results if available
        search_prefix = ""
        if search_results and search_results.get('success') and self.search_manager:
            search_prefix = self.search_manager.format_for_prompt(search_results) + "\n\n"

        # Build intent-specific prompt
        if intent == IntentCategory.CODE_GENERATE:
            prompt = f"Write clean, well-documented code for the following request:\n\n{user_input}"

        elif intent == IntentCategory.CODE_ANALYZE:
            prompt = f"Analyze the following code and provide insights:\n\n{user_input}"

        elif intent == IntentCategory.CODE_EXPLAIN:
            prompt = f"Explain the following code clearly and concisely:\n\n{user_input}"

        elif intent == IntentCategory.CONTENT_WRITE:
            prompt = f"Write professional content for:\n\n{user_input}"

        elif intent == IntentCategory.CONTENT_SUMMARIZE:
            prompt = f"Summarize the following concisely:\n\n{user_input}"

        else:
            # Default: return user input as-is
            prompt = user_input

        # Add context and search prefixes
        return context_prefix + search_prefix + prompt

    def _should_speak_response(self, intent: IntentCategory, complexity: int) -> bool:
        """
        Determine if response should be spoken via TTS

        Args:
            intent: Intent category
            complexity: Complexity score

        Returns:
            True if response should be spoken
        """
        # Check user preference
        auto_speak = self.settings_manager.get_setting('agi_auto_speak', False)

        if not auto_speak:
            return False

        # Don't speak very long responses
        if complexity >= 8:
            return False

        # Don't speak code or technical content
        if intent in [
            IntentCategory.CODE_GENERATE,
            IntentCategory.CODE_ANALYZE,
            IntentCategory.CODE_REVIEW
        ]:
            return False

        return True

    def _extract_actions(self, response_text: str, intent: IntentCategory) -> List[Dict]:
        """
        Extract actionable items from response

        Args:
            response_text: AI response text
            intent: Intent category

        Returns:
            List of action dictionaries
        """
        actions = []

        # For action intents, parse the response for actions
        if self.intent_classifier.is_action_intent(intent):
            # This is a placeholder - would need more sophisticated parsing
            # or structured output from AI

            if intent == IntentCategory.ACTION_FILE:
                # Try to extract file operations
                # Example: "Creating file example.txt"
                pass

            elif intent == IntentCategory.ACTION_SYSTEM:
                # Try to extract system commands
                pass

        return actions

    def _update_progress(self, callback: Optional[Callable[[str], None]], message: str):
        """
        Update progress via callback

        Args:
            callback: Progress callback function
            message: Progress message
        """
        if callback:
            callback(message)

    def _log(self, message: str, level: str = "info"):
        """
        Log message

        Args:
            message: Log message
            level: Log level (info, warning, error)
        """
        if self.logger:
            if level == "error":
                self.logger.error(message)
            elif level == "warning":
                self.logger.warning(message)
            else:
                self.logger.info(message)
        else:
            print(f"[Orchestration] {message}")

    def _create_error_response(self, error_message: str) -> Dict[str, Any]:
        """
        Create standardized error response

        Args:
            error_message: Error message

        Returns:
            Error response dictionary
        """
        return {
            'success': False,
            'text': error_message,
            'should_speak': False,
            'actions': [],
            'metadata': {
                'error': True,
                'timestamp': datetime.now().isoformat()
            }
        }

    # Public API methods

    def start_conversation(self, mode: str = None):
        """
        Start a new conversation session

        Args:
            mode: Optional context mode
        """
        if mode is None and self.mode_manager:
            current_mode = self.mode_manager.get_current_mode()
            mode = current_mode.value if current_mode else "general"

        self.conversation_manager.start_session(mode=mode or "general")
        self.intent_classifier.reset_conversation()
        self._log(f"Started new conversation in {mode} mode")

    def end_conversation(self, save: bool = True):
        """
        End current conversation session

        Args:
            save: Whether to save session
        """
        self.conversation_manager.end_session(save=save)
        self.intent_classifier.reset_conversation()
        self._log("Ended conversation session")

    def get_conversation_history(self) -> List[Dict]:
        """
        Get current conversation history

        Returns:
            List of messages
        """
        session = self.conversation_manager.get_or_create_session()
        return session.messages

    def clear_conversation(self, keep_summary: bool = True):
        """
        Clear conversation history

        Args:
            keep_summary: Whether to keep conversation summary
        """
        session = self.conversation_manager.get_or_create_session()
        session.clear_history(keep_summary=keep_summary)
        self.intent_classifier.reset_conversation()
        self._log("Cleared conversation history")

    def get_stats(self) -> Dict:
        """
        Get orchestration statistics

        Returns:
            Dictionary with stats
        """
        router_stats = self.task_router.get_routing_stats()
        session_list = self.conversation_manager.get_session_list()

        return {
            'routing': router_stats,
            'sessions': {
                'total': len(session_list),
                'active': self.conversation_manager.active_session is not None
            },
            'is_processing': self.is_processing
        }

    def set_preference(self, key: str, value: Any):
        """
        Set orchestration preference

        Args:
            key: Preference key
            value: Preference value
        """
        self.settings_manager.set_setting(f"agi_{key}", value)
        self._log(f"Set preference {key} = {value}")

    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        Get orchestration preference

        Args:
            key: Preference key
            default: Default value

        Returns:
            Preference value
        """
        return self.settings_manager.get_setting(f"agi_{key}", default)
