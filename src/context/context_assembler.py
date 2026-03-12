from typing import List
from .metric_registry import MetricRegistry
from .domain_rules import DomainRules
from .entity_context import EntityContext


class ContextAssembler:
    """
    Interfaces between the retrieval layer and the LLM.
    Assembles all relevant domain context (definitions, caveats, comparability rules)
    based on the entities and metrics identified in a query.
    """

    @classmethod
    def assemble_context(cls, tickers: List[str], metrics_identified: List[str]) -> str:
        """
        Builds a comprehensive markdown-formatted context string for the LLM prompt.
        """
        lines = []

        if tickers:
            lines.append("### Entity Context\n")
            for ticker in tickers:
                ctx = EntityContext.get_context(ticker)
                if ctx:
                    lines.append(f"**{ctx['name']} ({ticker})**: {ctx['notable_context']}")
                    lines.append(f"Major segments: {', '.join(ctx.get('major_segments', []))}")

                    fiscal_warning = DomainRules.get_fiscal_alignment_warning(ticker)
                    if fiscal_warning:
                        lines.append(f"*Note: {fiscal_warning}*")
                lines.append("")

        if len(tickers) > 1:
            lines.append("### Comparability Rules\n")
            # Only doing pairwise comparison for the first two for simplicity
            comp = DomainRules.check_comparability(tickers[0], tickers[1])
            if not comp["valid"]:
                lines.append(f"🚨 **WARNING**: {comp['caveat']}")
            else:
                lines.append(f"*Note: {comp['caveat']}*")
            lines.append("")

        if metrics_identified:
            lines.append("### Metric Definitions & Caveats\n")
            for m in metrics_identified:
                m_def = MetricRegistry.get_metric(m)
                if m_def:
                    lines.append(f"**{m_def['name']}**")
                    if "formula" in m_def:
                        lines.append(f"- Formula: {m_def['formula']}")
                    if "caveats" in m_def and m_def["caveats"]:
                        lines.append("- Caveats:")
                        for cav in m_def["caveats"]:
                            lines.append(f"  * {cav}")
                    lines.append("")

        return "\n".join(lines)
