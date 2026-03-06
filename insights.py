from load_data import load_transactions, filter_by_month
from analyze import calculate_summary, spending_by_category, monthly_comparison
from budgets import check_budget, MONTHLY_BUDGETS
from goals import track_all_goals, FINANCIAL_GOALS
import pandas as pd

def generate_spending_insights(df):
    """
    Analyze spending patterns and generate insights.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        List of insight strings
    """
    insights = []
    
    # Get monthly data
    monthly = monthly_comparison(df)
    
    if len(monthly) < 2:
        insights.append("ℹ️ Not enough data for trend analysis. Add more months!")
        return insights
    
    # Compare most recent two months
    latest_month = monthly.iloc[-1]
    previous_month = monthly.iloc[-2]
    
    # Expense trend
    expense_change = latest_month['expenses'] - previous_month['expenses']
    expense_pct = (expense_change / previous_month['expenses'] * 100) if previous_month['expenses'] > 0 else 0
    
    if expense_pct > 10:
        insights.append(f"⚠️ Your expenses increased by ${expense_change:,.2f} ({expense_pct:.1f}%) from last month. Review your spending!")
    elif expense_pct < -10:
        insights.append(f"✅ Great job! You reduced expenses by ${abs(expense_change):,.2f} ({abs(expense_pct):.1f}%) from last month!")
    else:
        insights.append(f"📊 Your spending is stable (changed by {expense_pct:+.1f}% from last month).")
    
    # Savings trend
    if 'net' in latest_month:
        net_change = latest_month['net'] - previous_month['net']
        if net_change > 0:
            insights.append(f"💰 You saved ${net_change:,.2f} MORE this month compared to last month!")
        elif net_change < 0:
            insights.append(f"⚠️ You saved ${abs(net_change):,.2f} LESS this month compared to last month.")
    
    return insights


def identify_top_spending_opportunities(df):
    """
    Identify categories where spending could be optimized.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        List of recommendation strings
    """
    recommendations = []
    
    # Get spending by category
    spending = spending_by_category(df, include_investments=False)
    
    # Identify largest discretionary categories
    discretionary = ['Dining', 'Shopping', 'Entertainment']
    discretionary_spending = {cat: amt for cat, amt in spending.items() if cat in discretionary}
    
    if discretionary_spending:
        top_category = max(discretionary_spending, key=discretionary_spending.get)
        top_amount = discretionary_spending[top_category]
        
        # Calculate potential savings
        potential_savings = top_amount * 0.20  # 20% reduction
        
        recommendations.append(
            f"💡 Your highest discretionary spending is {top_category} (${top_amount:,.2f}). "
            f"Reducing by 20% would save ${potential_savings:,.2f}/month!"
        )
    
    # Check for small frequent purchases
    expense_transactions = df[df['type'] == 'expense']
    small_purchases = expense_transactions[abs(expense_transactions['amount']) < 20]
    
    if len(small_purchases) > 5:
        small_total = abs(small_purchases['amount'].sum())
        recommendations.append(
            f"☕ You had {len(small_purchases)} small purchases (under $20) totaling ${small_total:,.2f}. "
            f"These add up! Consider reducing frequency."
        )
    
    return recommendations


def budget_performance_insights(df, year, month):
    """
    Generate insights about budget performance.
    
    Args:
        df: DataFrame with transactions
        year: Year
        month: Month
        
    Returns:
        List of insight strings
    """
    insights = []
    
    month_df = filter_by_month(df, year, month)
    budget_df = check_budget(month_df, MONTHLY_BUDGETS)
    
    # Count over-budget categories
    over_budget = budget_df[budget_df['difference'] < 0]
    
    if len(over_budget) > 0:
        for _, row in over_budget.iterrows():
            insights.append(
                f"📌 {row['category']}: Over budget by ${abs(row['difference']):.2f}. "
                f"Try to limit to ${row['budget']:.2f}/month."
            )
    else:
        insights.append("✅ All categories are within budget! Excellent discipline!")
    
    # Identify well-managed categories
    efficient = budget_df[budget_df['utilization'] < 50]
    if len(efficient) > 0:
        best_category = efficient.iloc[0]['category']
        insights.append(f"🌟 You're doing great with {best_category}! Well under budget.")
    
    return insights


def goal_achievement_insights(df):
    """
    Generate insights about goal progress.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        List of insight strings
    """
    insights = []
    
    progress_list = track_all_goals(df, FINANCIAL_GOALS)
    
    # Find goal with best progress
    if progress_list:
        best_goal = max(progress_list, key=lambda x: x['progress_pct'])
        
        if best_goal['progress_pct'] > 50:
            insights.append(f"🎯 Great progress on {best_goal['goal_name']}! You're over halfway there!")
        elif best_goal['progress_pct'] > 0:
            insights.append(f"🎯 Keep going on {best_goal['goal_name']} - you're at {best_goal['progress_pct']:.1f}%!")
    
    # Identify goals needing attention
    behind_goals = [g for g in progress_list if not g['on_track']]
    
    if len(behind_goals) > 2:
        insights.append(
            f"⚠️ You're behind on {len(behind_goals)} goals. Consider prioritizing or adjusting deadlines."
        )
    
    return insights


def generate_comprehensive_report(df, year=None, month=None):
    """
    Generate a comprehensive financial insights report.
    
    Args:
        df: DataFrame with transactions
        year: Optional year for month-specific insights
        month: Optional month for month-specific insights
        
    Returns:
        Formatted report string
    """
    report = f"\n{'='*70}\n"
    report += "💡 FINANCIAL INSIGHTS & RECOMMENDATIONS\n"
    report += f"{'='*70}\n\n"
    
    # Overall spending insights
    report += "📊 SPENDING PATTERNS\n"
    report += f"{'-'*70}\n"
    for insight in generate_spending_insights(df):
        report += f"{insight}\n"
    
    report += f"\n{'='*70}\n\n"
    
    # Optimization opportunities
    report += "💰 SAVINGS OPPORTUNITIES\n"
    report += f"{'-'*70}\n"
    for rec in identify_top_spending_opportunities(df):
        report += f"{rec}\n"
    
    report += f"\n{'='*70}\n\n"
    
    # Budget performance (if month specified)
    if year and month:
        report += f"📋 BUDGET PERFORMANCE - {year}-{month:02d}\n"
        report += f"{'-'*70}\n"
        for insight in budget_performance_insights(df, year, month):
            report += f"{insight}\n"
        report += f"\n{'='*70}\n\n"
    
    # Goal insights
    report += "🎯 GOAL PROGRESS\n"
    report += f"{'-'*70}\n"
    for insight in goal_achievement_insights(df):
        report += f"{insight}\n"
    
    report += f"\n{'='*70}\n"
    
    return report


# Test the module
if __name__ == "__main__":
    print("🧪 Testing insights module...\n")
    
    # Load data
    transactions = load_transactions()
    
    # Generate comprehensive report
    print(generate_comprehensive_report(transactions, year=2024, month=2))