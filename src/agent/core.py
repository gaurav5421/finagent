import os
import json
import logging
from typing import Dict, Any

# For anthropic client
import anthropic

from src.guardrails.scope_guard import ScopeGuard
from src.guardrails.confidence import ConfidenceScorer
from src.guardrails.validation import OutputValidator
from src.context.context_assembler import ContextAssembler
from src.agent.retrieval import RetrievalPipeline

logger = logging.getLogger(__name__)


class FinAgent:
    """
    Core orchestration class for the FinAgent reference implementation.
    Integrates retrieval, context assembly, guardrails, and LLM reasoning
    without a heavy agent framework.
    """

    def __init__(self, data_store):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            logger.warning("ANTHROPIC_API_KEY environment variable not set. LLM calls will fail.")

        self.client = anthropic.Anthropic(api_key=api_key)
        self.retrieval_pipeline = RetrievalPipeline(data_store)

    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Main pipeline for processing a user query.
        """
        # 1. Scope Guard
        in_scope, scope_msg = ScopeGuard.analyze_query(query)
        if not in_scope:
            return {
                "answer": scope_msg,
                "confidence": {"level": "Refuse", "score": 0.0},
                "methodology": "Query classified as Out of Scope.",
                "sources": [],
                "follow_ups": [],
            }

        # Context holds assumed tickers/metrics for simplicity in this reference version
        # Normally an LLM call or regex would extract entities from the query first.
        tickers = context.get("tickers", ["AAPL"]) if context else ["AAPL"]
        metrics = context.get("metrics", ["gross_margin"]) if context else ["gross_margin"]
        periods = (
            context.get("periods", [{"year": 2023, "period": "FY"}])
            if context
            else [{"year": 2023, "period": "FY"}]
        )

        # 2. Retrieval
        retrieved_data = self.retrieval_pipeline.retrieve(query, tickers, metrics, periods)

        # 3. Context Assembly
        domain_context = ContextAssembler.assemble_context(tickers, metrics)

        # 4. LLM Generation
        llm_response = self._generate_response(query, retrieved_data, domain_context)

        # 5. Output Validation
        is_valid, validation_msg = OutputValidator.validate_llm_output(llm_response)
        if not is_valid:
            logger.error(f"Validation failed: {validation_msg}")
            llm_response["answer"] = (
                f"An internal validation error occurred: {validation_msg}. The agent withheld the response for safety."
            )
            llm_response["confidence"] = {"level": "Refuse", "score": 0.0}

        # 6. Confidence Scoring
        # In a real scenario, this uses actual telemetry from retrieval success
        conf = ConfidenceScorer.calculate_score(1.0, 1.0, 1.0, 1.0)
        llm_response["confidence"] = conf

        return llm_response

    def _generate_response(self, query: str, data: Dict[str, Any], context: str) -> Dict[str, Any]:
        """
        Constructs the prompt and calls the LLM.
        """
        system_prompt = f"""
        You are FinAgent, a specialized financial analysis assistant.
        Your job is to answer the user's question accurately using ONLY the retrieved data provided.
        
        {context}
        
        You must return your response as a JSON object with the following keys:
        - "answer": Your direct answer to the query.
        - "methodology": How you arrived at the answer, including any calculations.
        - "sources": A list of source citations from the provided data.
        - "confidence_level": Your subjective confidence ("HIGH", "MEDIUM", "LOW").
        - "follow_ups": A list of 2-3 logical follow-up questions.
        """

        user_prompt = f"Query: {query}\\n\\nData:\\n{json.dumps(data, indent=2)}"

        if not self.client.api_key:
            # Mocking the response for test purposes if no API key is provided
            return {
                "answer": "Apple's Gross Margin for FY2023 was approximately 44.1%.",
                "methodology": "Calculated by fetching the direct metric from the database.",
                "sources": ["AAPL 10-K, FY 2023, filed 2023-11-03"],
                "confidence_level": "HIGH",
                "follow_ups": [
                    "How has Apple's Gross Margin trended over the last 5 years?",
                    "What is the breakdown of Gross Margin by segment?",
                ],
            }

        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            # In production, parse JSON properly and handle formatting errors
            return json.loads(response.content[0].text)
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return {
                "answer": "I'm sorry, I was unable to process the response from the language model.",
                "methodology": "Error",
                "sources": [],
                "confidence_level": "LOW",
                "follow_ups": [],
            }
