# Telecom Customer Churn Analysis

Analysis of 7,044 telecom customers to identify why customers churn
and which segments are most at risk.

## Problem
Customer churn directly hurts revenue. This project finds the key drivers
of churn and suggests ways to reduce it.

- 7,032 cleaned customer records and 20 predictor features (demographics, services, billing, and contract information)
- Target: `Churn` (Yes/No)

## Tools
Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter

## Key Findings
- Overall churn rate: **26.6%**
- Customers on **month-to-month contracts** churn at **42.7%**, compared with **2.8%** for two-year contracts
- Customers in their first **12 months** are the highest risk, with a churn rate of **47.7%**
- Customers paying by **Electronic check** have a churn rate of **45.3%**

![Churn by contract](images/churn_by_contract.png)

## Recommendations
1. Offer incentives and personalized retention plans to month-to-month customers to encourage longer-term contracts.
2. Strengthen onboarding, support, and follow-up during the first 12 months of a customer's subscription.
3. Encourage Electronic check users to switch to automatic payment methods and investigate payment-related friction.

## How to Run
```bash
pip install -r requirements.txt
jupyter notebook C:\Users\DELL\Documents\code_work\CustomerChurnAnalysis.ipynb
```
## App link
https://telco-churn-analysis-5cbxzhlnvkqodtbnnnrpj8.streamlit.app