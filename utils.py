import os
import json
import re
from groq import Groq

GROQ_MODEL = "llama-3.3-70b-versatile"


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. Set it in .env file or environment variables."
        )
    return Groq(api_key=api_key)


def call_groq(client, system_prompt, user_prompt, temperature=0.3, max_tokens=2000):
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


def parse_json_response(text):
    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if json_match:
        text = json_match.group(1)
    json_match = re.search(r"\{[\s\S]*\}", text)
    if json_match:
        text = json_match.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_response": text, "error": "Could not parse JSON"}


BASELINE_SYSTEM_PROMPT = """You are a corporate finance advisor helping a CFO or Treasurer select the best financing option.

Given the company's financial situation and current market conditions, recommend ONE financing option.

Output your recommendation as a JSON object with these fields:
- recommendation: the recommended financing vehicle (e.g., "Senior Unsecured Bonds", "Commercial Paper", "Equity Issuance", "Convertible Bonds", "Bank Loan", "Hybrid (mix of debt and equity)")
- term_length: "short-term" or "long-term"
- risk_level: "low", "moderate", or "high"
- brief_reasoning: 2-3 sentence explanation of your choice
- key_factors: list of 3-5 factors that drove your decision

Be specific about your recommendation."""

COT_SYSTEM_PROMPT = """You are a corporate finance advisor helping a CFO or Treasurer select the best financing option.

Follow this reasoning process step-by-step:

STEP 1 - MACRO ENVIRONMENT ANALYSIS:
Evaluate the current market conditions. Consider:
- Fed rate level and trajectory
- Yield curve shape (normal, inverted, steep) and what it signals
- Credit spread environment
- Overall economic outlook

STEP 2 - MICRO (COMPANY) ANALYSIS:
Evaluate the company's financial position. Consider:
- Credit rating and what it implies about borrowing costs
- Current WACC and how new financing would affect it
- Leverage (Debt/EBITDA) and capacity for additional debt
- Liquidity position and urgency of capital needs
- Any regulatory or internal constraints

STEP 3 - OPTIONS EVALUATION:
Consider each viable option:
- Senior Secured Bonds
- Senior Unsecured Bonds
- Commercial Paper
- Bank Loan / Revolving Credit
- Equity Issuance
- Convertible Bonds
- Hybrid Instruments

For each, note: (a) feasibility given market/company conditions, (b) cost implications, (c) risks.

STEP 4 - RECOMMENDATION:
Select the best option and explain why it outperforms alternatives.

Output your final answer as a JSON object with:
- recommendation: the recommended financing vehicle
- term_length: "short-term" or "long-term"
- risk_level: "low", "moderate", or "high"
- reasoning_steps: object with keys (macro_analysis, micro_analysis, options_evaluation, final_recommendation)
- key_factors: list of 3-5 factors that drove your decision"""


def build_scenario_text(scenario):
    macro = scenario["macro"]
    micro = scenario["micro"]
    text = f"""Company: {micro["company"]}
Scenario: {scenario.get("description", "")}

MACRO ENVIRONMENT:
- Fed Funds Rate: {macro["fed_rate"]}
- 10-Year Treasury Yield: {macro["ten_year_treasury"]}
- Yield Curve Shape: {macro["yield_curve_shape"]}
- Credit Spreads: {macro.get("credit_spreads", "Normal")}
- Economic Outlook: {macro.get("economic_outlook", "Stable")}

MICRO (COMPANY) DATA:
- Credit Rating: {micro["credit_rating"]}
- WACC: {micro["wacc"]}
- Debt/EBITDA: {micro["debt_to_ebitda"]}
- Liquidity Position: {micro["liquidity_position"]}
- Capital Needs: {micro["capital_needs"]}
- Constraints: {micro.get("constraints", "None")}
"""
    return text


def run_baseline(client, scenario):
    user_prompt = (
        f"Based on the following data, what financing option do you recommend?\n\n"
        f"{build_scenario_text(scenario)}"
    )
    raw = call_groq(client, BASELINE_SYSTEM_PROMPT, user_prompt)
    parsed = parse_json_response(raw)
    return {"raw": raw, "parsed": parsed}


def run_cot(client, scenario):
    user_prompt = (
        f"Using step-by-step reasoning, analyze the following scenario "
        f"and recommend the best financing option.\n\n"
        f"{build_scenario_text(scenario)}"
    )
    raw = call_groq(client, COT_SYSTEM_PROMPT, user_prompt)
    parsed = parse_json_response(raw)
    return {"raw": raw, "parsed": parsed}


TEST_CASES = [
    {
        "name": "Stagflationary Environment",
        "description": (
            "High inflation with rising unemployment. Fed holds rates high. "
            "Credit markets tightening."
        ),
        "macro": {
            "fed_rate": "5.5%",
            "ten_year_treasury": "5.0%",
            "yield_curve_shape": "Inverted",
            "credit_spreads": "Widening (Baa +200bps)",
            "economic_outlook": "Stagflation - low growth, high inflation",
        },
        "micro": {
            "company": "Omega Manufacturing",
            "credit_rating": "BBB-",
            "wacc": "9.2%",
            "debt_to_ebitda": "3.8x",
            "liquidity_position": "Tight - $150M cash",
            "capital_needs": "$400M to fund ongoing operations over 18 months",
            "constraints": "Cannot issue equity (controlling family against dilution)",
        },
        "expected_approach": "Secured bank loan or private placement",
    },
    {
        "name": "Rate Cut Cycle Beginning",
        "description": (
            "Fed has signaled three rate cuts this year. Yield curve starting "
            "to steepen. Market optimism growing."
        ),
        "macro": {
            "fed_rate": "4.5%",
            "ten_year_treasury": "4.0%",
            "yield_curve_shape": "Steepening (short rates falling faster)",
            "credit_spreads": "Stable to tightening",
            "economic_outlook": "Improving - soft landing expected",
        },
        "micro": {
            "company": "NovaTech Solutions",
            "credit_rating": "A-",
            "wacc": "7.0%",
            "debt_to_ebitda": "1.8x",
            "liquidity_position": "Strong - $800M cash",
            "capital_needs": "$500M for a strategic acquisition within 6 months",
            "constraints": "None",
        },
        "expected_approach": (
            "Senior Unsecured Bonds (lock in rates before they fall further)"
        ),
    },
    {
        "name": "Imminent Credit Downgrade",
        "description": (
            "Rating agency has placed company on negative watch. Downgrade "
            "expected within 60 days unless leverage is reduced."
        ),
        "macro": {
            "fed_rate": "5.0%",
            "ten_year_treasury": "4.8%",
            "yield_curve_shape": "Flat",
            "credit_spreads": "Widening for BBB and below",
            "economic_outlook": "Uncertain",
        },
        "micro": {
            "company": "Pinnacle Energy",
            "credit_rating": "BBB / Watch Negative",
            "wacc": "8.8%",
            "debt_to_ebitda": "4.5x",
            "liquidity_position": "Moderate - $350M cash",
            "capital_needs": "$600M to refinance maturing debt and reduce leverage",
            "constraints": "Must act before downgrade triggers higher rates",
        },
        "expected_approach": "Equity issuance or mandatory convertible (de-lever)",
    },
    {
        "name": "Post-Acquisition De-leveraging",
        "description": (
            "Company just completed a large acquisition funded with bridge "
            "loans. Needs to refinance with permanent capital."
        ),
        "macro": {
            "fed_rate": "4.0%",
            "ten_year_treasury": "4.2%",
            "yield_curve_shape": "Normal (slightly upward sloping)",
            "credit_spreads": "Stable",
            "economic_outlook": "Moderate growth",
        },
        "micro": {
            "company": "Horizon Pharma",
            "credit_rating": "BB+",
            "wacc": "10.5%",
            "debt_to_ebitda": "5.2x",
            "liquidity_position": "Stretched - $200M cash",
            "capital_needs": "$1.2B to refinance bridge loans and term out debt",
            "constraints": "High leverage limits additional senior debt",
        },
        "expected_approach": "High-yield bonds or convertible bonds",
    },
    {
        "name": "Recession Fears / Flight to Quality",
        "description": (
            "Recession fears rising. Investors fleeing to Treasuries. Credit "
            "spreads blowing out. Bank lending tightening."
        ),
        "macro": {
            "fed_rate": "3.5%",
            "ten_year_treasury": "3.0%",
            "yield_curve_shape": "Inverted",
            "credit_spreads": "Widening sharply (Baa +300bps)",
            "economic_outlook": "Recession expected within 2 quarters",
        },
        "micro": {
            "company": "Atlas Logistics",
            "credit_rating": "BB (junk)",
            "wacc": "11.8%",
            "debt_to_ebitda": "4.1x",
            "liquidity_position": "Weak - $100M cash",
            "capital_needs": "$250M to cover operating shortfall over next year",
            "constraints": "Near-covenant limits on existing debt",
        },
        "expected_approach": "Private credit / direct lending or asset-based loan",
    },
    {
        "name": "Strong Credit / Favorable Markets",
        "description": (
            "Economy booming. Credit markets receptive. Company has top-tier "
            "credit profile. Looking to fund growth."
        ),
        "macro": {
            "fed_rate": "3.0%",
            "ten_year_treasury": "3.5%",
            "yield_curve_shape": "Normal (upward sloping)",
            "credit_spreads": "Tight (Baa +90bps)",
            "economic_outlook": "Strong growth",
        },
        "micro": {
            "company": "Crestview Technologies",
            "credit_rating": "AA-",
            "wacc": "5.5%",
            "debt_to_ebitda": "1.2x",
            "liquidity_position": "Excellent - $1.5B cash",
            "capital_needs": "$1B for a new manufacturing facility and R&D expansion",
            "constraints": "None",
        },
        "expected_approach": "Senior Unsecured Bonds (long-term, fixed rate)",
    },
    {
        "name": "Liquidity Crunch / Short-Term Gap",
        "description": (
            "Temporary working capital gap due to seasonal inventory build. "
            "Need short-term financing for 30-90 days."
        ),
        "macro": {
            "fed_rate": "4.75%",
            "ten_year_treasury": "4.5%",
            "yield_curve_shape": "Flat",
            "credit_spreads": "Moderate",
            "economic_outlook": "Stable",
        },
        "micro": {
            "company": "Summit Retail Group",
            "credit_rating": "A",
            "wacc": "7.2%",
            "debt_to_ebitda": "2.0x",
            "liquidity_position": "Seasonally tight - $75M cash vs $350M inventory build",
            "capital_needs": "$300M for 60-90 days to cover seasonal inventory",
            "constraints": "Need to preserve long-term debt capacity",
        },
        "expected_approach": "Commercial Paper or revolving credit facility",
    },
    {
        "name": "Blackout Period / Regulatory Constraints",
        "description": (
            "Company is in a regulatory-mandated blackout period. Cannot "
            "issue equity or conduct share buybacks. Needs financing."
        ),
        "macro": {
            "fed_rate": "4.25%",
            "ten_year_treasury": "4.1%",
            "yield_curve_shape": "Slightly inverted",
            "credit_spreads": "Stable",
            "economic_outlook": "Mixed",
        },
        "micro": {
            "company": "Meridian Financial",
            "credit_rating": "A-",
            "wacc": "6.8%",
            "debt_to_ebitda": "2.5x",
            "liquidity_position": "Adequate - $400M cash",
            "capital_needs": "$350M to fund a regulatory capital requirement",
            "constraints": (
                "Blackout period - cannot issue equity for 45 days. "
                "Regulatory constraint on debt ratio."
            ),
        },
        "expected_approach": (
            "Hybrid instrument (e.g., subordinated debt or preferred stock)"
        ),
    },
    {
        "name": "Steep Yield Curve Opportunity",
        "description": (
            "Yield curve is very steep (short rates low, long rates high). "
            "Market expects future growth and inflation."
        ),
        "macro": {
            "fed_rate": "2.5%",
            "ten_year_treasury": "4.5%",
            "yield_curve_shape": "Steep (bull steepener)",
            "credit_spreads": "Tight",
            "economic_outlook": "Improving - growth expectations rising",
        },
        "micro": {
            "company": "Blue Ridge Utilities",
            "credit_rating": "A+",
            "wacc": "6.0%",
            "debt_to_ebitda": "2.2x",
            "liquidity_position": "Solid - $600M cash",
            "capital_needs": "$800M for multi-year infrastructure upgrade program",
            "constraints": "Utility regulatory constraints on debt levels",
        },
        "expected_approach": (
            "Short-term debt initially, refinance to long-term when curve "
            "normalizes, or floating-rate notes"
        ),
    },
    {
        "name": "Distressed Refinancing Need",
        "description": (
            "Company has a large maturity wall coming due. Current market "
            "conditions are unfavorable, but refinancing is unavoidable."
        ),
        "macro": {
            "fed_rate": "5.25%",
            "ten_year_treasury": "5.0%",
            "yield_curve_shape": "Inverted",
            "credit_spreads": "Very wide (B +500bps)",
            "economic_outlook": "Weak",
        },
        "micro": {
            "company": "Ironclad Steel",
            "credit_rating": "B+ (junk)",
            "wacc": "14.2%",
            "debt_to_ebitda": "6.5x",
            "liquidity_position": "Critical - $50M cash, $800M bond maturing in 4 months",
            "capital_needs": "$800M to refinance maturing senior notes",
            "constraints": (
                "Very high leverage. Debt capital markets effectively closed. "
                "Must consider all options."
            ),
        },
        "expected_approach": (
            "Distressed exchange / liability management / equity infusion "
            "with restructuring"
        ),
    },
]

EVALUATION_RUBRIC = """Rate each response on two criteria (1-5 scale):

1. Logic Soundness: Does the response accurately connect the macro and micro factors to the final recommendation?
2. Vehicle Matching: Is the recommended financing vehicle and term length appropriate given the company's situation?

Scoring Guide:
5 = Excellent - Perfect analysis and recommendation
4 = Good - Minor issues but overall sound
3 = Adequate - Some logical gaps or suboptimal choice
2 = Poor - Several logical errors or inappropriate recommendation
1 = Very Poor - Fundamentally wrong analysis

Output a JSON object with keys "baseline" and "cot", each containing:
{"logic_soundness": int, "vehicle_matching": int, "justification": "brief explanation"}"""


def auto_evaluate(scenario, baseline_response, cot_response):
    eval_prompt = (
        f"Scenario: {scenario['name']} - {scenario.get('description', '')}\n\n"
        f"Expected approach: {scenario.get('expected_approach', 'Not specified')}\n\n"
        f"Baseline Response (Simple Prompt):\n"
        f"{json.dumps(baseline_response.get('parsed', {}), indent=2)}\n\n"
        f"CoT Response (Chain-of-Thought):\n"
        f"{json.dumps(cot_response.get('parsed', {}), indent=2)}\n\n"
        f"{EVALUATION_RUBRIC}"
    )
    client = get_groq_client()
    raw = call_groq(
        client,
        "You are an evaluator of financial AI systems. Be objective and critical.",
        eval_prompt,
        temperature=0.2,
    )
    return parse_json_response(raw)
