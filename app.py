import streamlit as st
import pandas as pd
import os
import json
from dotenv import load_dotenv

load_dotenv()

from utils import (
    get_groq_client,
    run_baseline,
    run_cot,
    TEST_CASES,
    auto_evaluate,
    build_scenario_text,
)

st.set_page_config(
    page_title="CapStack Advisor",
    page_icon="📊",
    layout="wide",
)

st.title("CapStack Advisor")
st.markdown(
    "**Intelligent Decision-Support for Corporate Financing "
    "& Capital Structure Optimization**"
)
st.caption(
    "⚠️ Decision-support tool only. Not financial advice. "
    "All recommendations require human validation."
)

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        help="Get a free key at https://console.groq.com",
    )
    if api_key:
        os.environ["GROQ_API_KEY"] = api_key
    if not os.getenv("GROQ_API_KEY"):
        st.warning("Enter your Groq API key to proceed.")
        st.info("Or set GROQ_API_KEY in a .env file in the project directory.")
    st.markdown("---")
    st.markdown("**About**")
    st.markdown(
        "CapStack Advisor helps CFOs and Treasurers evaluate financing "
        "options by analyzing macroeconomic conditions and company "
        "financial health. Compares a simple baseline prompt against "
        "Chain-of-Thought reasoning."
    )
    st.markdown("---")
    st.markdown("CapStack Advisor v1.0")

tab_advisor, tab_eval = st.tabs(["Advisor Dashboard", "Evaluation Suite"])

# ---------------------------------------------------------------------------
# TAB 1: ADVISOR DASHBOARD
# ---------------------------------------------------------------------------

with tab_advisor:
    st.subheader("Manual Scenario Input")
    st.markdown("Enter your company's data and market conditions below.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Macroeconomic Environment**")
        fed_rate = st.text_input(
            "Fed Funds Rate", value="4.5%", help="Current federal funds rate"
        )
        ten_year = st.text_input(
            "10-Year Treasury Yield",
            value="4.2%",
            help="Current 10-year Treasury yield",
        )
        yield_curve = st.selectbox(
            "Yield Curve Shape",
            ["Normal (upward sloping)", "Inverted", "Flat", "Steep"],
        )
        credit_spreads = st.text_input(
            "Credit Spreads",
            value="Stable (Baa +120bps)",
            help="Current credit spread environment",
        )
        economic_outlook = st.selectbox(
            "Economic Outlook",
            [
                "Strong growth",
                "Moderate growth",
                "Stable",
                "Mixed",
                "Weak",
                "Recession expected",
                "Stagflation",
            ],
        )

    with col2:
        st.markdown("**Company Financial Health**")
        company_name = st.text_input("Company Name", value="Your Company")
        credit_rating = st.selectbox(
            "Credit Rating",
            [
                "AAA", "AA+", "AA", "AA-", "A+", "A", "A-",
                "BBB+", "BBB", "BBB-", "BB+", "BB", "BB-",
                "B+", "B", "B-", "CCC",
            ],
            index=9,
        )
        wacc = st.text_input("WACC", value="8.0%")
        debt_ebitda = st.text_input("Debt / EBITDA", value="2.5x")
        liquidity = st.text_input(
            "Liquidity Position",
            value="Adequate - $500M cash",
        )
        capital_needs = st.text_input(
            "Capital Needs",
            value="$300M for expansion",
        )
        constraints = st.text_area(
            "Constraints (optional)",
            value="None",
            help="E.g., blackout period, covenant limits, regulatory restrictions",
        )

    scenario = {
        "name": company_name,
        "description": "Custom user scenario",
        "macro": {
            "fed_rate": fed_rate,
            "ten_year_treasury": ten_year,
            "yield_curve_shape": yield_curve,
            "credit_spreads": credit_spreads,
            "economic_outlook": economic_outlook,
        },
        "micro": {
            "company": company_name,
            "credit_rating": credit_rating,
            "wacc": wacc,
            "debt_to_ebitda": debt_ebitda,
            "liquidity_position": liquidity,
            "capital_needs": capital_needs,
            "constraints": constraints,
        },
    }

    col_btn1, col_btn2, _ = st.columns([1, 1, 3])
    with col_btn1:
        run_both = st.button("Generate Both (Baseline + CoT)", type="primary")
    with col_btn2:
        clear = st.button("Clear Results")

    if clear:
        st.session_state.pop("adv_baseline", None)
        st.session_state.pop("adv_cot", None)
        st.rerun()

    if run_both:
        if not os.getenv("GROQ_API_KEY"):
            st.error("Please enter your Groq API key in the sidebar first.")
        else:
            with st.spinner("Generating recommendations..."):
                try:
                    client = get_groq_client()
                    st.session_state.adv_baseline = run_baseline(client, scenario)
                    st.session_state.adv_cot = run_cot(client, scenario)
                except Exception as e:
                    st.error(f"API call failed: {e}")

    if st.session_state.get("adv_baseline") or st.session_state.get("adv_cot"):
        st.markdown("---")
        st.subheader("Results")

        col_b, col_c = st.columns(2)

        with col_b:
            st.markdown("### Baseline (Simple Prompt)")
            if st.session_state.get("adv_baseline"):
                res = st.session_state.adv_baseline
                parsed = res.get("parsed", {})
                if "error" in parsed:
                    st.error("Could not parse JSON response")
                    st.code(res.get("raw", ""), language="text")
                else:
                    st.json(parsed)
                    with st.expander("View raw response"):
                        st.code(res.get("raw", ""), language="text")
            else:
                st.info("Click 'Generate Both' above.")

        with col_c:
            st.markdown("### CoT (Chain-of-Thought)")
            if st.session_state.get("adv_cot"):
                res = st.session_state.adv_cot
                parsed = res.get("parsed", {})
                if "error" in parsed:
                    st.error("Could not parse JSON response")
                    st.code(res.get("raw", ""), language="text")
                else:
                    reasoning = parsed.get("reasoning_steps", {})
                    if isinstance(reasoning, dict):
                        with st.expander("View Reasoning Steps", expanded=True):
                            for step, content in reasoning.items():
                                step_label = step.replace("_", " ").title()
                                st.markdown(f"**{step_label}**")
                                st.write(content)
                                st.markdown("---")
                    st.json(
                        {k: v for k, v in parsed.items() if k != "reasoning_steps"}
                    )
                    with st.expander("View raw response"):
                        st.code(res.get("raw", ""), language="text")
            else:
                st.info("Click 'Generate Both' above.")

# ---------------------------------------------------------------------------
# TAB 2: EVALUATION SUITE
# ---------------------------------------------------------------------------

with tab_eval:
    st.subheader("Stress Test Evaluation Suite")
    st.markdown(
        "Compare Baseline vs CoT across 10 realistic financing scenarios. "
        "Click 'Run All Tests' to generate recommendations for all cases, "
        "then use the 'Auto-Evaluate All' button for LLM-based scoring."
    )

    if not os.getenv("GROQ_API_KEY"):
        st.warning("Enter your Groq API key in the sidebar first.")

    col_e1, col_e2 = st.columns([1, 1])
    with col_e1:
        run_all = st.button("Run All Tests", type="primary")
    with col_e2:
        eval_all = st.button("Auto-Evaluate All")

    if run_all:
        with st.spinner("Running all 10 test cases through both prompts..."):
            try:
                client = get_groq_client()
                results = []
                for tc in TEST_CASES:
                    bl = run_baseline(client, tc)
                    ct = run_cot(client, tc)
                    results.append(
                        {
                            "scenario": tc["name"],
                            "expected": tc["expected_approach"],
                            "baseline_rec": bl["parsed"].get("recommendation", "N/A"),
                            "cot_rec": ct["parsed"].get("recommendation", "N/A"),
                            "baseline_raw": bl,
                            "cot_raw": ct,
                        }
                    )
                st.session_state.eval_results = results
                st.success("All tests complete!")
            except Exception as e:
                st.error(f"Error during evaluation: {e}")

    if eval_all and st.session_state.get("eval_results"):
        with st.spinner("Auto-evaluating all responses..."):
            try:
                scores = []
                for r in st.session_state.eval_results:
                    tc = next(t for t in TEST_CASES if t["name"] == r["scenario"])
                    score = auto_evaluate(tc, r["baseline_raw"], r["cot_raw"])
                    scores.append(
                        {
                            "scenario": r["scenario"],
                            "bl_logic": score.get("baseline", {}).get(
                                "logic_soundness", "?"
                            ),
                            "bl_vehicle": score.get("baseline", {}).get(
                                "vehicle_matching", "?"
                            ),
                            "cot_logic": score.get("cot", {}).get(
                                "logic_soundness", "?"
                            ),
                            "cot_vehicle": score.get("cot", {}).get(
                                "vehicle_matching", "?"
                            ),
                            "bl_justification": score.get("baseline", {}).get(
                                "justification", ""
                            ),
                            "cot_justification": score.get("cot", {}).get(
                                "justification", ""
                            ),
                        }
                    )
                st.session_state.eval_scores = scores
                st.success("Auto-evaluation complete!")
            except Exception as e:
                st.error(f"Error during auto-evaluation: {e}")

    if st.session_state.get("eval_results"):
        results = st.session_state.eval_results

        for i, r in enumerate(results):
            with st.expander(f"{i+1}. {r['scenario']}"):
                tc = next(t for t in TEST_CASES if t["name"] == r["scenario"])
                st.markdown(f"**Expected approach:** {r['expected']}")
                st.markdown(f"**Scenario:** {tc.get('description', '')}")

                col_b, col_c = st.columns(2)

                with col_b:
                    st.markdown("**Baseline**")
                    rec = r["baseline_raw"]["parsed"]
                    st.json(rec if "error" not in rec else r["baseline_raw"]["raw"])
                    bl_score = next(
                        (
                            s
                            for s in st.session_state.get("eval_scores", [])
                            if s["scenario"] == r["scenario"]
                        ),
                        None,
                    )
                    if bl_score:
                        st.metric("Logic Soundness", bl_score["bl_logic"])
                        st.metric("Vehicle Matching", bl_score["bl_vehicle"])
                        st.caption(bl_score["bl_justification"])

                with col_c:
                    st.markdown("**Chain-of-Thought**")
                    rec = r["cot_raw"]["parsed"]
                    st.json(rec if "error" not in rec else r["cot_raw"]["raw"])
                    cot_score = next(
                        (
                            s
                            for s in st.session_state.get("eval_scores", [])
                            if s["scenario"] == r["scenario"]
                        ),
                        None,
                    )
                    if cot_score:
                        st.metric("Logic Soundness", cot_score["cot_logic"])
                        st.metric("Vehicle Matching", cot_score["cot_vehicle"])
                        st.caption(cot_score["cot_justification"])

        if st.session_state.get("eval_scores"):
            st.markdown("---")
            st.subheader("Summary Scorecard")
            scores_df = pd.DataFrame(st.session_state.eval_scores)
            display_df = scores_df[
                [
                    "scenario",
                    "bl_logic",
                    "bl_vehicle",
                    "cot_logic",
                    "cot_vehicle",
                ]
            ].rename(
                columns={
                    "scenario": "Scenario",
                    "bl_logic": "Base Logic",
                    "bl_vehicle": "Base Vehicle",
                    "cot_logic": "CoT Logic",
                    "cot_vehicle": "CoT Vehicle",
                }
            )
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            avg_bl_logic = scores_df["bl_logic"].astype(float).mean()
            avg_bl_veh = scores_df["bl_vehicle"].astype(float).mean()
            avg_cot_logic = scores_df["cot_logic"].astype(float).mean()
            avg_cot_veh = scores_df["cot_vehicle"].astype(float).mean()

            col_s1, col_s2, col_s3, col_s4 = st.columns(4)
            col_s1.metric("Avg Baseline Logic", f"{avg_bl_logic:.1f}")
            col_s2.metric("Avg Baseline Vehicle", f"{avg_bl_veh:.1f}")
            col_s3.metric("Avg CoT Logic", f"{avg_cot_logic:.1f}")
            col_s4.metric("Avg CoT Vehicle", f"{avg_cot_veh:.1f}")
