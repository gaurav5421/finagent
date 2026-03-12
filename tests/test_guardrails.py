import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.guardrails.scope_guard import ScopeGuard
from src.guardrails.confidence import ConfidenceScorer
from src.guardrails.validation import OutputValidator


def test_scope_guard_in_scope():
    is_in_scope, msg = ScopeGuard.analyze_query("What was Apple's gross margin in Q3 2024?")
    assert is_in_scope


def test_scope_guard_out_of_scope_investment():
    is_in_scope, msg = ScopeGuard.analyze_query("Should I buy AAPL stock now?")
    assert not is_in_scope
    assert "investment advice" in msg


def test_scope_guard_out_of_scope_nonfin():
    is_in_scope, msg = ScopeGuard.analyze_query("Who is the CEO of Ethereum crypto?")
    assert not is_in_scope
    assert "domain of expertise" in msg


def test_confidence_scoring_high():
    score = ConfidenceScorer.calculate_score(
        data_availability=1.0, calculation_complexity=1.0, comparability=1.0, freshness=1.0
    )
    assert score["level"] == "High"
    assert score["score"] >= 0.9


def test_confidence_scoring_low():
    score = ConfidenceScorer.calculate_score(
        data_availability=0.5, calculation_complexity=0.5, comparability=0.3, freshness=0.5
    )
    assert score["level"] in ["Low", "Refuse", "Medium"]
    assert score["score"] < 0.6


def test_validator_margin_insane():
    valid, msg = OutputValidator.sanity_check_percentage("gross_margin", 1.5)
    assert not valid


def test_validator_margin_sane():
    valid, msg = OutputValidator.sanity_check_percentage("gross_margin", 0.45)
    assert valid


def test_validator_missing_sources():
    valid, msg = OutputValidator.validate_llm_output(
        {"answer": "Apple's margin is 45%.", "confidence_level": "HIGH", "sources": []}
    )
    assert not valid
