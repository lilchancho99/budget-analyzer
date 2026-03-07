import streamlit as st
import pandas as pd
from datetime import datetime

from load_data import load_transactions, filter_by_month, get_date_range
from analyze import calculate_summary, spending_by_category, monthly_comparison
from budgets import check_budget, monthly_budget_report, MONTHLY_BUDGETS
from goals import track_all_goals, FINANCIAL_GOALS
from insights import generate_comprehensive_report
import visualize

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
        st.text_input("👤 Username", on_change=credentials_entered, key="username")
        st.text_input("🔒 Password", type="password", on_change=credentials_entered, key="password")
        st.info("Please enter your credentials to access the dashboard.")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("👤 Username", on_change=credentials_entered, key="username")
        st.text_input("🔒 Password", type="password", on_change=credentials_entered, key="password")
        st.error("😕 Incorrect username or password. Please try again.")
        return False
    else:
        return True

if not check_password():
    st.stop()

st.set_page_config(
    page_title="Budget Analyzer",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Budget Analyzer Dashboard")
st.markdown("**Your Personal Finance Intelligence System**")
st.divider()

@st.cache_data
def load_data():
    """Load transaction data with caching"""
    return load_transactions()

try:
    df = load_data()
    
    st.sidebar.header("📅 Filters")
    
    min_date, max_date = get_date_range(df)
    
    available_months = df['date'].dt.to_period('M').unique()
    month_options = [f"{m}" for m in sorted(available_months)]
    
    selected_month = st.sidebar.selectbox(
        "Select Month",
        options=month_options,
        index=len(month_options)-1
    )
    
    year, month = map(int, selected_month.split('-'))
    month_df = filter_by_month(df, year, month)
    
    st.sidebar.divider()
    st.sidebar.header("📊 Quick Stats")
    summary = calculate_summary(month_df)
    st.sidebar.metric("💵 Income", f"${summary['total_income']:,.2f}")
    st.sidebar.metric("💸 Expenses", f"${summary['total_expenses']:,.2f}")
    st.sidebar.metric("💰 Net Savings", f"${summary['net_cash_flow']:,.2f}")
    st.sidebar.metric("📈 Savings Rate", f"{summary['savings_rate']:.1f}%")
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Overview", 
        "💳 Budget Tracking", 
        "🎯 Goals", 
        "💡 Insights",
        "📈 Charts",
        "➕ Add Transaction"
    ])
    
    with tab1:
        st.header(f"Financial Overview - {selected_month}")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Income", f"${summary['total_income']:,.2f}", delta=None)
        
        with col2:
            st.metric("Total Expenses", f"${summary['total_expenses']:,.2f}", delta=None)
        
        with col3:
            st.metric("Investments", f"${summary['total_invested']:,.2f}", delta=None)
        
        with col4:
            st.metric("Net Cash Flow", f"${summary['net_cash_flow']:,.2f}", 
                     delta="Positive" if summary['net_cash_flow'] > 0 else "Negative")
        
        st.divider()
        
        st.subheader("💸 Spending by Category")
        spending = spending_by_category(month_df, include_investments=False)
        
        spending_df = pd.DataFrame({
            'Category': spending.index,
            'Amount': [f"${amt:,.2f}" for amt in spending.values],
            'Percentage': [f"{amt/spending.sum()*100:.1f}%" for amt in spending.values]
        })
        
        st.dataframe(spending_df, width='stretch', hide_index=True)
        
        st.divider()
        
        st.subheader("📝 Recent Transactions")
        recent = month_df.sort_values('date', ascending=False).head(10)
        
        display_df = recent[['date', 'description', 'amount', 'category']].copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(display_df, width='stretch', hide_index=True)
    
    with tab2:
        st.header(f"💳 Budget Performance - {selected_month}")
        
        budget_df = check_budget(month_df, MONTHLY_BUDGETS)
        
        for _, row in budget_df.iterrows():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.subheader(row['category'])
                progress = min(row['utilization'] / 100, 1.0)
                st.progress(progress)
                st.caption(f"${row['actual']:,.2f} / ${row['budget']:,.2f} ({row['utilization']:.1f}%)")
            
            with col2:
                if row['difference'] >= 0:
                    st.success(f"✅ ${row['difference']:,.2f} left")
                else:
                    st.error(f"⚠️ ${abs(row['difference']):,.2f} over")
        
        st.divider()
        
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
    
    with tab3:
        st.header("🎯 Financial Goals Progress")
        
        goals_progress = track_all_goals(df, FINANCIAL_GOALS)
        
        for goal in goals_progress:
            st.subheader(goal['goal_name'])
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                progress = min(goal['progress_pct'] / 100, 1.0)
                st.progress(progress)
                st.caption(f"${goal['current']:,.2f} / ${goal['target']:,.2f} ({goal['progress_pct']:.1f}%)")
            
            with col2:
                if goal['on_track']:
                    st.success("✅ On Track")
                else:
                    st.error("⚠️ Behind")
            
            with st.expander("📊 Goal Details"):
                st.write(f"**Remaining:** ${goal['remaining']:,.2f}")
                st.write(f"**Deadline:** {goal['deadline'].strftime('%Y-%m-%d')}")
                if goal['estimated_completion']:
                    st.write(f"**Estimated Completion:** {goal['estimated_completion'].strftime('%Y-%m-%d')}")
            
            st.divider()
    
    with tab4:
        st.header("💡 Financial Insights & Recommendations")
        
        insights_report = generate_comprehensive_report(df, year, month)
        
        st.text(insights_report)
    
    with tab5:
        st.header("📈 Visual Analytics")
        
        import matplotlib.pyplot as plt
        import matplotlib.patheffects as path_effects
        
        st.subheader("💸 Spending Breakdown")
        
        fig1, ax1 = plt.subplots(figsize=(10, 6))
        spending = spending_by_category(month_df, include_investments=False)
        
        colors = plt.cm.Set3(range(len(spending)))
        
        wedges, texts, autotexts = ax1.pie(
            spending.values,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            pctdistance=0.85
        )
        
        for i, autotext in enumerate(autotexts):
            autotext.set_color('black')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)
            autotext.set_path_effects([
                path_effects.withStroke(linewidth=3, foreground='white')
            ])
            
            pct_value = spending.values[i] / spending.sum() * 100
            
            if pct_value < 4:
                current_pos = autotext.get_position()
                if i == len(autotexts) - 1:
                    autotext.set_position((current_pos[0], current_pos[1] - 0.15))
                elif i == len(autotexts) - 2:
                    autotext.set_position((current_pos[0], current_pos[1] + 0.15))
        
        total = spending.sum()
        legend_labels = [f'{cat}: ${amt:,.2f} ({amt/total*100:.1f}%)' for cat, amt in spending.items()]
        
        ax1.legend(legend_labels, title="Categories", loc="center left", bbox_to_anchor=(1.1, 0.5), fontsize=10)
        
        ax1.set_title(f'Spending Breakdown - {selected_month}', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig1)
        
        st.divider()
        
        st.subheader("📊 Monthly Comparison")
        
        monthly = monthly_comparison(df)
        
        fig2, ax2 = plt.subplots(figsize=(12, 6))
        
        x = range(len(monthly))
        width = 0.25
        
        ax2.bar([i - width for i in x], monthly['income'], width, label='Income', color='#2ecc71', alpha=0.8)
        ax2.bar([i for i in x], monthly['expenses'], width, label='Expenses', color='#e74c3c', alpha=0.8)
        ax2.bar([i + width for i in x], monthly['investments'], width, label='Investments', color='#3498db', alpha=0.8)
        
        ax2.set_xlabel('Month')
        ax2.set_ylabel('Amount ($)')
        ax2.set_title('Monthly Financial Overview')
        ax2.set_xticks(x)
        ax2.set_xticklabels([str(period) for period in monthly.index])
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        st.pyplot(fig2)
# TAB 6: Add Transaction
    with tab6:
        st.header("➕ Add New Transaction")
        
        st.markdown("Use this form to manually add transactions to your budget.")
        
        with st.form("add_transaction_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Date input
                transaction_date = st.date_input(
                    "Date",
                    value=pd.Timestamp.now(),
                    help="When did this transaction occur?"
                )
                
                # Description input
                description = st.text_input(
                    "Description",
                    placeholder="e.g., Grocery Store, Coffee Shop",
                    help="What was this transaction for?"
                )
                
                # Amount input
                amount = st.number_input(
                    "Amount ($)",
                    min_value=0.01,
                    step=0.01,
                    help="How much? (Enter positive number, we'll handle the sign)"
                )
            
            with col2:
                # Type selector
                transaction_type = st.selectbox(
                    "Transaction Type",
                    options=["expense", "income", "investment"],
                    help="Is this money in or out?"
                )
                
                # Category based on type
                if transaction_type == "income":
                    category_options = ["Income", "Bonus", "Freelance", "Other Income"]
                    default_category = "Income"
                elif transaction_type == "investment":
                    category_options = ["Investment", "Emergency Fund", "Travel Fund", "Roth IRA", "401k"]
                    default_category = "Investment"
                else:  # expense
                    category_options = [
                        "Groceries", "Dining", "Shopping", "Transportation",
                        "Housing", "Utilities", "Entertainment", "Healthcare",
                        "Education", "Personal Care", "Other"
                    ]
                    default_category = "Other"
                
                category = st.selectbox(
                    "Category",
                    options=category_options,
                    index=category_options.index(default_category) if default_category in category_options else 0
                )
            
            # Submit button
            submitted = st.form_submit_button("💾 Add Transaction", use_container_width=True)
            
            if submitted:
                # Validate inputs
                if not description:
                    st.error("❌ Please enter a description")
                elif amount <= 0:
                    st.error("❌ Amount must be greater than 0")
                else:
                    # Adjust amount based on type (expenses and investments are negative)
                    if transaction_type in ["expense", "investment"]:
                        final_amount = -abs(amount)
                    else:
                        final_amount = abs(amount)
                    
                    # Import the add_transaction function
                    from load_data import add_transaction
                    
                    # Add transaction
                    success = add_transaction(
                        date=transaction_date,
                        description=description,
                        amount=final_amount,
                        category=category,
                        transaction_type=transaction_type
                    )
                    
                    if success:
                        st.success(f"✅ Transaction added successfully!")
                        st.balloons()
                        
                        # Show what was added
                        st.info(f"""
                        **Added:**
                        - Date: {transaction_date}
                        - Description: {description}
                        - Amount: ${abs(final_amount):,.2f}
                        - Category: {category}
                        - Type: {transaction_type.title()}
                        """)
                        
                        # Clear cache to show new data
                        st.cache_data.clear()
                        
                        st.warning("💡 Tip: Refresh the page to see updated charts and totals!")
                    else:
                        st.error("❌ Failed to add transaction. Please try again.")
        
        # Show recent transactions
        st.divider()
        st.subheader("📝 Recent Transactions (Last 10)")
        recent = df.sort_values('date', ascending=False).head(10)
        display_df = recent[['date', 'description', 'amount', 'category', 'type']].copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(display_df, width='stretch', hide_index=True)
        
except FileNotFoundError:
    st.error("❌ No transaction data found! Please upload a transactions.csv file.")
except Exception as e:
    st.error(f"❌ Error loading data: {str(e)}")
    st.exception(e)

st.divider()
st.caption("Built with ❤️ using Python, Pandas, and Streamlit")


