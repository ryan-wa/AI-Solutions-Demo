import os
import json
import lancedb
import psycopg2
import signal
import time
from openai import OpenAI

import sys
from pathlib import Path

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.services.embed import embed
from backend.config import OPENAI_API_KEY

# Configuration
DSN = os.getenv("DATABASE_URL", "postgresql://postgres:pg@localhost:5432/postgres")
LANCEDB_PATH = "data/index/lancedb"
client = OpenAI(api_key=OPENAI_API_KEY)

# Timeout configuration
TIMEOUT_SECONDS = 30  # 30 second timeout for API calls

# Column name mapping and context for better understanding
COLUMN_CONTEXT = {
    # Market Data
    "market_cap_cr": "Market capitalization in crores (1 crore = 10 million)",
    "enterprise_value_cr": "Enterprise value in crores (includes debt and cash)",
    "outstanding_shares_cr": "Outstanding shares in crores",
    "no_of_shares": "Number of shares",
    "free_float_pct": "Percentage of shares available for trading",
    "dividend_yield_pct": "Annual dividend yield as percentage",
    "week_52_high_rs": "52-week high price in Rupees",
    "week_52_low_rs": "52-week low price in Rupees",
    "month_6_avg_volume_lacs": "6-month average trading volume in lacs (1 lac = 100,000)",
    "beta": "Stock volatility relative to market",
    "face_value_rs": "Face value per share in Rupees",
    
    # Shareholding
    "promoter_shareholding_pct": "Promoter shareholding percentage",
    "fii_shareholding_pct": "Foreign Institutional Investor shareholding percentage",
    "mf_institution_shareholding_pct": "Mutual Fund and Institution shareholding percentage",
    "public_shareholding_pct": "Public shareholding percentage",
    "other_shareholding_pct": "Other shareholders percentage",
    "promoter_pledge_pct": "Percentage of promoter shares pledged",
    
    # Performance
    "price_performance_3m_pct": "3-month price performance percentage",
    "price_performance_6m_pct": "6-month price performance percentage",
    "price_performance_1y_pct": "1-year price performance percentage",
    
    # Income Statement
    "revenue_sales_cr": "Revenue/sales in crores",
    "ebitda_cr": "EBITDA (Earnings Before Interest, Tax, Depreciation, Amortization) in crores",
    "ebitda_margin_pct": "EBITDA margin as percentage of revenue",
    "depreciation_cr": "Depreciation expense in crores",
    "ebit_cr": "EBIT (Earnings Before Interest and Tax) in crores",
    "ebit_margin_pct": "EBIT margin as percentage of revenue",
    "interest_cr": "Interest expense in crores",
    "other_income_cr": "Other income in crores",
    "exceptional_items_cr": "Exceptional/one-time items in crores",
    "share_of_profit_associate_cr": "Share of profit from associates in crores",
    "pbt_cr": "Profit Before Tax in crores",
    "tax_cr": "Tax expense in crores",
    "reported_pat_cr": "Reported Profit After Tax in crores",
    "adjusted_pat_cr": "Adjusted Profit After Tax in crores",
    "minority_interest_cr": "Minority interest in crores",
    "eps_basic_rs": "Basic Earnings Per Share in Rupees",
    "eps_diluted_rs": "Diluted Earnings Per Share in Rupees",
    "eps_adjusted_rs": "Adjusted Earnings Per Share in Rupees",
    "dps_rs": "Dividend Per Share in Rupees",
    
    # Growth Rates
    "revenue_growth_yoy_pct": "Revenue growth year-over-year percentage",
    "revenue_growth_qoq_pct": "Revenue growth quarter-over-quarter percentage",
    "ebitda_growth_yoy_pct": "EBITDA growth year-over-year percentage",
    "ebitda_growth_qoq_pct": "EBITDA growth quarter-over-quarter percentage",
    "pat_growth_yoy_pct": "PAT growth year-over-year percentage",
    "pat_growth_qoq_pct": "PAT growth quarter-over-quarter percentage",
    "eps_growth_yoy_pct": "EPS growth year-over-year percentage",
    "eps_growth_qoq_pct": "EPS growth quarter-over-quarter percentage",
    
    # Segment Data
    "segment_name": "Business segment name (e.g., Cement, Power, Healthcare)",
    "segment_revenue_cr": "Segment revenue in crores",
    "segment_growth_yoy_pct": "Segment growth year-over-year percentage",
    "segment_growth_qoq_pct": "Segment growth quarter-over-quarter percentage",
    "segment_ebitda_cr": "Segment EBITDA in crores",
    "segment_ebitda_margin_pct": "Segment EBITDA margin percentage",
    
    # Balance Sheet
    "cash_cr": "Cash and cash equivalents in crores",
    "accounts_receivable_cr": "Accounts receivable/debtors in crores",
    "inventories_cr": "Inventories/stock in crores",
    "other_current_assets_cr": "Other current assets in crores",
    "investments_cr": "Investments in crores",
    "gross_fixed_assets_cr": "Gross fixed assets in crores",
    "net_fixed_assets_cr": "Net fixed assets in crores",
    "capital_work_progress_cr": "Capital work in progress in crores",
    "intangible_assets_cr": "Intangible assets in crores",
    "deferred_tax_net_cr": "Deferred tax asset/liability net in crores",
    "other_assets_cr": "Other assets in crores",
    "current_liabilities_cr": "Current liabilities in crores",
    "provisions_cr": "Provisions in crores",
    "debt_funds_cr": "Debt funds/borrowings in crores",
    "other_liabilities_cr": "Other liabilities in crores",
    "equity_capital_cr": "Equity capital in crores",
    "reserves_surplus_cr": "Reserves and surplus in crores",
    "shareholder_funds_cr": "Shareholder funds in crores",
    "total_liabilities_cr": "Total liabilities in crores",
    "bvps_rs": "Book Value Per Share in Rupees",
    
    # Cash Flow
    "net_income_plus_depreciation_cr": "Net income plus depreciation in crores",
    "revenue_sales_cr": "Revenue/sales in crores",
    "ebitda_cr": "EBITDA (Earnings Before Interest, Tax, Depreciation, Amortization) in crores",
    "ebitda_margin_pct": "EBITDA margin as percentage of revenue",
    "depreciation_cr": "Depreciation expense in crores",
    "ebit_cr": "EBIT (Earnings Before Interest and Tax) in crores",
    "ebit_margin_pct": "EBIT margin as percentage of revenue",
    "interest_cr": "Interest expense in crores",
    "other_income_cr": "Other income in crores",
    "exceptional_items_cr": "Exceptional/one-time items in crores",
    "share_of_profit_associate_cr": "Share of profit from associates in crores",
    "pbt_cr": "Profit Before Tax in crores",
    "tax_cr": "Tax expense in crores",
    "reported_pat_cr": "Reported Profit After Tax in crores",
    "adjusted_pat_cr": "Adjusted Profit After Tax in crores",
    "minority_interest_cr": "Minority interest in crores",
    "eps_basic_rs": "Basic Earnings Per Share in Rupees",
    "eps_diluted_rs": "Diluted Earnings Per Share in Rupees",
    "eps_adjusted_rs": "Adjusted Earnings Per Share in Rupees",
    "dps_rs": "Dividend Per Share in Rupees",
    
    # Growth Rates
    "revenue_growth_yoy_pct": "Revenue growth year-over-year percentage",
    "revenue_growth_qoq_pct": "Revenue growth quarter-over-quarter percentage",
    "ebitda_growth_yoy_pct": "EBITDA growth year-over-year percentage",
    "ebitda_growth_qoq_pct": "EBITDA growth quarter-over-quarter percentage",
    "pat_growth_yoy_pct": "PAT growth year-over-year percentage",
    "pat_growth_qoq_pct": "PAT growth quarter-over-quarter percentage",
    
    # Segment Data
    "segment_name": "Business segment name (e.g., Cement, Power, Healthcare)",
    "segment_revenue_cr": "Segment revenue in crores",
    "segment_ebitda_cr": "Segment EBITDA in crores",
    "segment_ebitda_margin_pct": "Segment EBITDA margin percentage",
    
    # Ratios
    "roe_pct": "Return on Equity percentage",
    "roce_pct": "Return on Capital Employed percentage",
    "net_profit_margin_pct": "Net profit margin percentage",
    "current_ratio": "Current ratio (current assets/current liabilities)",
    "quick_ratio": "Quick ratio (liquid assets/current liabilities)",
    "receivables_days": "Receivables days (accounts receivable/revenue * 365)",
    "inventory_days": "Inventory days (inventory/cost of goods sold * 365)",
    "payables_days": "Payables days (accounts payable/cost of goods sold * 365)",
    "debt_equity_ratio": "Debt to equity ratio",
    "interest_coverage_ratio": "Interest coverage ratio (EBIT/interest)",
    "ev_sales": "Enterprise Value to Sales ratio",
    "ev_ebitda": "Enterprise Value to EBITDA ratio",
    "pe_ratio": "Price to Earnings ratio",
    "pb_ratio": "Price to Book ratio",
}

COLUMN_SYNONYMS = {
    "market cap": ["market_cap_cr", "market_cap"],
    "market capitalization": ["market_cap_cr"],
    "revenue": ["revenue_sales_cr"],
    "sales": ["revenue_sales_cr"],
    "profit": ["reported_pat_cr", "adjusted_pat_cr"],
    "earnings": ["reported_pat_cr", "adjusted_pat_cr"],
    "eps": ["eps_basic_rs", "eps_diluted_rs", "eps_adjusted_rs"],
    "pe": ["pe_ratio"],
    "price to earnings": ["pe_ratio"],
    "pb": ["pb_ratio"],
    "price to book": ["pb_ratio"],
    "roe": ["roe_pct"],
    "return on equity": ["roe_pct"],
    "roce": ["roce_pct"],
    "return on capital employed": ["roce_pct"],
    "ebitda": ["ebitda_cr"],
    "ebit": ["ebit_cr"],
    "pat": ["reported_pat_cr", "adjusted_pat_cr"],
    "net profit": ["reported_pat_cr", "adjusted_pat_cr"],
    "dividend": ["dps_rs", "dividend_yield_pct"],
    "debt": ["debt_funds_cr", "debt_equity_ratio"],
    "cash": ["cash_cr"],
    "inventory": ["inventories_cr"],
    "receivables": ["accounts_receivable_cr"],
    "assets": ["total_assets_cr", "gross_fixed_assets_cr", "net_fixed_assets_cr"],
    "liabilities": ["total_liabilities_cr", "current_liabilities_cr"],
    "equity": ["equity_capital_cr", "shareholder_funds_cr"],
    "book value": ["bvps_rs"],
    "beta": ["beta"],
    "volume": ["month_6_avg_volume_lacs"],
    "52 week high": ["week_52_high_rs"],
    "52 week low": ["week_52_low_rs"],
    "52w high": ["week_52_high_rs"],
    "52w low": ["week_52_low_rs"],
}

def analyze_user_question(user_question: str):
    analysis_prompt = f"""You are a financial data analysis expert. Analyze the user's question and determine:

1. Which database to query (POSTGRES for numeric data, LANCEDB for qualitative analysis)
2. The specific company name (if mentioned)
3. The exact column/metric to query (if asking for numeric data)
4. Whether to use one or both databases

AVAILABLE COLUMNS AND THEIR MEANINGS:
{json.dumps(COLUMN_CONTEXT, indent=2)}

COMMON SYNONYMS:
{json.dumps(COLUMN_SYNONYMS, indent=2)}

USER QUESTION: "{user_question}"

Return your analysis as JSON with this exact structure:
{{
    "database": "POSTGRES" or "LANCEDB" or "BOTH",
    "company": "exact company name from question or null",
    "metric": "exact column name to query or null",
    "query_type": "numeric" or "qualitative" or "both",
    "reasoning": "brief explanation of your decision"
}}

Examples:
- "What is the market cap for ABB India Limited?" → {{"database": "POSTGRES", "company": "ABB India Limited", "metric": "market_cap_cr", "query_type": "numeric", "reasoning": "User is asking for specific numeric data (market cap)"}}
- "What did management say about the earnings?" → {{"database": "LANCEDB", "company": null, "metric": null, "query_type": "qualitative", "reasoning": "User is asking for qualitative commentary about earnings"}}
- "What was the EPS and what did management say about it?" → {{"database": "BOTH", "company": null, "metric": "eps_basic_rs", "query_type": "both", "reasoning": "User wants both numeric data (EPS) and qualitative commentary"}}

Return only valid JSON:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a precise financial data analyzer. Return only valid JSON."},
                {"role": "user", "content": analysis_prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```json"): content = content[7:]
        if content.endswith("```"): content = content[:-3]
        return json.loads(content.strip())
    except Exception as e:
        print(f"Error analyzing question: {e}")
        return None

def search_lancedb(query: str, company: str = None):
    try:
        db = lancedb.connect(LANCEDB_PATH)
        tbl = db.open_table("chunks")
        qvec = embed([query])[0]
        search = tbl.search(qvec).metric("cosine").limit(6)
        if company:
            search = search.where(f"company = '{company}'")
        results = search.select(["company", "section", "page_start", "text"]).to_list()
        return results
    except Exception as e:
        return {"error": f"LanceDB search failed: {str(e)}"}

def convert_decimal_to_float(value):
    if value is not None:
        try:
            return float(value)
        except (ValueError, TypeError):
            return value
    return value

def generate_sql_query_with_tools(user_question: str):
    tools = [
        {
            "type": "function",
            "function": {
                "name": "generate_sql_query",
                "description": "Generate a SQL query to retrieve financial data from the facts table based on user's question",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "company_filter": {"type": "string", "description": "Company name or partial name to filter by (use ILIKE for partial matching)"},
                        "column_name": {"type": "string", "description": "Exact column name from the facts table to query"},
                        "order_by": {"type": "string", "description": "Column to order results by (defaults to the queried column)", "enum": ["ASC", "DESC"]},
                        "limit_count": {"type": "integer", "description": "Number of results to return (default 10, max 50)"}
                    },
                    "required": ["column_name"]
                }
            }
        }
    ]

    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'facts' 
            AND column_name NOT IN ('id', 'created_at', 'updated_at')
            ORDER BY column_name
            """
        )
        available_columns = cur.fetchall()
        cur.close(); conn.close()
        column_context = "Available columns in facts table:\n" + "".join([f"- {n} ({t})\n" for n, t in available_columns])
    except Exception:
        column_context = "Error retrieving column information"

    system_prompt = f"""You are a SQL query generator for a financial database. 

{column_context}

Based on the user's question, generate a SQL query to retrieve the relevant financial data.
Common financial metrics and their column names:
- Market Cap: market_cap_cr
- Revenue/Sales: revenue_sales_cr  
- EPS: eps_basic_rs
- Profit/PAT: reported_pat_cr
- EBITDA: ebitda_cr
- EBIT: ebit_cr
- PE Ratio: pe_ratio
- PB Ratio: pb_ratio
- ROE: roe_pct
- ROCE: roce_pct
- Dividend Yield: dividend_yield_pct
- DPS: dps_rs
- Cash: cash_cr
- Debt: debt_funds_cr
- Debt-Equity Ratio: debt_equity_ratio
- Beta: beta
- Face Value: face_value_rs
- BVPS: bvps_rs

Always use ILIKE for company name matching to handle partial names and case insensitivity.
Always filter out NULL values for the queried column.
Default to ordering by the queried column in DESC order.
Limit results to 10 by default unless user asks for more."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_question}
            ],
            tools=tools,
            tool_choice={"type": "function", "function": {"name": "generate_sql_query"}}
        )
        tool_call = response.choices[0].message.tool_calls[0]
        return json.loads(tool_call.function.arguments)
    except Exception as e:
        return {"error": f"Failed to generate SQL query: {str(e)}"}

def query_postgres_with_tools(user_question: str):
    try:
        query_params = generate_sql_query_with_tools(user_question)
        if "error" in query_params:
            return query_params
        company_filter = query_params.get("company_filter", "")
        column_name = query_params.get("column_name")
        order_by = query_params.get("order_by", "DESC")
        limit_count = min(query_params.get("limit_count", 10), 50)
        if not column_name:
            return {"error": "No column specified for query"}
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'facts' AND column_name = %s
            """,
            [column_name],
        )
        if not cur.fetchone():
            return {"error": f"Column '{column_name}' not found in facts table"}
        if company_filter:
            sql = f"""
            SELECT company, {column_name}
            FROM facts
            WHERE company ILIKE %s
              AND {column_name} IS NOT NULL
            ORDER BY {column_name} {order_by}
            LIMIT %s
            """
            params = [f"%{company_filter}%", limit_count]
        else:
            sql = f"""
            SELECT company, {column_name}
            FROM facts
            WHERE {column_name} IS NOT NULL
            ORDER BY {column_name} {order_by}
            LIMIT %s
            """
            params = [limit_count]
        print(f"Generated SQL: {sql}")
        print(f"Parameters: {params}")
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close(); conn.close()
        results = []
        for company_name, value in rows:
            if value is not None:
                results.append({"company": company_name, "value": convert_decimal_to_float(value), "metric": column_name})
        if not results:
            return {"error": f"No data found for query: {user_question}"}
        return results
    except Exception as e:
        return {"error": f"Postgres query failed: {str(e)}"}

def query_postgres(company: str, metric: str):
    return query_postgres_with_tools(f"Get {metric} for {company}")

def get_company_suggestions():
    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT company FROM facts ORDER BY company")
        companies = [row[0] for row in cur.fetchall()]
        cur.close(); conn.close()
        return companies
    except Exception:
        return []

def get_metric_suggestions():
    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'facts' 
              AND column_name NOT IN ('company', 'doc_id', 'created_at', 'updated_at')
              AND data_type IN ('numeric', 'integer', 'bigint', 'decimal')
            ORDER BY column_name
            """
        )
        metrics = [row[0] for row in cur.fetchall()]
        cur.close(); conn.close()
        return metrics
    except Exception:
        return []

def timeout_handler(signum, frame):
    raise TimeoutError("API call timed out")

def chat_with_rag(user_question: str, conversation_history: list = None):
    if conversation_history is None:
        conversation_history = []
    try:
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(TIMEOUT_SECONDS)
        print("🔍 Analyzing your question...")
        analysis = analyze_user_question(user_question)
        if not analysis:
            signal.alarm(0)
            return "Sorry, I encountered an error analyzing your question. Please try again."
        print(f"📊 Analysis: {analysis['reasoning']}")
        print(f"🗄️  Database: {analysis['database']}")
        if analysis['company']:
            print(f"�� Company: {analysis['company']}")
        if analysis['metric']:
            print(f"📈 Metric: {analysis['metric']}")
        results = {}
        if analysis['database'] in ['POSTGRES', 'BOTH']:
            print("🔢 Querying PostgreSQL for numeric data using tool calling...")
            results['postgres'] = query_postgres_with_tools(user_question)
        if analysis['database'] in ['LANCEDB', 'BOTH']:
            print("📝 Querying LanceDB for qualitative data...")
            lancedb_query = user_question
            if analysis['company']:
                lancedb_query += f" for {analysis['company']}"
            lancedb_result = search_lancedb(lancedb_query, analysis['company'])
            results['lancedb'] = lancedb_result
        print("🧠 Generating comprehensive response...")
        response_prompt = f"""You are a financial research assistant. Based on the user's question and the data retrieved, provide a comprehensive answer.

USER QUESTION: "{user_question}"

ANALYSIS: {json.dumps(analysis, indent=2)}

DATA RETRIEVED: {json.dumps(results, indent=2)}

Provide a clear, informative response that:
1. Directly answers the user's question
2. Uses the specific data retrieved
3. Explains any limitations or missing data
4. Suggests follow-up questions if relevant

Be conversational but professional. If there are errors in the data retrieval, explain what went wrong and suggest alternatives."""
        final_response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a helpful financial research assistant."},
                {"role": "user", "content": response_prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )
        signal.alarm(0)
        return final_response.choices[0].message.content
    except TimeoutError:
        signal.alarm(0)
        return f"Error: Request timed out after {TIMEOUT_SECONDS} seconds. Please try again."
    except Exception as e:
        signal.alarm(0)
        return f"Error: {str(e)}"


