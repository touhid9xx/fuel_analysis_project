## Project Title

Build a system that answers natural language questions about the impact of oil prices on household expenditure, and generates visualizations (plots/graphs) via an API.


## Project Overview

Crude oil price volatility directly affects UK fuel prices, which in turn influences household spending patterns across different income groups. Low and middle-income families are disproportionately impacted as they spend a higher proportion of their disposable income on essential items like transport, heating, and food—all of which are sensitive to energy costs.

## Objective

To build a machine learning pipeline that quantifies and predicts the differential impact of crude oil price changes on the spending behavior of low vs. middle-income UK households and produce natural language queries about "impact" or "elasticity" through a read NextJS/Flask API app.

## Key Research Questions

    -- How do crude oil price changes translate to UK fuel price movements?

    -- What is the lag effect between crude oil price changes and household spending adjustments?

    -- How does this impact differ between low-income (bottom 20%) and middle-income (middle 40%) families?

    -- Which expenditure categories (transport, food, housing, utilities) are most sensitive to oil price shocks?

    -- Can we predict household spending changes based on oil price trends?
    

## Datasets Used

     * Brent Crude Oil Prices: 	            Investing.com / ONS(UK Office Of National Statistics)
     * UK Petrol & Diesel Prices:	        UK Government (DESNZ)
     * Household Spending by Income Group:	ONS Family Spending Survey (Table A6)
     * CPIH Inflation (Fuel/Energy):	    ONS

## Tools & Technologies

    Backend: Python Pandas, NumPy, Scikit-learn
    Frontend: Nextjs, Recharts, Tanstack Query, Tailwindcss


## 📝 Sample Queries to Test
    "Show me how oil price changes affect low-income transport spending"

    "Compare low and middle-income household spending on food"

    "What's the impact of oil on utilities spending for middle-income families?"

    "Forecast household spending for 2026 based on oil trends"

    "Show the relationship between oil prices and petrol prices over time"

    "How sensitive is fuel spending to oil price changes for low-income households?"

    "What's the lag between oil price changes and household spending adjustments?"

## Run Command
   Python server : 
   main app: python app.py  
   test: python tests/run_all_tests.py

   Nextjs : npm run dev