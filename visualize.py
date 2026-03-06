import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects  # Add this line
from load_data import load_transactions
from analyze import calculate_summary, spending_by_category, monthly_comparison

def plot_spending_by_category(df, save_path=None):
    """
    Create a pie chart of spending by category (expenses only).
    
    Args:
        df: DataFrame with transactions
        save_path: Optional path to save the chart
    """
    # Get spending by category (only true expenses, not investments)
    category_data = spending_by_category(df, include_investments=False)
    
    # Create figure with more width for the legend
    fig, ax = plt.subplots(figsize=(14, 8))
    
    colors = plt.cm.Set3(range(len(category_data)))
    
    # Create the pie chart WITH percentages
    wedges, texts, autotexts = ax.pie(
        category_data.values,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        pctdistance=0.85,
        explode=[0.05 if i == 0 else 0 for i in range(len(category_data))]
    )
    
    # Style the percentage text - black with white outline for visibility
    for i, autotext in enumerate(autotexts):
        autotext.set_color('black')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(11)
        # Add white outline for readability on all colors
        autotext.set_path_effects([
            path_effects.withStroke(linewidth=3, foreground='white')
        ])
        
        # Manually adjust small percentages to avoid overlap
        # Transportation is usually index 5 (2.0%)
        # Entertainment is usually index 6 (0.5%)
        pct_value = category_data.values[i] / category_data.sum() * 100
        
        if pct_value < 3:  # For very small slices
            current_pos = autotext.get_position()
            if i == len(autotexts) - 1:  # Last item (Entertainment)
                # Move down
                autotext.set_position((current_pos[0], current_pos[1] - 0.15))
            elif pct_value < 3 and i == len(autotexts) - 2:  # Second to last (Transportation)
                # Move up
                autotext.set_position((current_pos[0], current_pos[1] + 0.15))
    
    # Create a clean legend with BOTH percentage and dollar amounts
    total = category_data.sum()
    legend_labels = [
        f'{cat}: ${amt:,.2f} ({amt/total*100:.1f}%)' 
        for cat, amt in category_data.items()
    ]
    
    ax.legend(
        legend_labels,
        title="Categories",
        loc="center left",
        bbox_to_anchor=(1.05, 0.5),
        fontsize=11,
        title_fontsize=13,
        frameon=True,
        fancybox=True,
        shadow=True
    )
    
    plt.title('Spending Breakdown by Category\n(Expenses Only)', 
              fontsize=18, fontweight='bold', pad=20)
    plt.axis('equal')
    
    # Adjust layout to prevent cutoff
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
        print(f"✅ Chart saved to {save_path}")
    else:
        plt.show()

def plot_monthly_comparison(df, save_path=None):
    """
    Create a bar chart comparing income, expenses, and investments by month.
    
    Args:
        df: DataFrame with transactions
        save_path: Optional path to save the chart
    """
    # Get monthly data
    monthly = monthly_comparison(df)
    
    # Create bar chart
    fig, ax = plt.subplots(figsize=(12, 7))
    
    x = range(len(monthly))
    width = 0.25
    
    bars1 = ax.bar([i - width for i in x], monthly['income'], width, 
                    label='Income', color='#2ecc71', alpha=0.8)
    bars2 = ax.bar([i for i in x], monthly['expenses'], width, 
                    label='Expenses', color='#e74c3c', alpha=0.8)
    bars3 = ax.bar([i + width for i in x], monthly['investments'], width, 
                    label='Investments', color='#3498db', alpha=0.8)
    
    ax.set_xlabel('Month', fontsize=12, fontweight='bold')
    ax.set_ylabel('Amount ($)', fontsize=12, fontweight='bold')
    ax.set_title('Monthly Financial Overview', fontsize=16, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([str(period) for period in monthly.index])
    ax.legend(fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'${height:,.0f}',
                       ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
        print(f"✅ Chart saved to {save_path}")
    else:
        plt.show()


def plot_savings_rate_trend(df, save_path=None):
    """
    Create a line chart showing savings rate over time.
    
    Args:
        df: DataFrame with transactions
        save_path: Optional path to save the chart
    """
    df_copy = df.copy()
    df_copy['year_month'] = df_copy['date'].dt.to_period('M')
    
    # Calculate savings rate per month
    monthly_data = []
    for period in sorted(df_copy['year_month'].unique()):
        month_df = df_copy[df_copy['year_month'] == period]
        summary = calculate_summary(month_df)
        monthly_data.append({
            'period': str(period),
            'savings_rate': summary['savings_rate']
        })
    
    import pandas as pd
    monthly_df = pd.DataFrame(monthly_data)
    
    # Create line chart
    plt.figure(figsize=(10, 6))
    plt.plot(monthly_df['period'], monthly_df['savings_rate'], 
             marker='o', linewidth=2.5, markersize=10, color='#3498db')
    plt.xlabel('Month', fontsize=12, fontweight='bold')
    plt.ylabel('Savings Rate (%)', fontsize=12, fontweight='bold')
    plt.title('Savings Rate Trend Over Time', fontsize=16, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.ylim(0, max(monthly_df['savings_rate']) * 1.3 if len(monthly_df) > 0 else 100)
    
    # Add value labels
    for i, row in monthly_df.iterrows():
        plt.text(i, row['savings_rate'] + 1, f"{row['savings_rate']:.1f}%", 
                ha='center', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
        print(f"✅ Chart saved to {save_path}")
    else:
        plt.show()


def generate_all_charts(save=False):
    """
    Generate all visualization charts.
    
    Args:
        save: If True, save charts to files instead of displaying
    """
    print("🎨 Generating visualizations...\n")
    
    # Load data
    transactions = load_transactions()
    
    # Generate charts
    print("\n📊 Creating spending breakdown chart...")
    plot_spending_by_category(transactions, 
                              save_path='spending_pie_chart.png' if save else None)
    
    print("\n📊 Creating monthly comparison chart...")
    plot_monthly_comparison(transactions,
                           save_path='monthly_comparison.png' if save else None)
    
    print("\n📈 Creating savings rate trend chart...")
    plot_savings_rate_trend(transactions,
                           save_path='savings_trend.png' if save else None)
    
    print("\n✅ All visualizations generated!")


# Test the visualizations
if __name__ == "__main__":
    generate_all_charts(save=False)  # Set to True to save as PNG files