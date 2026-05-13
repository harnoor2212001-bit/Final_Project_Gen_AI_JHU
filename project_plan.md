1. Project Title  
CapStack Advisor: An Intelligent Decision-Support System for Corporate Financing and Capital Structure Optimization.  

2. Target User, Workflow, and Business Value  
User: Corporate Treasurers and CFOs at large-cap companies like Verizon or Amgen.  

Workflow: The system automates the Strategic Financing Assessment. It starts with the input of current macroeconomic indicators, such as Fed rates and the yield curve, along with internal microeconomic health metrics like credit rating, WACC, and debt-to-EBITDA. It concludes with a ranked list of financing options, like Senior Unsecured Bonds, Commercial Paper, or Equity.  

Business Value: Capital markets change daily. A CFO must consider hundreds of data points to decide whether to lock in a 10-year bond today or use short-term Commercial Paper. A miscalculation can lead to millions in extra interest costs or liquidity issues.  

3. Problem Statement and GenAI fit  
Task: Assess internal and external financial limits to recommend the best mix of short-term, long-term, secured, and unsecured debt.  

GenAI Fit: This is a complex reasoning task. Language models work well here because they can evaluate qualitative factors, such as market sentiment or investor risk appetite, alongside quantitative ratios.  

Why Not Non-GenAI? A regular calculator can provide loan costs, but it can't analyze a Fed meeting transcript or a credit rating report to determine the success likelihood for a specific bond issuance.  

4. Planned System Design and Baseline  
Architecture: A Streamlit application built in Python. It will use a multi-step reasoning process to analyze data.  

Course Concept 1 (Reasoning Models / Chain-of-Thought): I will implement Chain-of-Thought (CoT) prompting. The system will express its reasoning about the trade-offs of each option, such as noting that an inverted yield curve makes long-term debt costly, but the company's high leverage requires locking in fixed rates to avoid future volatility.  

Course Concept 2 (Output Constraints & Structured Outputs): The final recommendation will be provided as a structured JSON object or a Markdown table. This ensures the user receives a consistent decision matrix every time.  

Baseline: A "Standard Prompt" baseline will simply ask, "Based on these rates and this company's debt, what should they do?" This approach will likely result in generic advice compared to the CoT version.  

App Description: A clean, professional dashboard. Users will enter macro data, such as the 10-year Treasury yield, and micro data, like Net Debt/EBITDA. The app will show a "Strategy Roadmap" with the top-recommended financing option and an explanation of the underlying logic.  

5. Evaluation Plan  
Success: The system should recommend the same option a human Treasurer would choose under the same conditions, such as opting for Commercial Paper to cover a temporary 30-day liquidity gap.  

Metrics:  
1. Logic Soundness: A 1-5 scale to assess whether the AI accurately connected macro factors to the final choice.  
2. Vehicle Matching: Accuracy in selecting the correct term length, either short or long, based on the project's needs.  

Test Set: A 10-case "Stress Test" set with scenarios like "Stagflationary Environment," "Imminent Credit Downgrade," and "Post-Acquisition De-leveraging."  

6. Example Inputs and Failure Cases  
Example 1: "The Fed has indicated three rate cuts; the yield curve is steepening; Company A has an 'A-' rating and $200 million in immediate CAPEX needs."  

Example 2: "Recession fears are high; credit spreads are widening; Company B is rated 'BB+' (junk) and needs to refinance a maturing bond."  

Failure Case 1 (Hallucinated Rates): The AI might suggest an interest rate that doesn’t exist in the current market.  

Failure Case 2 (Regulatory Blindness): The AI might recommend selling stock when the company is in a blackout period or has a share buyback program active.  

7. Risks and Governance  
Governance: The app will include a "Disclaimer Header" stating it is a decision-support tool, not financial advice.  

Human-in-the-Loop: The system will create a "Draft Recommendation" that a human Treasury analyst must validate.  

Cost: Using Groq (Llama 3.3) will keep API costs at zero for the course duration.  

8. Plan for the Week 6 Check-in  
Running App: A functional Streamlit UI that can accept three macro and three micro inputs.  

Evaluation: A side-by-side comparison of the "Baseline" (Simple Prompt) and "Reasoning" (CoT Prompt) for at least three test cases.  