"""
Python Exercise 1: Data Cleaning Pipeline
Real-world scenarios for data engineering interviews

Difficulty: 🟡 Intermediate
Time Limit: 25 minutes
Interview Context: Data cleaning is fundamental for data engineering roles
"""

# =============================================================================
# BUSINESS SCENARIO
# =============================================================================
"""
You're working as a data engineer at a financial services company (similar to 
your due-diligence automation project). The company receives financial data from 
multiple sources:
- CSV files from banking partners
- API responses from financial data providers
- Excel files from internal analysts
- JSON logs from trading systems

Your task is to build a robust data cleaning pipeline that can handle various 
data quality issues and standardize the data for analysis.
"""

# =============================================================================
# EXERCISE 1: FINANCIAL DATA CLEANING
# =============================================================================
"""
Question: Clean and standardize financial company data from multiple sources.

Requirements:
- Handle missing values appropriately for financial metrics
- Standardize company names and formats
- Create financial health scoring algorithm
- Handle data type conversions and validation
- Implement data quality checks

Expected Output:
- Cleaned DataFrame with standardized formats
- Financial health scores for each company
- Data quality report
- Summary statistics

Hint: Use pandas for data manipulation and numpy for calculations.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import re

def clean_financial_data(df):
    """
    Clean financial data similar to your due-diligence tool
    
    Args:
        df (pd.DataFrame): Raw financial data
        
    Returns:
        pd.DataFrame: Cleaned and standardized data
    """
    # Create a copy to avoid modifying original
    df_clean = df.copy()
    
    # 1. Handle missing values
    # For financial metrics, use median for missing values
    financial_columns = ['revenue', 'total_debt', 'total_equity', 'current_assets', 'current_liabilities']
    for col in financial_columns:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())
    
    # 2. Standardize company names
    if 'company_name' in df_clean.columns:
        df_clean['company_name'] = df_clean['company_name'].str.strip().str.title()
        # Remove common suffixes and standardize
        df_clean['company_name'] = df_clean['company_name'].str.replace(r'\s+(Inc|LLC|Ltd|Corp|Corporation|Company|Co)\.?$', '', regex=True)
    
    # 3. Create financial health score
    if all(col in df_clean.columns for col in ['total_debt', 'total_equity', 'current_assets', 'current_liabilities']):
        # Calculate financial ratios
        df_clean['debt_to_equity'] = df_clean['total_debt'] / df_clean['total_equity']
        df_clean['current_ratio'] = df_clean['current_assets'] / df_clean['current_liabilities']
        
        # Financial health scoring logic
        conditions = [
            (df_clean['debt_to_equity'] < 0.3) & (df_clean['current_ratio'] > 2),
            (df_clean['debt_to_equity'] < 0.5) & (df_clean['current_ratio'] > 1.5),
            (df_clean['debt_to_equity'] < 1.0) & (df_clean['current_ratio'] > 1.0)
        ]
        choices = ['Excellent', 'Good', 'Average']
        df_clean['financial_health'] = np.select(conditions, choices, default='Poor')
    
    # 4. Data type conversions
    if 'revenue' in df_clean.columns:
        df_clean['revenue'] = pd.to_numeric(df_clean['revenue'], errors='coerce')
    
    # 5. Add data quality indicators
    df_clean['data_completeness'] = df_clean.notna().sum(axis=1) / len(df_clean.columns)
    
    return df_clean

def generate_data_quality_report(df):
    """
    Generate comprehensive data quality report
    
    Args:
        df (pd.DataFrame): DataFrame to analyze
        
    Returns:
        dict: Data quality metrics
    """
    report = {
        'total_records': len(df),
        'total_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'data_types': df.dtypes.to_dict(),
        'duplicate_records': df.duplicated().sum(),
        'completeness_score': (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
    }
    
    # Column-specific quality metrics
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            report[f'{col}_range'] = {
                'min': df[col].min(),
                'max': df[col].max(),
                'mean': df[col].mean(),
                'std': df[col].std()
            }
    
    return report

# Test with sample data
if __name__ == "__main__":
    # Sample financial data
    sample_data = {
        'company_name': [' Apple Inc ', 'microsoft corp', 'Google LLC', 'Amazon.com Inc'],
        'revenue': [100000, 50000, None, 75000],
        'total_debt': [10000, 15000, 8000, 12000],
        'total_equity': [50000, 30000, 40000, 35000],
        'current_assets': [30000, 25000, 35000, 28000],
        'current_liabilities': [15000, 20000, 15000, 18000]
    }
    
    df = pd.DataFrame(sample_data)
    print("Original Data:")
    print(df)
    print("\n" + "="*50)
    
    # Clean the data
    cleaned_df = clean_financial_data(df)
    print("Cleaned Data:")
    print(cleaned_df)
    print("\n" + "="*50)
    
    # Generate quality report
    quality_report = generate_data_quality_report(cleaned_df)
    print("Data Quality Report:")
    for key, value in quality_report.items():
        print(f"{key}: {value}")

# =============================================================================
# EXERCISE 2: ADVANCED DATA VALIDATION
# =============================================================================
"""
Question: Implement comprehensive data validation for financial data.

Requirements:
- Validate data ranges and business rules
- Check for outliers using statistical methods
- Implement custom validation rules
- Generate validation reports with actionable insights
- Handle validation failures gracefully

Expected Output:
- Validation results for each record
- Outlier detection report
- Business rule violation summary
- Recommendations for data fixes
"""

def validate_financial_data(df):
    """
    Comprehensive validation of financial data
    
    Args:
        df (pd.DataFrame): Financial data to validate
        
    Returns:
        dict: Validation results and recommendations
    """
    validation_results = {
        'passed_records': 0,
        'failed_records': 0,
        'warnings': [],
        'errors': [],
        'outliers': [],
        'business_rule_violations': []
    }
    
    # Business rule validations
    for idx, row in df.iterrows():
        record_issues = []
        
        # Revenue should be positive
        if 'revenue' in row and pd.notna(row['revenue']):
            if row['revenue'] <= 0:
                record_issues.append("Revenue must be positive")
        
        # Debt-to-equity ratio should be reasonable
        if 'debt_to_equity' in row and pd.notna(row['debt_to_equity']):
            if row['debt_to_equity'] > 10:  # Unusually high
                record_issues.append("Debt-to-equity ratio unusually high")
        
        # Current ratio should be positive
        if 'current_ratio' in row and pd.notna(row['current_ratio']):
            if row['current_ratio'] <= 0:
                record_issues.append("Current ratio must be positive")
        
        if record_issues:
            validation_results['failed_records'] += 1
            validation_results['business_rule_violations'].append({
                'record_index': idx,
                'company': row.get('company_name', f'Record {idx}'),
                'issues': record_issues
            })
        else:
            validation_results['passed_records'] += 1
    
    # Statistical outlier detection
    if 'revenue' in df.columns:
        Q1 = df['revenue'].quantile(0.25)
        Q3 = df['revenue'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df[(df['revenue'] < lower_bound) | (df['revenue'] > upper_bound)]
        for idx, row in outliers.iterrows():
            validation_results['outliers'].append({
                'record_index': idx,
                'company': row.get('company_name', f'Record {idx}'),
                'value': row['revenue'],
                'reason': 'Statistical outlier'
            })
    
    return validation_results

def generate_validation_report(validation_results):
    """
    Generate human-readable validation report
    
    Args:
        validation_results (dict): Results from validate_financial_data
        
    Returns:
        str: Formatted validation report
    """
    report = []
    report.append("=" * 60)
    report.append("FINANCIAL DATA VALIDATION REPORT")
    report.append("=" * 60)
    
    # Summary
    report.append(f"\nSUMMARY:")
    report.append(f"✓ Passed Records: {validation_results['passed_records']}")
    report.append(f"✗ Failed Records: {validation_results['failed_records']}")
    report.append(f"⚠ Warnings: {len(validation_results['warnings'])}")
    report.append(f"🚨 Errors: {len(validation_results['errors'])}")
    
    # Business rule violations
    if validation_results['business_rule_violations']:
        report.append(f"\nBUSINESS RULE VIOLATIONS:")
        for violation in validation_results['business_rule_violations']:
            report.append(f"  • {violation['company']}: {', '.join(violation['issues'])}")
    
    # Outliers
    if validation_results['outliers']:
        report.append(f"\nSTATISTICAL OUTLIERS:")
        for outlier in validation_results['outliers']:
            report.append(f"  • {outlier['company']}: {outlier['value']} ({outlier['reason']})")
    
    # Recommendations
    report.append(f"\nRECOMMENDATIONS:")
    if validation_results['failed_records'] > 0:
        report.append("  • Review and fix business rule violations")
        report.append("  • Investigate outliers for data quality issues")
        report.append("  • Implement data quality checks in source systems")
    else:
        report.append("  • Data quality is excellent - no immediate action needed")
    
    return "\n".join(report)

# =============================================================================
# EXERCISE 3: DATA TRANSFORMATION PIPELINE
# =============================================================================
"""
Question: Build a data transformation pipeline for financial analysis.

Requirements:
- Implement data normalization and scaling
- Create derived features for analysis
- Handle categorical data encoding
- Implement data versioning and lineage
- Add error handling and logging

Expected Output:
- Transformed DataFrame ready for analysis
- Feature engineering results
- Data lineage information
- Transformation metadata
"""

class FinancialDataTransformer:
    """
    Comprehensive data transformation pipeline for financial data
    """
    
    def __init__(self):
        self.transformations_applied = []
        self.feature_columns = []
        self.scaling_params = {}
        
    def normalize_financial_metrics(self, df, columns_to_normalize):
        """
        Normalize financial metrics using z-score method
        
        Args:
            df (pd.DataFrame): Input data
            columns_to_normalize (list): Columns to normalize
            
        Returns:
            pd.DataFrame: Data with normalized columns
        """
        df_normalized = df.copy()
        
        for col in columns_to_normalize:
            if col in df_normalized.columns:
                mean_val = df_normalized[col].mean()
                std_val = df_normalized[col].std()
                
                if std_val > 0:
                    df_normalized[f'{col}_normalized'] = (df_normalized[col] - mean_val) / std_val
                    self.scaling_params[col] = {'mean': mean_val, 'std': std_val}
                    
                    self.transformations_applied.append({
                        'type': 'normalization',
                        'column': col,
                        'method': 'z-score',
                        'parameters': self.scaling_params[col]
                    })
        
        return df_normalized
    
    def create_financial_features(self, df):
        """
        Create derived financial features
        
        Args:
            df (pd.DataFrame): Input data
            
        Returns:
            pd.DataFrame: Data with new features
        """
        df_features = df.copy()
        
        # Profitability ratios
        if all(col in df_features.columns for col in ['revenue', 'total_debt']):
            df_features['profit_margin'] = (df_features['revenue'] - df_features['total_debt']) / df_features['revenue']
        
        # Efficiency ratios
        if all(col in df_features.columns for col in ['current_assets', 'current_liabilities']):
            df_features['asset_turnover'] = df_features['current_assets'] / df_features['current_liabilities']
        
        # Growth indicators (if time series data available)
        if 'revenue' in df_features.columns:
            df_features['revenue_category'] = pd.cut(
                df_features['revenue'], 
                bins=[0, 50000, 100000, float('inf')], 
                labels=['Small', 'Medium', 'Large']
            )
        
        self.feature_columns = [col for col in df_features.columns if col not in df.columns]
        
        self.transformations_applied.append({
            'type': 'feature_engineering',
            'features_created': self.feature_columns,
            'count': len(self.feature_columns)
        })
        
        return df_features
    
    def get_transformation_summary(self):
        """
        Get summary of all transformations applied
        
        Returns:
            dict: Transformation summary
        """
        return {
            'total_transformations': len(self.transformations_applied),
            'transformations': self.transformations_applied,
            'features_created': self.feature_columns,
            'scaling_parameters': self.scaling_params
        }

# =============================================================================
# INTERVIEW TIPS
# =============================================================================
"""
Common Follow-up Questions:

1. "How would you handle this at scale with millions of records?"
   - Use Dask or PySpark for distributed processing
   - Implement incremental processing
   - Use database engines for heavy computations

2. "What about real-time data cleaning?"
   - Implement streaming data validation
   - Use Apache Kafka with data quality checks
   - Implement real-time alerting for quality issues

3. "How do you ensure reproducibility?"
   - Version control your data cleaning code
   - Use configuration files for parameters
   - Implement data lineage tracking

Key Concepts to Master:
- Pandas data manipulation and optimization
- Data validation and quality assessment
- Feature engineering techniques
- Error handling and logging
- Data pipeline design patterns

Performance Considerations:
- Use vectorized operations in pandas
- Avoid iterating over DataFrames
- Use appropriate data types
- Consider memory usage for large datasets
"""

# =============================================================================
# ADDITIONAL PRACTICE
# =============================================================================
"""
Variations to Try:
1. Handle different file formats (Excel, JSON, Parquet)
2. Implement incremental data processing
3. Add data quality monitoring and alerting
4. Create automated data cleaning workflows

Real-World Applications:
- Financial data analysis
- Customer data processing
- ETL pipeline development
- Data quality monitoring

Next Steps:
- Practice with real financial datasets
- Implement data quality dashboards
- Learn about data governance tools
- Build automated cleaning pipelines
"""

if __name__ == "__main__":
    print("Python Exercise 1: Data Cleaning Pipeline")
    print("=" * 50)
    print("\nThis file contains Python exercises for data cleaning scenarios.")
    print("Practice these functions and understand data processing concepts.")
    print("\nSolutions are provided as reference - try to solve them first!")
