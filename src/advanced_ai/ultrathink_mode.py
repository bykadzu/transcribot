"""
UltraThink Mode - Ultimate AI Intelligence
==========================================

Combines the best of all systems:
- Swarm Intelligence (multiple specialized agents)
- Deep Reasoning (Chain-of-Thought, Tree of Thoughts, HToAP)
- Council Voting (democratic decision-making)
- Fast Iteration with Grok

This is the most powerful AI mode, designed for:
- Complex problem-solving
- Multi-step reasoning
- Creative and analytical thinking combined
- High-confidence answers

How it works:
1. SWARM PHASE: Multiple specialized agents tackle different aspects
2. REASONING PHASE: Each agent uses deep reasoning (CoT, ToT, HToAP)
3. VOTING PHASE: Agents vote on best approaches and solutions
4. SYNTHESIS PHASE: Queen synthesizes into final ultra-high-quality answer
"""

import asyncio
import logging
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .swarm_orchestrator import SwarmOrchestrator, SwarmMode, SwarmResponse
from .council_mode import CouncilMode, CouncilResult


class ReasoningMode(Enum):
    """Reasoning strategies for deep thinking"""
    CHAIN_OF_THOUGHT = "cot"          # Linear step-by-step
    TREE_OF_THOUGHTS = "tot"          # Explore multiple paths
    HTOAP = "htoap"                   # Hybrid Tree of Adaptive Priorities
    FAST_REASONING = "fast"           # Grok fast reasoning mode


@dataclass
class UltraThinkResponse:
    """Response from UltraThink mode"""
    success: bool
    final_answer: str
    confidence: float                  # 0-1, very high confidence expected

    # Phase results
    swarm_response: Optional[SwarmResponse] = None
    council_result: Optional[CouncilResult] = None
    reasoning_traces: List[Dict] = field(default_factory=list)  # Reasoning from each agent

    # Metadata
    total_time: float = 0.0
    phases_completed: List[str] = field(default_factory=list)
    agents_participated: int = 0
    tokens_used: int = 0

    # Quality metrics
    reasoning_depth: int = 0           # How many reasoning steps
    perspectives_considered: int = 0   # How many different viewpoints
    consensus_strength: float = 0.0    # Agreement between agents


class UltraThinkMode:
    """
    UltraThink - The ultimate AI reasoning system

    Combines swarm intelligence with deep reasoning and democratic voting
    to produce the highest quality AI responses possible.
    """

    def __init__(
        self,
        ai_provider_manager,
        logger=None,
        enable_council: bool = True,
        enable_swarm: bool = True
    ):
        """
        Initialize UltraThink mode

        Args:
            ai_provider_manager: AI provider for model access
            logger: Optional logger
            enable_council: Enable council voting phase
            enable_swarm: Enable swarm intelligence phase
        """
        self.ai_provider = ai_provider_manager
        self.logger = logger or logging.getLogger(__name__)

        # Initialize sub-systems
        self.swarm = SwarmOrchestrator(ai_provider_manager, logger) if enable_swarm else None
        self.council = CouncilMode(ai_provider_manager, logger) if enable_council else None

        self.enable_council = enable_council
        self.enable_swarm = enable_swarm

        self.logger.info("UltraThink mode initialized")

    async def think(
        self,
        query: str,
        context: Optional[str] = None,
        complexity: int = 10,  # Always assume max complexity
        reasoning_mode: ReasoningMode = ReasoningMode.HTOAP,
        progress_callback: Optional[callable] = None
    ) -> UltraThinkResponse:
        """
        Execute UltraThink reasoning on a query

        Args:
            query: User's query or problem
            context: Optional context information
            complexity: Complexity score (1-10, defaults to max)
            reasoning_mode: Deep reasoning strategy to use
            progress_callback: Optional progress updates

        Returns:
            UltraThinkResponse with high-confidence answer
        """
        start_time = datetime.now()
        phases_completed = []
        reasoning_traces = []

        if progress_callback:
            progress_callback("🧠 UltraThink Mode Activated")
            progress_callback("━" * 50)

        try:
            # PHASE 1: SWARM INTELLIGENCE
            # Multiple specialized agents tackle different aspects with deep reasoning
            swarm_response = None
            if self.enable_swarm and self.swarm:
                if progress_callback:
                    progress_callback("\n🐝 PHASE 1: Swarm Intelligence + Deep Reasoning")

                swarm_response = await self._swarm_with_reasoning(
                    query,
                    context,
                    reasoning_mode,
                    progress_callback
                )

                phases_completed.append("swarm_reasoning")

                # Collect reasoning traces
                for worker in swarm_response.worker_responses:
                    reasoning_traces.append({
                        'agent': worker['agent'],
                        'role': worker['role'],
                        'reasoning': worker.get('response', ''),
                        'response_time': worker.get('response_time', 0)
                    })

            # PHASE 2: COUNCIL VOTING
            # Multiple models vote on best approach and solution
            council_result = None
            if self.enable_council and self.council:
                if progress_callback:
                    progress_callback("\n🏛️ PHASE 2: Council Deliberation & Voting")

                # Build enhanced query with swarm insights
                enhanced_query = self._build_enhanced_query(query, swarm_response, context)

                council_result = await self.council.consult_council(
                    query=enhanced_query,
                    context=context,
                    progress_callback=progress_callback
                )

                phases_completed.append("council_voting")

            # PHASE 3: ULTRA SYNTHESIS
            # Combine swarm + council into ultimate answer
            if progress_callback:
                progress_callback("\n✨ PHASE 3: Ultra Synthesis")

            final_synthesis = await self._ultra_synthesize(
                query=query,
                swarm_response=swarm_response,
                council_result=council_result,
                reasoning_mode=reasoning_mode,
                progress_callback=progress_callback
            )

            phases_completed.append("ultra_synthesis")

            # Calculate metrics
            total_time = (datetime.now() - start_time).total_seconds()

            # Count agents participated
            agents_count = 0
            if swarm_response:
                agents_count += len(swarm_response.worker_responses)
            if council_result:
                agents_count += len(council_result.all_responses)

            # Calculate confidence (combine swarm and council confidence)
            confidence = self._calculate_ultra_confidence(swarm_response, council_result)

            # Calculate quality metrics
            reasoning_depth = len(reasoning_traces)
            perspectives = agents_count
            consensus = self._calculate_consensus(swarm_response, council_result)

            # Count tokens
            tokens_used = 0
            if swarm_response:
                for worker in swarm_response.worker_responses:
                    tokens_used += worker.get('tokens_used', 0)
            if council_result:
                for response in council_result.all_responses:
                    tokens_used += response.tokens_used

            response = UltraThinkResponse(
                success=True,
                final_answer=final_synthesis['answer'],
                confidence=confidence,
                swarm_response=swarm_response,
                council_result=council_result,
                reasoning_traces=reasoning_traces,
                total_time=total_time,
                phases_completed=phases_completed,
                agents_participated=agents_count,
                tokens_used=tokens_used,
                reasoning_depth=reasoning_depth,
                perspectives_considered=perspectives,
                consensus_strength=consensus
            )

            if progress_callback:
                progress_callback("\n" + "━" * 50)
                progress_callback(
                    f"✅ UltraThink Complete!\n"
                    f"   • {agents_count} agents participated\n"
                    f"   • {reasoning_depth} reasoning traces\n"
                    f"   • {confidence:.0%} confidence\n"
                    f"   • {total_time:.1f}s total time"
                )

            return response

        except Exception as e:
            self.logger.error(f"UltraThink failed: {e}", exc_info=True)

            return UltraThinkResponse(
                success=False,
                final_answer=f"UltraThink mode encountered an error: {str(e)}",
                confidence=0.0,
                total_time=(datetime.now() - start_time).total_seconds(),
                phases_completed=phases_completed
            )

    async def _swarm_with_reasoning(
        self,
        query: str,
        context: Optional[str],
        reasoning_mode: ReasoningMode,
        progress_callback: Optional[callable]
    ) -> SwarmResponse:
        """
        Execute swarm intelligence with deep reasoning

        Each agent uses specified reasoning mode (CoT, ToT, HToAP)
        """
        # Add reasoning instructions to context
        reasoning_context = self._build_reasoning_context(query, reasoning_mode)

        enhanced_context = f"{context}\n\n{reasoning_context}" if context else reasoning_context

        # Execute swarm with enhanced context
        return await self.swarm.execute_swarm(
            query=query,
            mode=SwarmMode.HIVE_MIND,  # Use persistent mode for complex reasoning
            context=enhanced_context,
            max_agents=2,  # Keep agent count lean for speed
            progress_callback=progress_callback
        )

    def _build_reasoning_context(self, query: str, reasoning_mode: ReasoningMode) -> str:
        """Build reasoning instructions for agents"""

        if reasoning_mode == ReasoningMode.CHAIN_OF_THOUGHT:
            return """[REASONING MODE: Chain of Thought]
Think step-by-step. Show your reasoning process clearly:
1. Break down the problem
2. Solve each step sequentially
3. Explain your thinking at each stage
4. Arrive at final answer"""

        elif reasoning_mode == ReasoningMode.TREE_OF_THOUGHTS:
            return """[REASONING MODE: Tree of Thoughts]
Explore multiple solution paths:
1. Generate 3-4 different approaches
2. Evaluate pros/cons of each path
3. Explore the most promising branches
4. Select best path with reasoning
5. Show your exploration tree"""

        elif reasoning_mode == ReasoningMode.HTOAP:
            return """[REASONING MODE: Hybrid Tree of Adaptive Priorities]
Use advanced adaptive reasoning:
1. Identify key sub-problems and prioritize
2. Use ToT for structured parts, adaptive reasoning for ambiguous parts
3. Explore multiple viewpoints and perspectives
4. Consider trade-offs and uncertainties
5. Build reasoning tree with branch priorities
6. Synthesize insights into coherent solution"""

        elif reasoning_mode == ReasoningMode.FAST_REASONING:
            return """[REASONING MODE: Fast Reasoning]
Use Grok-style fast reasoning:
1. Quickly identify core problem
2. Apply most direct solution path
3. Verify reasoning is sound
4. Provide concise, accurate answer"""

        return ""

    def _build_enhanced_query(
        self,
        original_query: str,
        swarm_response: Optional[SwarmResponse],
        context: Optional[str]
    ) -> str:
        """Build enhanced query with swarm insights for council"""

        if not swarm_response or not swarm_response.success:
            return original_query

        # Extract key insights from swarm
        swarm_insights = []
        for worker in swarm_response.worker_responses:
            swarm_insights.append(
                f"• {worker['agent']}: {worker['response'][:200]}..."
            )

        insights_text = '\n'.join(swarm_insights)

        enhanced = f"""Original Query: {original_query}

Swarm Intelligence Phase provided these insights:
{insights_text}

Queen's Synthesis:
{swarm_response.queen_synthesis[:300]}...

Now, provide your best answer to the original query, considering these insights."""

        return enhanced

    async def _ultra_synthesize(
        self,
        query: str,
        swarm_response: Optional[SwarmResponse],
        council_result: Optional[CouncilResult],
        reasoning_mode: ReasoningMode,
        progress_callback: Optional[callable]
    ) -> Dict:
        """
        Ultra synthesis: Combine swarm and council into ultimate answer

        Uses the most powerful model (Claude Sonnet 4.5) for final synthesis
        """

        if progress_callback:
            progress_callback("  🔮 Synthesizing ultimate answer...")

        # Build synthesis prompt
        synthesis_parts = [f"Original Query: {query}\n"]

        if swarm_response and swarm_response.success:
            synthesis_parts.append(f"""
SWARM INTELLIGENCE PHASE:
The swarm produced this answer with {swarm_response.confidence:.0%} confidence:
{swarm_response.final_answer}

Swarm Reasoning:
{swarm_response.queen_synthesis}
""")

        if council_result:
            synthesis_parts.append(f"""
COUNCIL DELIBERATION PHASE:
The council voted for this answer ({council_result.votes_received}/{council_result.total_votes} votes):
Winner: {council_result.winner.emoji} {council_result.winner.name}
{council_result.winning_answer}
""")

        synthesis_parts.append("""
Your task: Synthesize the ULTIMATE answer by:
1. Combining the best insights from swarm and council
2. Resolving any contradictions
3. Enhancing with additional reasoning if needed
4. Providing the most comprehensive, accurate, high-quality answer possible

This is UltraThink mode - aim for perfection.

FINAL ULTIMATE ANSWER:
""")

        synthesis_prompt = '\n'.join(synthesis_parts)

        # Use Claude Sonnet 4.5 for best synthesis
        result = await self._call_synthesizer(synthesis_prompt)

        if result.get('success'):
            return {
                'answer': result['text'],
                'reasoning': 'Combined swarm intelligence + council voting + ultra synthesis'
            }
        else:
            # Fallback: return best available answer
            if council_result and council_result.winning_answer:
                return {
                    'answer': council_result.winning_answer,
                    'reasoning': 'Council winner (synthesis failed)'
                }
            elif swarm_response and swarm_response.final_answer:
                return {
                    'answer': swarm_response.final_answer,
                    'reasoning': 'Swarm synthesis (council unavailable)'
                }
            else:
                return {
                    'answer': 'UltraThink mode failed to produce answer',
                    'reasoning': 'All phases failed'
                }

    def _calculate_ultra_confidence(
        self,
        swarm_response: Optional[SwarmResponse],
        council_result: Optional[CouncilResult]
    ) -> float:
        """Calculate combined confidence from swarm and council"""

        confidences = []

        if swarm_response and swarm_response.success:
            confidences.append(swarm_response.confidence)

        if council_result:
            confidences.append(council_result.confidence)

        if not confidences:
            return 0.5  # Default moderate confidence

        # Average confidence, but boost if both agree
        avg_confidence = sum(confidences) / len(confidences)

        # If both swarm and council participated, boost confidence
        if len(confidences) == 2:
            # Add 10% boost for multi-phase validation
            return min(avg_confidence + 0.1, 1.0)

        return avg_confidence

    def _calculate_consensus(
        self,
        swarm_response: Optional[SwarmResponse],
        council_result: Optional[CouncilResult]
    ) -> float:
        """Calculate consensus strength across all agents"""

        # Simple heuristic: both phases having high confidence indicates consensus
        if swarm_response and council_result:
            # Both phases completed - strong consensus
            return (swarm_response.confidence + council_result.confidence) / 2
        elif swarm_response:
            return swarm_response.confidence * 0.8  # Slightly lower without council
        elif council_result:
            return council_result.confidence * 0.8
        else:
            return 0.5

    async def _call_synthesizer(self, prompt: str) -> Dict:
        """Call the synthesis model (Claude Sonnet 4.5)"""

        loop = asyncio.get_event_loop()

        result = await loop.run_in_executor(
            None,
            self._call_synthesizer_sync,
            prompt
        )

        return result

    def _call_synthesizer_sync(self, prompt: str) -> Dict:
        """Synchronous call to synthesis model"""
        try:
            import requests

            api_key = self.ai_provider.get_api_key('openrouter')

            if not api_key:
                return {
                    'success': False,
                    'error': 'API key not configured',
                    'text': ''
                }

            # Use Claude Sonnet 4.5 for best synthesis
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "anthropic/claude-sonnet-4.5",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 4000,
                "temperature": 0.5  # Balanced for quality synthesis
            }

            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()

            data = response.json()

            if 'choices' in data and len(data['choices']) > 0:
                text = data['choices'][0]['message']['content']
                tokens_used = data.get('usage', {}).get('total_tokens', 0)

                return {
                    'success': True,
                    'text': text,
                    'tokens_used': tokens_used
                }
            else:
                return {
                    'success': False,
                    'error': 'No response from API',
                    'text': ''
                }

        except Exception as e:
            self.logger.error(f"Synthesis call failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'text': ''
            }


# Convenience function
async def ultrathink(
    query: str,
    ai_provider_manager,
    context: Optional[str] = None,
    reasoning_mode: ReasoningMode = ReasoningMode.HTOAP,
    progress_callback: Optional[callable] = None
) -> UltraThinkResponse:
    """
    Convenience function to run UltraThink mode

    Args:
        query: User query
        ai_provider_manager: AI provider manager
        context: Optional context
        reasoning_mode: Reasoning strategy (default: HToAP)
        progress_callback: Optional progress updates

    Returns:
        UltraThinkResponse with ultimate answer
    """
    mode = UltraThinkMode(ai_provider_manager)
    return await mode.think(
        query=query,
        context=context,
        reasoning_mode=reasoning_mode,
        progress_callback=progress_callback
    )
