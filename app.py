import streamlit as st
import pandas as pd
from datetime import datetime

# Import your modules
from load_data import load_transactions, filter_by_month, get_date_range
from analyze import calculate_summary, spending_by_category, monthly_comparison
from budgets import check_budget, monthly_budget_report, MONTHLY_BUDGETS
from goals import track_all_goals, FINANCIAL_GOALS
from insights import generate_comprehensive_report
import visualize

# ========== PASSWORD PROTECTION ==========
def check_password():
    """Returns `True` if the user had correct username and password."""
    
    def credentials_entered():
        """Checks whether username and password entered by the user are correct."""
        if (st.session_state["username"] == st.secrets["username"] and 
            st.session_state["password"] == st.secrets["password"]):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # First run, show inputs
        st.text_input("👤 Username", on_change=credentials_entered, key="username")
        st.text_input("🔒 Password", type="password", on_change=credentials_entered, key="password")
        st.info("Please enter your credentials to access the dashboard.")
        return False
    elif not st.session_state["password_correct"]:
        # Credentials incorrect
        st.text_input("👤 Username", on_change=credentials_entered, key="username")
        st.text_input("🔒 Password", type="password", on_change=credentials_entered, key="password")
        st.error("😕 Incorrect username or password. Please try again.")
        return False
    else:
        # Credentials correct
        return True

if not check_password():
    st.stop()
# ========== END PASSWORD PROTECTION ==========

# Page configuration
st.set_page_config(
    page_title="Budget Analyzer",
    page_icon="💰",
    layout="wide"
)

# Title and description
st.title("💰 Budget Analyzer Dashboard")
st.markdown("**Your Personal Finance Intelligence System**")
st.divider()

# Load data
@st.cache_data
def load_data():
    """Load transaction data with caching"""
    return load_transactions()

try:
    df = load_data()
    
    # Sidebar filters
    st.sidebar.header("📅 Filters")
    
    # Date range selector
    min_date, max_date = get_date_range(df)
    
    # Month selector
    available_months = df['date'].dt.to_period('M').unique()
    month_options = [f"{m}" for m in sorted(available_months)]
    
    selected_month = st.sidebar.selectbox(
        "Select Month",
        options=month_options,
        index=len(month_options)-1  # Default to most recent
    )
    
    # Parse selected month
    year, month = map(int, selected_month.split('-'))
    month_df = filter_by_month(df, year, month)
    
    # Sidebar summary
    st.sidebar.divider()
    st.sidebar.header("📊 Quick Stats")
    summary = calculate_summary(month_df)
    st.sidebar.metric("💵 Income", f"${summary['total_income']:,.2f}")
    st.sidebar.metric("💸 Expenses", f"${summary['total_expenses']:,.2f}")
    st.sidebar.metric("💰 Net Savings", f"${summary['net_cash_flow']:,.2f}")
    st.sidebar.metric("📈 Savings Rate", f"{summary['savings_rate']:.1f}%")
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "💳 Budget Tracking", 
        "🎯 Goals", 
        "💡 Insights",
        "📈 Charts"
    ])
    
    # TAB 1: Overview
    with tab1:
        st.header(f"Financial Overview - {selected_month}")
        
        # Top metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Income",
                f"${summary['total_income']:,.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Total Expenses",
                f"${summary['total_expenses']:,.2f}",
                delta=None
            )
        
        with col3:
            st.metric(
                "Investments",
                f"${summary['total_invested']:,.2f}",
                delta=None
            )
        
        with col4:
            st.metric(
                "Net Cash Flow",
                f"${summary['net_cash_flow']:,.2f}",
                delta="Positive" if summary['net_cash_flow'] > 0 else "Negative"
            )
        
        st.divider()
        
        # Spending breakdown
        st.subheader("💸 Spending by Category")
        spending = spending_by_category(month_df, include_investments=False)
        
        # Create a nice dataframe
        spending_df = pd.DataFrame({
            'Category': spending.index,
            'Amount': [f"${amt:,.2f}" for amt in spending.values],
            'Percentage': [f"{amt/spending.sum()*100:.1f}%" for amt in spending.values]
        })
        
        st.dataframe(spending_df, width='stretch', hide_index=True)
        
        st.divider()
        
        # Recent transactions
        st.subheader("📝 Recent Transactions")
        recent = month_df.sort_values('date', ascending=False).head(10)
        
        display_df = recent[['date', 'description', 'amount', 'category']].copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(display_df, width='stretch', hide_index=True)
    
    # TAB 2: Budget Tracking
    with tab2:
        st.header(f"💳 Budget Performance - {selected_month}")
        
        budget_df = check_budget(month_df, MONTHLY_BUDGETS)
        
        # Budget status
        for _, row in budget_df.iterrows():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.subheader(row['category'])
                progress = min(row['utilization'] / 100, 1.0)
                st.progress(progress)
                st.caption(
                    f"${row['actual']:,.2f} / ${row['budget']:,.2f} "
                    f"({row['utilization']:.1f}%)"
                )
            
            with col2:
                if row['difference'] >= 0:
                    st.success(f"✅ ${row['difference']:,.2f} left")
                else:
                    st.error(f"⚠️ ${abs(row['difference']):,.2f} over")
        
        st.divider()
        
        # Overall budget health
        total_budget = budget_df['budget'].sum()
        total_actual = budget_df['actual'].sum()
        overall_util = (total_actual / total_budget * 100) if total_budget > 0 else 0
        
        st.subheader("Overall Budget Health")
        st.progress(min(overall_util / 100, 1.0))
        st.caption(f"${total_actual:,.2f} / ${total_budget:,.2f} ({overall_util:.1f}%)")
        
        if overall_util < 80:
            st.success("🎉 Great job staying under budget!")
        elif overall_util < 100:
            st.warning("⚡ Getting close to budget limits!")
        else:
            st.error("⚠️ Over budget this month!")
    
    # TAB 3: Goals
    with tab3:
        st.header("🎯 Financial Goals Progress")
        
        goals_progress = track_all_goals(df, FINANCIAL_GOALS)
        
        for goal in goals_progress:
            st.subheader(goal['goal_name'])
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                progress = min(goal['progress_pct'] / 100, 1.0)
                st.progress(progress)
                st.caption(
                    f"${goal['current']:,.2f} / ${goal['target']:,.2f} "
                    f"({goal['progress_pct']:.1f}%)"
                )
            
            with col2:
                if goal['on_track']:
                    st.success("✅ On Track")
                else:
                    st.error("⚠️ Behind")
            
            # Goal details
            with st.expander("📊 Goal Details"):
                st.write(f"**Remaining:** ${goal['remaining']:,.2f}")
                st.write(f"**Deadline:** {goal['deadline'].strftime('%Y-%m-%d')}")
                if goal['estimated_completion']:
                    st.write(f"**Estimated Completion:** {goal['estimated_completion'].strftime('%Y-%m-%d')}")
            
            st.divider()
    
    # TAB 4: Insights
    with tab4:
        st.header("💡 Financial Insights & Recommendations")
        
        # Generate insights
        insights_report = generate_comprehensive_report(df, year, month)
        
        # Display as formatted text
        st.text(insights_report)
    
    # TAB 5: Charts
    with tab5:
        st.header("📈 Visual Analytics")
        
        # Import matplotlib
        import matplotlib.pyplot as plt
        import matplotlib.patheffects as path_effects
        
        # Spending pie chart
        st.subheader("💸 Spending Breakdown")
        
        fig1, ax1 = plt.subplots(figsize=(10, 6))
        spending = spending_by_category(month_df, include_investments=False)
        
        colors = plt.cm.Set3(range(len(spending)))
        
        # Create pie chart WITHOUT category labels on the slices
        wedges, texts, autotexts = ax1.pie(
            spending.values,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            pctdistance=0.85
        )
        
        # Style the percentage text and manually adjust small slices
        for i, autotext in enumerate(autotexts):
            autotext.set_color('black')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)
            autotext.set_path_effects([
                path_effects.withStroke(linewidth=3, foreground='white')
            ])
            
            # Get percentage value
            pct_value = spending.values[i] / spending.sum() * 100
            
            # Manually adjust position for very small percentages
            if pct_value < 4:  # For small slices
                current_pos = autotext.get_position()
                # Last item (Transportation) - move down
                if i == len(autotexts) - 1:
                    autotext.set_position((current_pos[0], current_pos[1] - 0.15))
                # Second to last (Shopping) - move up  
                elif i == len(autotexts) - 2:
                    autotext.set_position((current_pos[0], current_pos[1] + 0.15))
        
        # Add legend with all category details
        total = spending.sum()
        legend_labels = [
            f'{cat}: ${amt:,.2f} ({amt/total*100:.1f}%)' 
            for cat, amt in spending.items()
        ]
        
        ax1.legend(
            legend_labels,
            title="Categories",
            loc="center left",
            bbox_to_anchor=(1.1, 0.5),
            fontsize=10
        )
        
        ax1.set_title(f'Spending Breakdown - {selected_month}', 
                      fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig1)
        
        st.divider()
        
        # Monthly comparison bar chart
        st.subheader("📊 Monthly Comparison")
        
        monthly = monthly_comparison(df)
        
        fig2, ax2 = plt.subplots(figsize=(12, 6))
        
        x = range(len(monthly))
        width = 0.25
        
        ax2.bar([i - width for i in x], monthly['income'], width, 
                label='Income', color='#2ecc71', alpha=0.8)
        ax2.bar([i for i in x], monthly['expenses'], width, 
                label='Expenses', color='#e74c3c', alpha=0.8)
        ax2.bar([i + width for i in x], monthly['investments'], width, 
                label='Investments', color='#3498db', alpha=0.8)
        
        ax2.set_xlabel('Month')
        ax2.set_ylabel('Amount ($)')
        ax2.set_title('Monthly Financial Overview')
        ax2.set_xticks(x)
        ax2.set_xticklabels([str(period) for period in monthly.index])
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        st.pyplot(fig2)

except FileNotFoundError:
    st.error("❌ No transaction data found! Please upload a transactions.csv file.")
except Exception as e:
    st.error(f"❌ Error loading data: {str(e)}")
    st.exception(e)

# Footer
st.divider()
st.caption("Built with ❤️ using Python, Pandas, and Streamlit")import streamlit as st
import pandas as pd
from datetime import datetime

# Import your modules
from load_data import load_transactions, filter_by_month, get_date_range
from analyze import calculate_summary, spending_by_category, monthly_comparison
from budgets import check_budget, monthly_budget_report, MONTHLY_BUDGETS
from goals import track_all_goals, FINANCIAL_GOALS
from insights import generate_comprehensive_report
import visualize


def check_password():
    """Returns `True` if the user had the correct password."""
    
    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # don't store password
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # First run, show input for password
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        return False
    elif not st.session_state["password_correct"]:
        # Password incorrect, show input + error
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Password incorrect")
        return False
    else:
        # Password correct
        return True

# Add this right after check_password function
if not check_password():
    st.stop()

# Page configuration
st.set_page_config(
    page_title="Budget Analyzer",
    page_icon="💰",
    layout="wide"
)

# Title and description
st.title("💰 Budget Analyzer Dashboard")
st.markdown("**Your Personal Finance Intelligence System**")
st.divider()

# Load data
@st.cache_data
def load_data():
    """Load transaction data with caching"""
    return load_transactions()

try:
    df = load_data()
    
    # Sidebar filters
    st.sidebar.header("📅 Filters")
    
    # Date range selector
    min_date, max_date = get_date_range(df)
    
    # Month selector
    available_months = df['date'].dt.to_period('M').unique()
    month_options = [f"{m}" for m in sorted(available_months)]
    
    selected_month = st.sidebar.selectbox(
        "Select Month",
        options=month_options,
        index=len(month_options)-1  # Default to most recent
    )
    
    # Parse selected month
    year, month = map(int, selected_month.split('-'))
    month_df = filter_by_month(df, year, month)
    
    # Sidebar summary
    st.sidebar.divider()
    st.sidebar.header("📊 Quick Stats")
    summary = calculate_summary(month_df)
    st.sidebar.metric("💵 Income", f"${summary['total_income']:,.2f}")
    st.sidebar.metric("💸 Expenses", f"${summary['total_expenses']:,.2f}")
    st.sidebar.metric("💰 Net Savings", f"${summary['net_cash_flow']:,.2f}")
    st.sidebar.metric("📈 Savings Rate", f"{summary['savings_rate']:.1f}%")
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "💳 Budget Tracking", 
        "🎯 Goals", 
        "💡 Insights",
        "📈 Charts"
    ])
    
    # TAB 1: Overview
    with tab1:
        st.header(f"Financial Overview - {selected_month}")
        
        # Top metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Income",
                f"${summary['total_income']:,.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Total Expenses",
                f"${summary['total_expenses']:,.2f}",
                delta=None
            )
        
        with col3:
            st.metric(
                "Investments",
                f"${summary['total_invested']:,.2f}",
                delta=None
            )
        
        with col4:
            st.metric(
                "Net Cash Flow",
                f"${summary['net_cash_flow']:,.2f}",
                delta="Positive" if summary['net_cash_flow'] > 0 else "Negative"
            )
        
        st.divider()
        
        # Spending breakdown
        st.subheader("💸 Spending by Category")
        spending = spending_by_category(month_df, include_investments=False)
        
        # Create a nice dataframe
        spending_df = pd.DataFrame({
            'Category': spending.index,
            'Amount': [f"${amt:,.2f}" for amt in spending.values],
            'Percentage': [f"{amt/spending.sum()*100:.1f}%" for amt in spending.values]
        })
        
        st.dataframe(spending_df, width='stretch', hide_index=True)
        
        st.divider()
        
        # Recent transactions
        st.subheader("📝 Recent Transactions")
        recent = month_df.sort_values('date', ascending=False).head(10)
        
        display_df = recent[['date', 'description', 'amount', 'category']].copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(display_df, width='stretch', hide_index=True)
    
    # TAB 2: Budget Tracking
    with tab2:
        st.header(f"💳 Budget Performance - {selected_month}")
        
        budget_df = check_budget(month_df, MONTHLY_BUDGETS)
        
        # Budget status
        for _, row in budget_df.iterrows():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.subheader(row['category'])
                progress = min(row['utilization'] / 100, 1.0)
                st.progress(progress)
                st.caption(
                    f"${row['actual']:,.2f} / ${row['budget']:,.2f} "
                    f"({row['utilization']:.1f}%)"
                )
            
            with col2:
                if row['difference'] >= 0:
                    st.success(f"✅ ${row['difference']:,.2f} left")
                else:
                    st.error(f"⚠️ ${abs(row['difference']):,.2f} over")
        
        st.divider()
        
        # Overall budget health
        total_budget = budget_df['budget'].sum()
        total_actual = budget_df['actual'].sum()
        overall_util = (total_actual / total_budget * 100) if total_budget > 0 else 0
        
        st.subheader("Overall Budget Health")
        st.progress(min(overall_util / 100, 1.0))
        st.caption(f"${total_actual:,.2f} / ${total_budget:,.2f} ({overall_util:.1f}%)")
        
        if overall_util < 80:
            st.success("🎉 Great job staying under budget!")
        elif overall_util < 100:
            st.warning("⚡ Getting close to budget limits!")
        else:
            st.error("⚠️ Over budget this month!")
    
    # TAB 3: Goals
    with tab3:
        st.header("🎯 Financial Goals Progress")
        
        goals_progress = track_all_goals(df, FINANCIAL_GOALS)
        
        for goal in goals_progress:
            st.subheader(goal['goal_name'])
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                progress = min(goal['progress_pct'] / 100, 1.0)
                st.progress(progress)
                st.caption(
                    f"${goal['current']:,.2f} / ${goal['target']:,.2f} "
                    f"({goal['progress_pct']:.1f}%)"
                )
            
            with col2:
                if goal['on_track']:
                    st.success("✅ On Track")
                else:
                    st.error("⚠️ Behind")
            
            # Goal details
            with st.expander("📊 Goal Details"):
                st.write(f"**Remaining:** ${goal['remaining']:,.2f}")
                st.write(f"**Deadline:** {goal['deadline'].strftime('%Y-%m-%d')}")
                if goal['estimated_completion']:
                    st.write(f"**Estimated Completion:** {goal['estimated_completion'].strftime('%Y-%m-%d')}")
            
            st.divider()
    
    # TAB 4: Insights
    with tab4:
        st.header("💡 Financial Insights & Recommendations")
        
        # Generate insights
        insights_report = generate_comprehensive_report(df, year, month)
        
        # Display as formatted text
        st.text(insights_report)
    
    # TAB 5: Charts
    with tab5:
        st.header("📈 Visual Analytics")
        
        # Import matplotlib
        import matplotlib.pyplot as plt
        import matplotlib.patheffects as path_effects
        
        # Spending pie chart
        st.subheader("💸 Spending Breakdown")
        
        fig1, ax1 = plt.subplots(figsize=(10, 6))
        spending = spending_by_category(month_df, include_investments=False)
        
        colors = plt.cm.Set3(range(len(spending)))
        
        # Create pie chart WITHOUT category labels on the slices
        wedges, texts, autotexts = ax1.pie(
            spending.values,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            pctdistance=0.85
        )
        
        # Style the percentage text and manually adjust small slices
        for i, autotext in enumerate(autotexts):
            autotext.set_color('black')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)
            autotext.set_path_effects([
                path_effects.withStroke(linewidth=3, foreground='white')
            ])
            
            # Get percentage value
            pct_value = spending.values[i] / spending.sum() * 100
            
            # Manually adjust position for very small percentages
            if pct_value < 4:  # For small slices
                current_pos = autotext.get_position()
                # Last item (Transportation) - move down
                if i == len(autotexts) - 1:
                    autotext.set_position((current_pos[0], current_pos[1] - 0.15))
                # Second to last (Shopping) - move up  
                elif i == len(autotexts) - 2:
                    autotext.set_position((current_pos[0], current_pos[1] + 0.15))
        
        # Add legend with all category details
        total = spending.sum()
        legend_labels = [
            f'{cat}: ${amt:,.2f} ({amt/total*100:.1f}%)' 
            for cat, amt in spending.items()
        ]
        
        ax1.legend(
            legend_labels,
            title="Categories",
            loc="center left",
            bbox_to_anchor=(1.1, 0.5),
            fontsize=10
        )
        
        ax1.set_title(f'Spending Breakdown - {selected_month}', 
                      fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig1)
        
        st.divider()
        
        # Monthly comparison bar chart
        st.subheader("📊 Monthly Comparison")
        
        monthly = monthly_comparison(df)
        
        fig2, ax2 = plt.subplots(figsize=(12, 6))
        
        x = range(len(monthly))
        width = 0.25
        
        ax2.bar([i - width for i in x], monthly['income'], width, 
                label='Income', color='#2ecc71', alpha=0.8)
        ax2.bar([i for i in x], monthly['expenses'], width, 
                label='Expenses', color='#e74c3c', alpha=0.8)
        ax2.bar([i + width for i in x], monthly['investments'], width, 
                label='Investments', color='#3498db', alpha=0.8)
        
        ax2.set_xlabel('Month')
        ax2.set_ylabel('Amount ($)')
        ax2.set_title('Monthly Financial Overview')
        ax2.set_xticks(x)
        ax2.set_xticklabels([str(period) for period in monthly.index])
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        st.pyplot(fig2)

except FileNotFoundError:
    st.error("❌ No transaction data found! Please upload a transactions.csv file.")
except Exception as e:
    st.error(f"❌ Error loading data: {str(e)}")
    st.exception(e)

# Footer
st.divider()
st.caption("Built with ❤️ using Python, Pandas, and Streamlit")

