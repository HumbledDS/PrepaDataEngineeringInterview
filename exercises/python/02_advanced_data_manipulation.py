"""
Advanced Data Manipulation Exercises
====================================

This file contains exercises for advanced data manipulation techniques
commonly used in data engineering scenarios.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample data for exercises
def create_sample_data():
    """Create sample data for exercises"""
    
    # Customer transactions data
    np.random.seed(42)
    n_customers = 1000
    n_transactions = 5000
    
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'customer_name': [f'Customer_{i}' for i in range(1, n_customers + 1)],
        'customer_type': np.random.choice(['Premium', 'Standard', 'Basic'], n_customers),
        'registration_date': pd.date_range('2020-01-01', periods=n_customers, freq='D'),
        'country': np.random.choice(['US', 'UK', 'DE', 'FR', 'CA'], n_customers),
        'segment': np.random.choice(['Enterprise', 'SMB', 'Startup'], n_customers)
    })
    
    transactions = pd.DataFrame({
        'transaction_id': range(1, n_transactions + 1),
        'customer_id': np.random.randint(1, n_customers + 1, n_transactions),
        'transaction_date': pd.date_range('2023-01-01', periods=n_transactions, freq='H'),
        'amount': np.random.exponential(100, n_transactions),
        'currency': np.random.choice(['USD', 'EUR', 'GBP'], n_transactions),
        'category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Services'], n_transactions),
        'payment_method': np.random.choice(['Credit Card', 'Debit Card', 'PayPal'], n_transactions),
        'status': np.random.choice(['Completed', 'Pending', 'Failed'], n_transactions, p=[0.85, 0.10, 0.05])
    })
    
    # Product catalog
    products = pd.DataFrame({
        'product_id': range(1, 101),
        'product_name': [f'Product_{i}' for i in range(1, 101)],
        'category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Services'], 100),
        'price': np.random.uniform(10, 1000, 100),
        'supplier_id': np.random.randint(1, 21, 100),
        'in_stock': np.random.choice([True, False], 100, p=[0.8, 0.2])
    })
    
    return customers, transactions, products

# Exercise 1: Advanced Data Aggregation and Pivoting
def exercise_1_advanced_aggregation():
    """
    Exercise 1: Advanced Data Aggregation and Pivoting
    
    Create a comprehensive customer analytics dashboard with:
    1. Monthly revenue by customer type and country
    2. Customer lifetime value calculation
    3. Transaction frequency analysis
    4. Cross-tabulation of payment methods vs categories
    """
    
    customers, transactions, products = create_sample_data()
    
    # Merge data
    merged_data = transactions.merge(customers, on='customer_id', how='left')
    
    # 1. Monthly revenue by customer type and country
    monthly_revenue = merged_data.groupby([
        merged_data['transaction_date'].dt.to_period('M'),
        'customer_type',
        'country'
    ])['amount'].agg(['sum', 'count', 'mean']).round(2)
    
    # 2. Customer lifetime value
    customer_ltv = merged_data.groupby('customer_id').agg({
        'amount': ['sum', 'count', 'mean'],
        'transaction_date': ['min', 'max']
    }).round(2)
    
    customer_ltv.columns = ['total_amount', 'transaction_count', 'avg_amount', 'first_purchase', 'last_purchase']
    customer_ltv['ltv_score'] = (customer_ltv['total_amount'] * customer_ltv['transaction_count']).round(2)
    
    # 3. Transaction frequency analysis
    transaction_frequency = merged_data.groupby('customer_id').agg({
        'transaction_date': lambda x: (x.max() - x.min()).days,
        'amount': 'count'
    }).rename(columns={'transaction_date': 'days_active', 'amount': 'transaction_count'})
    
    transaction_frequency['avg_days_between'] = (
        transaction_frequency['days_active'] / transaction_frequency['transaction_count']
    ).round(2)
    
    # 4. Cross-tabulation
    payment_category_crosstab = pd.crosstab(
        merged_data['payment_method'],
        merged_data['category'],
        values=merged_data['amount'],
        aggfunc='sum'
    ).round(2)
    
    return {
        'monthly_revenue': monthly_revenue,
        'customer_ltv': customer_ltv,
        'transaction_frequency': transaction_frequency,
        'payment_category_crosstab': payment_category_crosstab
    }

# Exercise 2: Data Quality and Validation Pipeline
def exercise_2_data_quality_pipeline():
    """
    Exercise 2: Data Quality and Validation Pipeline
    
    Build a comprehensive data quality pipeline that:
    1. Detects and handles missing values
    2. Validates data types and ranges
    3. Identifies outliers using multiple methods
    4. Generates data quality reports
    5. Implements data cleaning strategies
    """
    
    customers, transactions, products = create_sample_data()
    
    # Introduce some data quality issues
    transactions_with_issues = transactions.copy()
    
    # Add missing values
    transactions_with_issues.loc[transactions_with_issues.sample(frac=0.05).index, 'amount'] = np.nan
    transactions_with_issues.loc[transactions_with_issues.sample(frac=0.03).index, 'customer_id'] = np.nan
    
    # Add invalid data
    transactions_with_issues.loc[transactions_with_issues.sample(frac=0.02).index, 'amount'] = -100
    transactions_with_issues.loc[transactions_with_issues.sample(frac=0.01).index, 'amount'] = 999999
    
    # Add duplicate transactions
    duplicate_rows = transactions_with_issues.sample(frac=0.03)
    transactions_with_issues = pd.concat([transactions_with_issues, duplicate_rows])
    
    def validate_data_quality(df):
        """Comprehensive data quality validation"""
        
        quality_report = {
            'total_rows': len(df),
            'missing_values': df.isnull().sum().to_dict(),
            'duplicate_rows': df.duplicated().sum(),
            'data_types': df.dtypes.to_dict(),
            'outliers': {},
            'validation_errors': []
        }
        
        # Check for missing values
        missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
        quality_report['missing_percentage'] = missing_pct.to_dict()
        
        # Validate numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col in df.columns:
                # Range validation
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                quality_report['outliers'][col] = len(outliers)
                
                # Negative values check for amounts
                if col == 'amount':
                    negative_count = (df[col] < 0).sum()
                    if negative_count > 0:
                        quality_report['validation_errors'].append(f"Negative values in {col}: {negative_count}")
        
        # Validate categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if col in df.columns:
                unique_values = df[col].nunique()
                quality_report['unique_values'] = quality_report.get('unique_values', {})
                quality_report['unique_values'][col] = unique_values
                
                # Check for unexpected values
                if col == 'status':
                    expected_statuses = ['Completed', 'Pending', 'Failed']
                    unexpected = df[~df[col].isin(expected_statuses)]
                    if len(unexpected) > 0:
                        quality_report['validation_errors'].append(f"Unexpected status values: {unexpected[col].unique()}")
        
        return quality_report
    
    def clean_data(df, quality_report):
        """Clean data based on quality report"""
        
        cleaned_df = df.copy()
        
        # Remove duplicates
        if quality_report['duplicate_rows'] > 0:
            cleaned_df = cleaned_df.drop_duplicates()
            logger.info(f"Removed {quality_report['duplicate_rows']} duplicate rows")
        
        # Handle missing values
        for col, missing_count in quality_report['missing_values'].items():
            if missing_count > 0:
                if col == 'amount':
                    # Fill with median for amounts
                    median_val = cleaned_df[col].median()
                    cleaned_df[col].fillna(median_val, inplace=True)
                    logger.info(f"Filled {missing_count} missing values in {col} with median: {median_val}")
                elif col == 'customer_id':
                    # Remove rows with missing customer_id
                    cleaned_df = cleaned_df.dropna(subset=[col])
                    logger.info(f"Removed {missing_count} rows with missing {col}")
        
        # Handle outliers
        for col in quality_report['outliers']:
            if col == 'amount':
                q1 = cleaned_df[col].quantile(0.25)
                q3 = cleaned_df[col].quantile(0.75)
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                # Cap outliers instead of removing
                cleaned_df.loc[cleaned_df[col] < lower_bound, col] = lower_bound
                cleaned_df.loc[cleaned_df[col] > upper_bound, col] = upper_bound
                
                logger.info(f"Capped outliers in {col} to range [{lower_bound:.2f}, {upper_bound:.2f}]")
        
        # Fix negative amounts
        if 'amount' in cleaned_df.columns:
            negative_mask = cleaned_df['amount'] < 0
            if negative_mask.any():
                cleaned_df.loc[negative_mask, 'amount'] = cleaned_df.loc[negative_mask, 'amount'].abs()
                logger.info(f"Fixed {negative_mask.sum()} negative amounts")
        
        return cleaned_df
    
    # Run the pipeline
    quality_report = validate_data_quality(transactions_with_issues)
    cleaned_data = clean_data(transactions_with_issues, quality_report)
    
    return {
        'original_data': transactions_with_issues,
        'quality_report': quality_report,
        'cleaned_data': cleaned_data,
        'cleaning_summary': {
            'rows_removed': len(transactions_with_issues) - len(cleaned_data),
            'quality_score': (1 - quality_report['duplicate_rows'] / quality_report['total_rows']) * 100
        }
    }

# Exercise 3: Time Series Analysis and Forecasting
def exercise_3_time_series_analysis():
    """
    Exercise 3: Time Series Analysis and Forecasting
    
    Perform comprehensive time series analysis:
    1. Time-based aggregations and trends
    2. Seasonal patterns detection
    3. Rolling statistics and moving averages
    4. Simple forecasting models
    5. Anomaly detection in time series
    """
    
    customers, transactions, products = create_sample_data()
    
    # Prepare time series data
    daily_revenue = transactions.groupby(transactions['transaction_date'].dt.date)['amount'].sum()
    daily_revenue.index = pd.to_datetime(daily_revenue.index)
    daily_revenue = daily_revenue.sort_index()
    
    # 1. Time-based aggregations
    time_aggregations = {
        'daily': daily_revenue,
        'weekly': daily_revenue.resample('W').sum(),
        'monthly': daily_revenue.resample('M').sum(),
        'quarterly': daily_revenue.resample('Q').sum()
    }
    
    # 2. Rolling statistics
    rolling_stats = pd.DataFrame({
        'revenue': daily_revenue,
        'rolling_7d_mean': daily_revenue.rolling(window=7).mean(),
        'rolling_7d_std': daily_revenue.rolling(window=7).std(),
        'rolling_30d_mean': daily_revenue.rolling(window=30).mean(),
        'rolling_30d_std': daily_revenue.rolling(window=30).std()
    })
    
    # 3. Moving averages
    moving_averages = pd.DataFrame({
        'revenue': daily_revenue,
        'sma_7': daily_revenue.rolling(window=7).mean(),
        'sma_14': daily_revenue.rolling(window=14).mean(),
        'sma_30': daily_revenue.rolling(window=30).mean(),
        'ema_7': daily_revenue.ewm(span=7).mean(),
        'ema_14': daily_revenue.ewm(span=14).mean()
    })
    
    # 4. Trend analysis
    def calculate_trend(series, window=30):
        """Calculate trend using linear regression on rolling windows"""
        trends = []
        for i in range(window, len(series)):
            y = series.iloc[i-window:i].values
            x = np.arange(len(y))
            slope = np.polyfit(x, y, 1)[0]
            trends.append(slope)
        
        # Pad with NaN for the first window elements
        padded_trends = [np.nan] * window + trends
        return pd.Series(padded_trends, index=series.index)
    
    daily_revenue_trend = calculate_trend(daily_revenue, window=30)
    
    # 5. Anomaly detection using Z-score
    def detect_anomalies(series, threshold=3):
        """Detect anomalies using Z-score method"""
        z_scores = np.abs((series - series.mean()) / series.std())
        anomalies = z_scores > threshold
        return anomalies
    
    anomalies = detect_anomalies(daily_revenue, threshold=2.5)
    anomaly_dates = daily_revenue[anomalies].index
    
    # 6. Seasonal decomposition (simplified)
    def simple_seasonal_decomposition(series, period=7):
        """Simple seasonal decomposition using moving averages"""
        # Trend
        trend = series.rolling(window=period).mean()
        
        # Detrended series
        detrended = series - trend
        
        # Seasonal pattern (simplified)
        seasonal = detrended.groupby(detrended.index.dayofweek).mean()
        
        # Residuals
        residuals = detrended - seasonal.reindex(detrended.index, method='ffill')
        
        return pd.DataFrame({
            'original': series,
            'trend': trend,
            'seasonal': seasonal.reindex(series.index, method='ffill'),
            'residuals': residuals
        })
    
    seasonal_decomposition = simple_seasonal_decomposition(daily_revenue, period=7)
    
    return {
        'time_aggregations': time_aggregations,
        'rolling_stats': rolling_stats,
        'moving_averages': moving_averages,
        'trend_analysis': daily_revenue_trend,
        'anomalies': {
            'anomaly_dates': anomaly_dates,
            'anomaly_count': len(anomaly_dates),
            'anomaly_percentage': (len(anomaly_dates) / len(daily_revenue)) * 100
        },
        'seasonal_decomposition': seasonal_decomposition
    }

# Exercise 4: Data Transformation and Feature Engineering
def exercise_4_feature_engineering():
    """
    Exercise 4: Data Transformation and Feature Engineering
    
    Create advanced features for machine learning:
    1. Customer behavior features
    2. Transaction pattern features
    3. Temporal features
    4. Aggregated features
    5. Interaction features
    """
    
    customers, transactions, products = create_sample_data()
    
    # Merge data
    merged_data = transactions.merge(customers, on='customer_id', how='left')
    
    def create_customer_features(df):
        """Create customer behavior features"""
        
        customer_features = df.groupby('customer_id').agg({
            'transaction_id': 'count',
            'amount': ['sum', 'mean', 'std', 'min', 'max'],
            'transaction_date': ['min', 'max'],
            'category': lambda x: x.nunique(),
            'payment_method': lambda x: x.nunique(),
            'status': lambda x: (x == 'Completed').sum()
        }).round(2)
        
        # Flatten column names
        customer_features.columns = [
            'transaction_count', 'total_amount', 'avg_amount', 'std_amount',
            'min_amount', 'max_amount', 'first_purchase', 'last_purchase',
            'unique_categories', 'unique_payment_methods', 'completed_transactions'
        ]
        
        # Calculate additional features
        customer_features['customer_lifetime_days'] = (
            customer_features['last_purchase'] - customer_features['first_purchase']
        ).dt.days
        
        customer_features['avg_transaction_frequency'] = (
            customer_features['customer_lifetime_days'] / customer_features['transaction_count']
        ).round(2)
        
        customer_features['completion_rate'] = (
            customer_features['completed_transactions'] / customer_features['transaction_count']
        ).round(3)
        
        customer_features['amount_volatility'] = (
            customer_features['std_amount'] / customer_features['avg_amount']
        ).round(3)
        
        return customer_features
    
    def create_temporal_features(df):
        """Create temporal features"""
        
        temporal_features = df.copy()
        
        # Basic temporal features
        temporal_features['hour'] = temporal_features['transaction_date'].dt.hour
        temporal_features['day_of_week'] = temporal_features['transaction_date'].dt.dayofweek
        temporal_features['day_of_month'] = temporal_features['transaction_date'].dt.day
        temporal_features['month'] = temporal_features['transaction_date'].dt.month
        temporal_features['quarter'] = temporal_features['transaction_date'].dt.quarter
        temporal_features['is_weekend'] = temporal_features['day_of_week'].isin([5, 6])
        temporal_features['is_month_start'] = temporal_features['day_of_month'].isin([1, 2, 3])
        temporal_features['is_month_end'] = temporal_features['day_of_month'].isin([28, 29, 30, 31])
        
        # Time-based categories
        temporal_features['time_of_day'] = pd.cut(
            temporal_features['hour'],
            bins=[0, 6, 12, 18, 24],
            labels=['Night', 'Morning', 'Afternoon', 'Evening']
        )
        
        # Seasonal features
        temporal_features['season'] = pd.cut(
            temporal_features['month'],
            bins=[0, 3, 6, 9, 12],
            labels=['Winter', 'Spring', 'Summer', 'Fall']
        )
        
        return temporal_features
    
    def create_interaction_features(df):
        """Create interaction features between different variables"""
        
        interaction_features = df.copy()
        
        # Category-Payment method interaction
        interaction_features['category_payment_interaction'] = (
            interaction_features['category'] + '_' + interaction_features['payment_method']
        )
        
        # Customer type - Category interaction
        interaction_features['customer_category_interaction'] = (
            interaction_features['customer_type'] + '_' + interaction_features['category']
        )
        
        # Amount-based interactions
        interaction_features['amount_category_ratio'] = (
            interaction_features['amount'] / interaction_features.groupby('category')['amount'].transform('mean')
        ).round(3)
        
        # Time-amount interaction
        interaction_features['hour_amount_interaction'] = (
            interaction_features['hour'] * interaction_features['amount']
        )
        
        return interaction_features
    
    def create_aggregated_features(df):
        """Create aggregated features at different levels"""
        
        # Category-level aggregations
        category_stats = df.groupby('category').agg({
            'amount': ['mean', 'std', 'count'],
            'customer_id': 'nunique'
        }).round(2)
        
        category_stats.columns = ['avg_amount', 'std_amount', 'transaction_count', 'unique_customers']
        
        # Payment method aggregations
        payment_stats = df.groupby('payment_method').agg({
            'amount': ['mean', 'std', 'count'],
            'status': lambda x: (x == 'Completed').sum()
        }).round(2)
        
        payment_stats.columns = ['avg_amount', 'std_amount', 'transaction_count', 'completed_count']
        payment_stats['success_rate'] = (
            payment_stats['completed_count'] / payment_stats['transaction_count']
        ).round(3)
        
        # Customer type aggregations
        customer_type_stats = df.groupby('customer_type').agg({
            'amount': ['mean', 'std', 'count'],
            'customer_id': 'nunique',
            'transaction_date': lambda x: (x.max() - x.min()).days
        }).round(2)
        
        customer_type_stats.columns = ['avg_amount', 'std_amount', 'transaction_count', 'unique_customers', 'date_range']
        
        return {
            'category_stats': category_stats,
            'payment_stats': payment_stats,
            'customer_type_stats': customer_type_stats
        }
    
    # Apply all feature engineering functions
    customer_features = create_customer_features(merged_data)
    temporal_features = create_temporal_features(merged_data)
    interaction_features = create_interaction_features(merged_data)
    aggregated_features = create_aggregated_features(merged_data)
    
    # Combine all features
    final_features = temporal_features.merge(
        customer_features, left_on='customer_id', right_index=True, how='left'
    )
    
    return {
        'customer_features': customer_features,
        'temporal_features': temporal_features,
        'interaction_features': interaction_features,
        'aggregated_features': aggregated_features,
        'final_features': final_features
    }

# Main execution function
def run_all_exercises():
    """Run all exercises and display results"""
    
    logger.info("Starting Advanced Data Manipulation Exercises...")
    
    # Exercise 1: Advanced Aggregation
    logger.info("\n=== Exercise 1: Advanced Data Aggregation ===")
    agg_results = exercise_1_advanced_aggregation()
    logger.info(f"Monthly revenue shape: {agg_results['monthly_revenue'].shape}")
    logger.info(f"Customer LTV shape: {agg_results['customer_ltv'].shape}")
    
    # Exercise 2: Data Quality Pipeline
    logger.info("\n=== Exercise 2: Data Quality Pipeline ===")
    quality_results = exercise_2_data_quality_pipeline()
    logger.info(f"Quality score: {quality_results['cleaning_summary']['quality_score']:.2f}%")
    logger.info(f"Rows removed: {quality_results['cleaning_summary']['rows_removed']}")
    
    # Exercise 3: Time Series Analysis
    logger.info("\n=== Exercise 3: Time Series Analysis ===")
    time_series_results = exercise_3_time_series_analysis()
    logger.info(f"Anomalies detected: {time_series_results['anomalies']['anomaly_count']}")
    logger.info(f"Anomaly percentage: {time_series_results['anomalies']['anomaly_percentage']:.2f}%")
    
    # Exercise 4: Feature Engineering
    logger.info("\n=== Exercise 4: Feature Engineering ===")
    feature_results = exercise_4_feature_engineering()
    logger.info(f"Final features shape: {feature_results['final_features'].shape}")
    
    logger.info("\nAll exercises completed successfully!")
    
    return {
        'aggregation': agg_results,
        'quality': quality_results,
        'time_series': time_series_results,
        'features': feature_results
    }

if __name__ == "__main__":
    # Run all exercises
    results = run_all_exercises()
    
    # Display sample results
    print("\n" + "="*50)
    print("SAMPLE RESULTS")
    print("="*50)
    
    print("\n1. Customer LTV Sample:")
    print(results['features']['customer_features'].head())
    
    print("\n2. Data Quality Summary:")
    print(f"Quality Score: {results['quality']['cleaning_summary']['quality_score']:.2f}%")
    
    print("\n3. Time Series Anomalies:")
    print(f"Detected: {results['time_series']['anomalies']['anomaly_count']} anomalies")
    
    print("\n4. Feature Engineering Results:")
    print(f"Total features created: {results['features']['final_features'].shape[1]}")
