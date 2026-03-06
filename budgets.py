from load_data import load_transactions, filter_by_month
from analyze import spending_by_category
import pandas as pd

# Define your monthly budgets (customize these!)
MONTHLY_BUDGETS = {
    'Dining': 150.00,
    'Groceries': 250.00,
    'Shopping': 100.00,
    'Entertainment': 50.00,
    'Transportation': 100.00,
    'Utilities': 200.00,
    # Housing and Investment don't need budgets (fixed costs)
}


def check_budget(df, budgets=None):
    """
    Compare actual spending against budgets.
    
    Args:
        df: DataFrame with transactions
        budgets: Dictionary of category budgets (uses MONTHLY_BUDGETS if None)
        
    Returns:
        DataFrame with budget comparison
    """
    if budgets is None:
        budgets = MONTHLY_BUDGETS
    
    # Get actual spending by category (expenses only)
    actual_spending = spending_by_category(df, include_investments=False)
    
    # Create comparison DataFrame
    budget_data = []
    
    for category in budgets.keys():
        actual = actual_spending.get(category, 0)
        budget = budgets[category]
        difference = budget - actual
        utilization = (actual / budget * 100) if budget > 0 else 0
        status = '✅ Under' if difference >= 0 else '⚠️ Over'
        
        budget_data.append({
            'category': category,
            'actual': actual,
            'budget': budget,
            'difference': difference,
            'utilization': utilization,
            'status': status
        })
    
    budget_df = pd.DataFrame(budget_data)
    budget_df = budget_df.sort_values('utilization', ascending=False)
    
    return budget_df


def get_budget_alerts(budget_df):
    """
    Generate alerts for budget issues.
    
    Args:
        budget_df: DataFrame from check_budget()
        
    Returns:
        List of alert messages
    """
    alerts = []
    
    # Over budget alerts
    over_budget = budget_df[budget_df['difference'] < 0]
    for _, row in over_budget.iterrows():
        alerts.append(
            f"⚠️ OVER BUDGET: {row['category']} - "
            f"${abs(row['difference']):.2f} over (${row['actual']:.2f} / ${row['budget']:.2f})"
        )
    
    # Near budget warnings (>90% utilization)
    near_budget = budget_df[(budget_df['utilization'] >= 90) & (budget_df['difference'] >= 0)]
    for _, row in near_budget.iterrows():
        alerts.append(
            f"⚡ WARNING: {row['category']} - "
            f"{row['utilization']:.0f}% used (${row['actual']:.2f} / ${row['budget']:.2f})"
        )
    
    if not alerts:
        alerts.append("✅ All budgets are healthy! Great job!")
    
    return alerts


def monthly_budget_report(df, year, month, budgets=None):
    """
    Generate a complete budget report for a specific month.
    
    Args:
        df: DataFrame with all transactions
        year: Year (e.g., 2024)
        month: Month (1-12)
        budgets: Dictionary of category budgets
        
    Returns:
        Formatted report string
    """
    # Filter to specific month
    month_df = filter_by_month(df, year, month)
    
    if len(month_df) == 0:
        return f"No transactions found for {year}-{month:02d}"
    
    # Check budgets
    budget_df = check_budget(month_df, budgets)
    alerts = get_budget_alerts(budget_df)
    
    # Build report
    month_name = pd.Timestamp(year=year, month=month, day=1).strftime('%B %Y')
    
    report = f"\n{'='*60}\n"
    report += f"💳 BUDGET REPORT - {month_name}\n"
    report += f"{'='*60}\n\n"
    
    # Budget status table
    for _, row in budget_df.iterrows():
        bar_length = 20
        filled = int(row['utilization'] / 100 * bar_length)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        report += f"{row['category']:15s}  ${row['actual']:7.2f} / ${row['budget']:7.2f}  "
        report += f"[{bar}] {row['utilization']:5.1f}%  {row['status']}\n"
    
    # Totals
    total_actual = budget_df['actual'].sum()
    total_budget = budget_df['budget'].sum()
    overall_util = (total_actual / total_budget * 100) if total_budget > 0 else 0
    
    report += f"\n{'-'*60}\n"
    report += f"{'TOTAL':15s}  ${total_actual:7.2f} / ${total_budget:7.2f}  "
    report += f"               {overall_util:5.1f}%\n"
    
    # Alerts section
    report += f"\n{'='*60}\n"
    report += "🚨 ALERTS\n"
    report += f"{'='*60}\n"
    for alert in alerts:
        report += f"{alert}\n"
    
    return report


# Test the module
if __name__ == "__main__":
    print("🧪 Testing budget module...\n")
    
    # Load data
    transactions = load_transactions()
    
    # January 2024 budget report
    print(monthly_budget_report(transactions, 2024, 1))
    
    print("\n" + "="*60)
    
    # February 2024 budget report
    print(monthly_budget_report(transactions, 2024, 2))