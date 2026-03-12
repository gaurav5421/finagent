import streamlit as st
import os
import sys

# Ensure imports work when run from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent.core import FinAgent
from src.ingestion.data_store import DataStore
from src.investigation.workflows import FollowUpWorkflow

st.set_page_config(
    page_title="FinAgent | Production-Ready Financial AI", page_icon="📊", layout="centered"
)

# Custom CSS for styling
st.markdown(
    """
<style>
    .high-confidence { color: #0d8a57; font-weight: bold; }
    .medium-confidence { color: #d67900; font-weight: bold; }
    .low-confidence { color: #d12121; font-weight: bold; }
    .refuse-confidence { color: #808080; font-style: italic; }
    
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 15px;
        border-left: 4px solid #4c8bf5;
        margin-bottom: 10px;
    }
    
    .dark .metric-card {
        background-color: #1e1e1e;
        border-left: 4px solid #4c8bf5;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.title("FinAgent 📊")
st.markdown(
    "*A reference implementation of a grounded, production-ready AI agent for financial services.*"
)


@st.cache_resource
def init_agent():
    store = DataStore()
    return FinAgent(data_store=store)


agent = init_agent()

# Chat history state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "context" not in st.session_state:
    st.session_state.context = {"tickers": [], "metrics": [], "periods": []}

# Simple example questions panel
with st.sidebar:
    st.markdown("### Example Scenarios")

    scenarios = [
        "What was Microsoft's revenue in Q2 2024?",
        "How has Apple's gross margin trended over the last 2 years?",
        "Compare operating margins for AAPL, MSFT, and GOOGL.",
        "Should I invest in Tesla?",
        "Why did JPMorgan's net income drop last quarter?",
    ]

    for s in scenarios:
        if st.button(s, key=s):
            # Hacky way to set input value
            st.session_state.current_input = s

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.markdown(message["content"])
        else:
            response = message["content"]

            # Formatting Response Card
            st.markdown(f"**Answer:** {response.get('answer')}")

            with st.expander("Methodology & Reasoning"):
                st.markdown(response.get("methodology"))

            conf = response.get("confidence", {})
            level = conf.get("level", "UNKNOWN").upper()
            score = conf.get("score", 0.0)

            conf_class = "high-confidence"
            if level == "MEDIUM":
                conf_class = "medium-confidence"
            elif level == "LOW":
                conf_class = "low-confidence"
            elif level == "REFUSE":
                conf_class = "refuse-confidence"

            st.markdown(
                f"<span class='{conf_class}'>Confidence: {level} ({score:.2f})</span>",
                unsafe_allow_html=True,
            )

            # Sources
            sources = response.get("sources", [])
            if sources:
                st.markdown("**Sources:**")
                for src in sources:
                    st.markdown(f"- {src}")

# Handle Input
prompt = st.chat_input("Ask about public company financials...")
if "current_input" in st.session_state and st.session_state.current_input:
    prompt = st.session_state.current_input
    del st.session_state.current_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing filings and calculating..."):
            # Update explicit context heuristically or let agent do it
            if "apple" in prompt.lower() or "aapl" in prompt.lower():
                st.session_state.context["tickers"].append("AAPL")
            if "microsoft" in prompt.lower() or "msft" in prompt.lower():
                st.session_state.context["tickers"].append("MSFT")

            response = agent.process_query(prompt, st.session_state.context)

            # Enrich with workflows follow-ups if missing
            if not response.get("follow_ups"):
                response["follow_ups"] = FollowUpWorkflow.suggest_next_steps(
                    st.session_state.context, response["answer"]
                )

            # Formatting Output
            st.markdown(f"**Answer:** {response.get('answer')}")

            with st.expander("Methodology & Reasoning"):
                st.markdown(response.get("methodology"))

            conf = response.get("confidence", {})
            level = conf.get("level", "UNKNOWN").upper()
            score = conf.get("score", 0.0)

            conf_class = "high-confidence"
            if level == "MEDIUM":
                conf_class = "medium-confidence"
            elif level == "LOW":
                conf_class = "low-confidence"
            elif level == "REFUSE":
                conf_class = "refuse-confidence"

            st.markdown(
                f"<span class='{conf_class}'>Confidence: {level} ({score:.2f})</span>",
                unsafe_allow_html=True,
            )

            # Sources
            sources = response.get("sources", [])
            if sources:
                st.markdown("**Sources:**")
                for src in sources:
                    st.markdown(f"- {src}")

            # Follow ups
            if response.get("follow_ups"):
                st.markdown("---")
                st.markdown("**Explore Further:**")
                for f_up in response["follow_ups"]:
                    # Create actionable buttons for follow ups
                    if st.button(f_up, key=f_up + str(len(st.session_state.messages))):
                        st.session_state.current_input = f_up
                        st.rerun()

    st.session_state.messages.append({"role": "assistant", "content": response})
