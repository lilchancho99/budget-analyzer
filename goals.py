from load_data import load_transactions
from analyze import calculate_summary
import pandas as pd
from datetime import datetime

# Define your financial goals
FINANCIAL_GOALS = {
    'Roth IRA 2024': {
        'target': 6500.00,
        'category': 'Investment',
        'description': 'Roth IRA',
        'deadline': '2024-12-31',
        'type': 'annual'
    },
    'Emergency Fund': {
        'target': 10000.00,
        'category': 'Emergency Fund',  # Match the category name
        'description': 'HYSA',
        'deadline': '2025-06-30',
        'type': 'one-time'
    },
    'Travel Fund': {
        'target': 3000.00,
        'category': 'Travel Fund',  # Match the category name
        'description': 'Travel',
        'deadline': '2024-08-01',
        'type': 'one-time'
    }
}



def calculate_goal_progress(df, goal_name, goal_info):
    """
    Calculate progress toward a specific financial goal.
    
    Args:
        df: DataFrame with transactions
        goal_name: Name of the goal
        goal_info: Dictionary with goal details
        
    Returns:
        Dictionary with progress information
    """
    target = goal_info['target']
    category = goal_info.get('category')
    description = goal_info.get('description', '')
    deadline = pd.to_datetime(goal_info.get('deadline'))
    
    # Filter relevant transactions
    # For investments/savings, look for negative amounts (money going out to these categories)
    relevant_transactions = df[
        (df['category'] == category) | 
        (df['description'].str.contains(description, case=False, na=False))
    ]
    
    # Calculate total contributed (absolute value since investments are negative)
    current = abs(relevant_transactions['amount'].sum())
    
    # Calculate progress
    progress_pct = (current / target * 100) if target > 0 else 0
    remaining = target - current
    
    # Calculate if on track
    today = pd.Timestamp.now()
    if deadline > today:
        days_total = (deadline - df['date'].min()).days
        days_elapsed = (today - df['date'].min()).days
        expected_progress = (days_elapsed / days_total * 100) if days_total > 0 else 0
        on_track = progress_pct >= expected_progress
    else:
        on_track = progress_pct >= 100
    
    # Estimated completion date (if continuing at current rate)
    if current > 0 and remaining > 0:
        days_so_far = (today - df['date'].min()).days
        daily_rate = current / days_so_far if days_so_far > 0 else 0
        if daily_rate > 0:
            days_to_complete = remaining / daily_rate
            estimated_completion = today + pd.Timedelta(days=days_to_complete)
        else:
            estimated_completion = None
    else:
        estimated_completion = deadline if progress_pct < 100 else today
    
    return {
        'goal_name': goal_name,
        'target': target,
        'current': current,
        'remaining': remaining,
        'progress_pct': progress_pct,
        'deadline': deadline,
        'on_track': on_track,
        'estimated_completion': estimated_completion,
        'status': '✅ On Track' if on_track else '⚠️ Behind Schedule'
    }


def track_all_goals(df, goals=None):
    """
    Track progress for all defined goals.
    
    Args:
        df: DataFrame with transactions
        goals: Dictionary of goals (uses FINANCIAL_GOALS if None)
        
    Returns:
        List of progress dictionaries
    """
    if goals is None:
        goals = FINANCIAL_GOALS
    
    progress_list = []
    for goal_name, goal_info in goals.items():
        progress = calculate_goal_progress(df, goal_name, goal_info)
        progress_list.append(progress)
    
    return progress_list


def generate_goals_report(df, goals=None):
    """
    Generate a formatted report of all goal progress.
    
    Args:
        df: DataFrame with transactions
        goals: Dictionary of goals
        
    Returns:
        Formatted report string
    """
    progress_list = track_all_goals(df, goals)
    
    report = f"\n{'='*70}\n"
    report += "🎯 FINANCIAL GOALS PROGRESS\n"
    report += f"{'='*70}\n\n"
    
    for progress in progress_list:
        # Progress bar
        bar_length = 30
        filled = int(progress['progress_pct'] / 100 * bar_length)
        filled = min(filled, bar_length)  # Cap at 100%
        bar = '█' * filled + '░' * (bar_length - filled)
        
        report += f"📊 {progress['goal_name']}\n"
        report += f"   Target:    ${progress['target']:,.2f}\n"
        report += f"   Current:   ${progress['current']:,.2f}\n"
        report += f"   Remaining: ${progress['remaining']:,.2f}\n"
        report += f"   Progress:  [{bar}] {progress['progress_pct']:.1f}%\n"
        report += f"   Deadline:  {progress['deadline'].strftime('%Y-%m-%d')}\n"
        
        if progress['estimated_completion']:
            report += f"   Estimated: {progress['estimated_completion'].strftime('%Y-%m-%d')}\n"
        
        report += f"   Status:    {progress['status']}\n"
        report += f"\n{'-'*70}\n\n"
    
    return report


# Test the module
if __name__ == "__main__":
    print("🧪 Testing goals module...\n")
    
    # Load data
    transactions = load_transactions()
    
    # Generate goals report
    print(generate_goals_report(transactions))
    
    # Individual goal check
    print("\n" + "="*70)
    print("🔍 DETAILED GOAL ANALYSIS\n")
    
    progress_list = track_all_goals(transactions)
    for progress in progress_list:
        if not progress['on_track']:
            monthly_needed = progress['remaining'] / 6  # Assume 6 months remaining
            print(f"⚠️ {progress['goal_name']}:")
            print(f"   You need to save ${monthly_needed:,.2f}/month to reach your goal on time!\n")