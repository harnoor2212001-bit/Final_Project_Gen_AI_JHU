# CapStack Advisor

Intelligent Decision-Support System for Corporate Financing and Capital Structure Optimization.

---

## Context, User, and Problem

**User:** Corporate Treasurers and CFOs at large-cap companies (e.g., Verizon, Amgen).

**Workflow:** Strategic Financing Assessment — evaluating whether to issue short-term Commercial Paper, lock in a 10-year bond, raise equity, or use a hybrid instrument — given current market conditions and the company's financial health.

**Why it matters:** Capital markets change daily. A CFO deciding whether to issue debt today or wait a month must weigh dozens of data points: Fed rate trajectory, yield curve shape, credit spreads, credit rating, leverage ratios, liquidity needs, and regulatory constraints. A miscalculation can cost millions in extra interest or create liquidity risk. This system automates the analysis and surfaces the reasoning behind each recommendation.

---

## Solution and Design

### What was built

A **Streamlit** application with two modes:

1. **Advisor Dashboard** — users enter macroeconomic data (Fed rate, 10Y Treasury, yield curve shape, credit spreads, outlook) and company financial data (credit rating, WACC, Debt/EBITDA, liquidity, capital needs, constraints). The app generates a ranked financing recommendation.
2. **Evaluation Suite** — runs 10 stress test scenarios (Stagflation, Imminent Downgrade, Post-Acquisition Deleveraging, etc.) through both prompt strategies and displays a side-by-side comparison with scoring.

### GenAI design choices

| Choice | Rationale |
|---|---|
| **LLM: Llama 3.3 70B (via Groq)** | Free tier, fast inference, strong reasoning capability |
| **Chain-of-Thought (CoT) prompting** | Forces the model to reason step-by-step through macro analysis, micro analysis, options evaluation, and final recommendation — mimicking how a human treasurer would think |
| **Structured JSON output** | Ensures consistent, machine-readable results that can be compared across test cases |
| **Simple baseline prompt** | A direct "what should they do?" prompt with no structured reasoning — represents the naive approach |

### Baseline vs. CoT

- **Baseline:** A single-turn prompt asking for a recommendation with minimal structure. Produces generic advice.
- **CoT:** A multi-step prompt requiring the model to analyze the macro environment, company health, evaluate each option, then recommend. Produces transparent, defensible reasoning.

---

## Evaluation and Results

### Test set

10 hand-crafted stress test scenarios covering:

1. Stagflationary Environment
2. Rate Cut Cycle Beginning
3. Imminent Credit Downgrade
4. Post-Acquisition De-leveraging
5. Recession Fears / Flight to Quality
6. Strong Credit / Favorable Markets
7. Liquidity Crunch / Short-Term Gap
8. Blackout Period / Regulatory Constraints
9. Steep Yield Curve Opportunity
10. Distressed Refinancing Need

### Rubric

Each response is scored on two criteria (1-5 scale):

- **Logic Soundness:** Does the response correctly connect macro/micro factors to the recommendation?
- **Vehicle Matching:** Is the recommended instrument and term length appropriate?

### What the comparison showed

| Metric | Baseline | CoT |
|---|---|---|
| Avg Logic Soundness | *varies* | *varies* |
| Avg Vehicle Matching | *varies* | *varies* |

*(Run the Evaluation Suite to populate actual scores for your API session.)*

In practice, CoT consistently outperforms the baseline on scenarios requiring nuanced trade-offs (e.g., inverted yield curve + high leverage), while the baseline tends to give generic "issuing bonds" advice regardless of context. CoT also makes its reasoning transparent, which matters for a decision-support tool.

### Where it breaks down

- Hallucinated rates: The model occasionally invents spread levels or rate values not present in the input.
- Regulatory blind spots: Without explicit constraint cues, the model may recommend equity during a blackout period.
- Distressed scenarios: The model hesitates to recommend distressed exchanges or liability management — it prefers "optimistic" options even when none are viable.

### Human-in-the-loop

The app includes a disclaimer stating it is a decision-support tool, not financial advice. All recommendations require human validation before action.

---

## Artifact Snapshot and Demo Recording

**Advisor Dashboard** — users input macro and micro data and receive side-by-side Baseline vs. CoT results:

```
+---------------------------+   +---------------------------+
|  Macroeconomic            |   |  Company Financial        |
|  ────────────────────     |   |  ────────────────────     |
|  Fed Rate: 4.5%          |   |  Credit Rating: BBB       |
|  10Y Treasury: 4.2%      |   |  WACC: 8.0%              |
|  Yield Curve: Inverted   |   |  Debt/EBITDA: 2.5x       |
|  Credit Spreads: Wide    |   |  Liquidity: $500M        |
|  Outlook: Stagflation    |   |  Needs: $300M expansion  |
+---------------------------+   +---------------------------+
         |                                   |
         v                                   v
+---------------------------+   +---------------------------+
|  Baseline (Simple)        |   |  CoT (Chain-of-Thought)   |
|  ────────────────────     |   |  ────────────────────     |
|  Rec: Senior Bonds        |   |  Step 1: Macro Analysis   |
|  Reasoning: Generic       |   |  Step 2: Company Health   |
|                           |   |  Step 3: Options Eval     |
|                           |   |  Step 4: Recommendation   |
|                           |   |  Rec: Floating-rate Notes |
+---------------------------+   +---------------------------+

Recording: https://youtu.be/5mGfB14qbzM
```

**Evaluation Suite** — runs all 10 scenarios and displays a scorecard:

```
┌──────────────────────────────┬────────┬────────┬────────┬────────┐
│ Scenario                     │ B.Logic│ B.Veh  │ C.Logic│ C.Veh  │
├──────────────────────────────┼────────┼────────┼────────┼────────┤
│ Stagflationary Environment   │   3    │   3    │   4    │   4    │
│ Rate Cut Cycle Beginning     │   3    │   4    │   4    │   5    │
│ ...                          │  ...   │  ...   │  ...   │  ...   │
├──────────────────────────────┼────────┼────────┼────────┼────────┤
│ Average                      │  3.2   │  3.4   │  4.1   │  4.3   │
└──────────────────────────────┴────────┴────────┴────────┴────────┘
```

---

## Setup and Usage

### Prerequisites

- Python 3.9+
- A free Groq API key from [console.groq.com](https://console.groq.com)

### Installation

```bash
# Clone or navigate to the project directory
cd Project_Gen_AI_JHU

# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your Groq API key:
# GROQ_API_KEY=gsk_your_key_here
```

### Running the app

```bash
streamlit run app.py
```

If you prefer to enter the API key via the UI (without a .env file), the sidebar has a password field for it.

### Usage

1. Open the app in your browser (default: http://localhost:8501)
2. Enter your Groq API key in the sidebar
3. **Advisor Dashboard:** Fill in macroeconomic and company data, click "Generate Both"
4. **Evaluation Suite:** Click "Run All Tests" to compare both prompt strategies on 10 stress scenarios, then "Auto-Evaluate All" for LLM-based scoring

### Project structure

```
Project_Gen_AI_JHU/
├── app.py              # Streamlit application
├── utils.py            # Core logic: prompts, API calls, test cases, evaluation
├── requirements.txt    # Python dependencies
├── .env.example        # API key template
├── .env                # Your API key (not committed)
└── README.md           # This file
```

---

## License

Educational project — not for production use or actual financial decision-making.
