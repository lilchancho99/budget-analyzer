import pandas as pd
from pathlib import Path

def load_transactions(filepath='data/transactions.csv'):
    """
    Load transaction data from a CSV file.
    
    Args:
        filepath: Path to the CSV file (default: data/transactions.csv)
        
    Returns:
        pandas DataFrame with columns: date, description, amount, category
    """
    
    # Check if file exists
    if not Path(filepath).exists():
        raise FileNotFoundError(f"Transaction file not found: {filepath}")
    
    # Load the CSV file
    df = pd.read_csv(filepath)
    
    # Convert date column to datetime format
    # This allows us to do date-based filtering and sorting
    df['date'] = pd.to_datetime(df['date'])
    
    # Sort by date (oldest to newest)
    df = df.sort_values('date').reset_index(drop=True)
    
    # Ensure amount is numeric
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    
    # Remove any rows with missing critical data
    df = df.dropna(subset=['date', 'amount'])
    
    print(f"✅ Loaded {len(df)} transactions from {filepath}")
    
    return df


def get_date_range(df):
    """
    Get the date range of transactions.
    
    Args:
        df: DataFrame with transactions
        
    Returns:
        tuple: (earliest_date, latest_date)
    """
    return df['date'].min(), df['date'].max()


def filter_by_month(df, year, month):
    """
    Filter transactions for a specific month.
    
    Args:
        df: DataFrame with transactions
        year: Year (e.g., 2024)
        month: Month (1-12)
        
    Returns:
        DataFrame with only transactions from that month
    """
    mask = (df['date'].dt.year == year) & (df['date'].dt.month == month)
    return df[mask]


# Test the module when run directly
if __name__ == "__main__":
    # This code only runs when you execute this file directly
    # It won't run when you import this module elsewhere
    
    print("🧪 Testing load_data module...\n")
    
    # Load transactions
    transactions = load_transactions()
    
    # Display basic info
    print("\n📊 Transaction Summary:")
    print(f"Total transactions: {len(transactions)}")
    
    start_date, end_date = get_date_range(transactions)
    print(f"Date range: {start_date.date()} to {end_date.date()}")
    
    # Show first few transactions
    print("\n📝 First 5 transactions:")
    print(transactions.head())
    
    # Test month filtering
    print("\n📅 January 2024 transactions:")
    jan_transactions = filter_by_month(transactions, 2024, 1)
    print(f"Found {len(jan_transactions)} transactions in January 2024")