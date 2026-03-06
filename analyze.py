import pandas as pd
from load_data import load_transactions, filter_by_month

def calculate_summary(df):
    """
    Calculate financial summary for a set of transactions.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        dict with summary statistics
    """
    # Separate by type
    income_df = df[df['type'] == 'income']
    expense_df = df[df['type'] == 'expense']
    investment_df = df[df['type'] == 'investment']
    
    # Calculate totals
    total_income = income_df['amount'].sum()
    total_expenses = abs(expense_df['amount'].sum())  # True spending only
    total_invested = abs(investment_df['amount'].sum())  # Money saved/invested
    
    # Net cash flow = income - expenses - investments
    net_cash_flow = total_income - total_expenses - total_invested
    
    # Savings rate = (money invested / money earned) * 100
    savings_rate = (total_invested / total_income * 100) if total_income > 0 else 0
    
    # True expense rate (what % you actually spent on consumption)
    expense_rate = (total_expenses / total_income * 100) if total_income > 0 else 0
    
    return {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_invested': total_invested,
        'net_cash_flow': net_cash_flow,
        'savings_rate': savings_rate,
        'expense_rate': expense_rate,
        'transaction_count': len(df)
    }


def spending_by_category(df, include_investments=False):
    """
    Break down spending by category.
    
    Args:
        df: DataFrame with transactions
        include_investments: If True, include investments. If False, only expenses.
        
    Returns:
        DataFrame with spending per category, sorted by amount
    """
    # Filter based on what we want to include
    if include_investments:
        # All outflows (expenses + investments)
        outflows = df[df['amount'] < 0].copy()
    else:
        # Only true expenses (exclude investments)
        outflows = df[df['type'] == 'expense'].copy()
    
    # Group by category and sum
    category_spending = outflows.groupby('category')['amount'].sum()
    
    # Convert to positive and sort from highest to lowest
    category_spending = abs(category_spending).sort_values(ascending=False)
    
    return category_spending


def top_merchants(df, n=5):
    """
    Find the top N merchants by total spending.
    
    Args:
        df: DataFrame with transactions
        n: Number of top merchants to return
        
    Returns:
        DataFrame with top merchants and spending
    """
    # Only expenses
    expenses = df[df['amount'] < 0].copy()
    
    # Group by description (merchant) and sum
    merchant_spending = expenses.groupby('description')['amount'].sum()
    
    # Convert to positive and get top N
    merchant_spending = abs(merchant_spending).sort_values(ascending=False).head(n)
    
    return merchant_spending


def monthly_comparison(df):
    """
    Compare income, expenses, and investments across different months.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        DataFrame with monthly summaries
    """
    # Extract year and month
    df = df.copy()
    df['year_month'] = df['date'].dt.to_period('M')
    
    # Group by month
    monthly = df.groupby('year_month').apply(
        lambda x: pd.Series({
            'income': x[x['type'] == 'income']['amount'].sum(),
            'expenses': abs(x[x['type'] == 'expense']['amount'].sum()),
            'investments': abs(x[x['type'] == 'investment']['amount'].sum()),
            'net': x['amount'].sum(),
            'transactions': len(x)
        })
    )
    
    return monthly


# Test the module
if __name__ == "__main__":
    print("🧪 Testing analyze module...\n")
    
    # Load data
    transactions = load_transactions()
    
    # Overall summary
    print("=" * 50)
    print("📊 OVERALL FINANCIAL SUMMARY")
    print("=" * 50)
    summary = calculate_summary(transactions)
    print(f"Total Income:      ${summary['total_income']:,.2f}")
    print(f"Total Expenses:    ${summary['total_expenses']:,.2f}")
    print(f"Total Invested:    ${summary['total_invested']:,.2f}")
    print(f"Net Cash Flow:     ${summary['net_cash_flow']:,.2f}")
    print(f"Savings Rate:      {summary['savings_rate']:.1f}%")
    print(f"Expense Rate:      {summary['expense_rate']:.1f}%")
    print(f"Transactions:      {summary['transaction_count']}")
    
    # Spending by category (expenses only)
    print("\n" + "=" * 50)
    print("💳 SPENDING BY CATEGORY (Expenses Only)")
    print("=" * 50)
    category_breakdown = spending_by_category(transactions, include_investments=False)
    for category, amount in category_breakdown.items():
        print(f"{category:20s} ${amount:,.2f}")
    
    # All outflows (expenses + investments)
    print("\n" + "=" * 50)
    print("💸 ALL OUTFLOWS (Expenses + Investments)")
    print("=" * 50)
    all_outflows = spending_by_category(transactions, include_investments=True)
    for category, amount in all_outflows.items():
        print(f"{category:20s} ${amount:,.2f}")
    
    # Top merchants
    print("\n" + "=" * 50)
    print("🏪 TOP 5 MERCHANTS")
    print("=" * 50)
    top_5 = top_merchants(transactions, n=5)
    for merchant, amount in top_5.items():
        print(f"{merchant:30s} ${amount:,.2f}")
    
    # Monthly comparison
    print("\n" + "=" * 50)
    print("📅 MONTHLY COMPARISON")
    print("=" * 50)
    monthly = monthly_comparison(transactions)
    print(monthly)