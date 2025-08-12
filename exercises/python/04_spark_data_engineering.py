"""
Apache Spark Data Engineering Exercises
======================================

This file contains comprehensive Spark exercises for data engineering
scenarios including distributed processing, transformations, and optimizations.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional
import json

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Note: In a real environment, you would initialize Spark like this:
# from pyspark.sql import SparkSession
# spark = SparkSession.builder \
#     .appName("DataEngineeringExercises") \
#     .config("spark.sql.adaptive.enabled", "true") \
#     .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
#     .getOrCreate()

# For demonstration purposes, we'll create mock Spark DataFrames using pandas
# In real implementation, replace these with actual Spark operations

def create_mock_spark_data():
    """Create sample data for Spark exercises"""
    
    np.random.seed(42)
    
    # Customer data
    customers_data = {
        'customer_id': range(1, 10001),
        'customer_name': [f'Customer_{i}' for i in range(1, 10001)],
        'customer_type': np.random.choice(['Premium', 'Standard', 'Basic'], 10000),
        'registration_date': pd.date_range('2020-01-01', periods=10000, freq='D'),
        'country': np.random.choice(['US', 'UK', 'DE', 'FR', 'CA', 'JP', 'AU'], 10000),
        'segment': np.random.choice(['Enterprise', 'SMB', 'Startup', 'Individual'], 10000),
        'credit_score': np.random.randint(300, 850, 10000),
        'annual_income': np.random.exponential(50000, 10000)
    }
    
    # Transaction data
    transactions_data = {
        'transaction_id': range(1, 100001),
        'customer_id': np.random.randint(1, 10001, 100000),
        'transaction_date': pd.date_range('2023-01-01', periods=100000, freq='H'),
        'amount': np.random.exponential(100, 100000),
        'currency': np.random.choice(['USD', 'EUR', 'GBP', 'JPY'], 100000),
        'category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Services', 'Travel'], 100000),
        'payment_method': np.random.choice(['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer'], 100000),
        'status': np.random.choice(['Completed', 'Pending', 'Failed'], 100000, p=[0.85, 0.10, 0.05]),
        'merchant_id': np.random.randint(1, 1001, 100000)
    }
    
    # Product catalog
    products_data = {
        'product_id': range(1, 1001),
        'product_name': [f'Product_{i}' for i in range(1, 1001)],
        'category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Services', 'Travel'], 1000),
        'price': np.random.uniform(10, 5000, 1000),
        'supplier_id': np.random.randint(1, 101, 1000),
        'in_stock': np.random.choice([True, False], 1000, p=[0.8, 0.2]),
        'rating': np.random.uniform(1, 5, 1000),
        'review_count': np.random.randint(0, 1000, 1000)
    }
    
    # Merchant data
    merchants_data = {
        'merchant_id': range(1, 1001),
        'merchant_name': [f'Merchant_{i}' for i in range(1, 1001)],
        'merchant_category': np.random.choice(['Retail', 'Restaurant', 'Service', 'Online'], 1000),
        'country': np.random.choice(['US', 'UK', 'DE', 'FR', 'CA', 'JP', 'AU'], 1000),
        'merchant_rating': np.random.uniform(1, 5, 1000),
        'transaction_volume': np.random.exponential(10000, 1000)
    }
    
    return {
        'customers': pd.DataFrame(customers_data),
        'transactions': pd.DataFrame(transactions_data),
        'products': pd.DataFrame(products_data),
        'merchants': pd.DataFrame(merchants_data)
    }

# Exercise 1: Spark DataFrame Operations and Transformations
def exercise_1_spark_dataframe_operations():
    """
    Exercise 1: Spark DataFrame Operations and Transformations
    
    Practice core Spark DataFrame operations:
    1. Data loading and schema management
    2. Column operations and transformations
    3. Filtering and aggregation
    4. Joins and data enrichment
    5. Window functions and analytics
    """
    
    # Load sample data
    data = create_mock_spark_data()
    
    # In real Spark environment, these would be:
    # customers_df = spark.createDataFrame(data['customers'])
    # transactions_df = spark.createDataFrame(data['transactions'])
    # products_df = spark.createDataFrame(data['products'])
    # merchants_df = spark.createDataFrame(data['merchants'])
    
    # For demonstration, we'll use pandas but show Spark-like operations
    customers_df = data['customers']
    transactions_df = data['transactions']
    products_df = data['products']
    merchants_df = data['merchants']
    
    def spark_like_operations():
        """Demonstrate Spark-like DataFrame operations"""
        
        # 1. Schema inspection and data types
        logger.info("=== Schema Information ===")
        logger.info(f"Customers schema: {customers_df.dtypes.to_dict()}")
        logger.info(f"Transactions schema: {transactions_df.dtypes.to_dict()}")
        
        # 2. Column operations and transformations
        logger.info("\n=== Column Transformations ===")
        
        # Add new columns
        transactions_df['amount_usd'] = transactions_df['amount']
        transactions_df['transaction_month'] = transactions_df['transaction_date'].dt.to_period('M')
        transactions_df['is_high_value'] = transactions_df['amount'] > transactions_df['amount'].quantile(0.9)
        
        # Conditional column creation
        transactions_df['risk_level'] = np.where(
            transactions_df['amount'] > transactions_df['amount'].quantile(0.95),
            'High',
            np.where(
                transactions_df['amount'] > transactions_df['amount'].quantile(0.8),
                'Medium',
                'Low'
            )
        )
        
        # 3. Filtering and subsetting
        logger.info("\n=== Filtering Operations ===")
        
        # High-value transactions
        high_value_txns = transactions_df[transactions_df['amount'] > 1000]
        logger.info(f"High-value transactions: {len(high_value_txns)}")
        
        # Failed transactions by category
        failed_by_category = transactions_df[transactions_df['status'] == 'Failed'].groupby('category')['amount'].agg(['count', 'sum'])
        logger.info(f"Failed transactions by category:\n{failed_by_category}")
        
        # 4. Aggregations and grouping
        logger.info("\n=== Aggregation Operations ===")
        
        # Customer spending analysis
        customer_spending = transactions_df.groupby('customer_id').agg({
            'amount': ['sum', 'count', 'mean', 'std'],
            'transaction_date': ['min', 'max']
        }).round(2)
        
        customer_spending.columns = [
            'total_amount', 'transaction_count', 'avg_amount', 'std_amount',
            'first_transaction', 'last_transaction'
        ]
        
        # Calculate customer lifetime value
        customer_spending['ltv_score'] = (
            customer_spending['total_amount'] * customer_spending['transaction_count']
        ).round(2)
        
        logger.info(f"Customer spending analysis shape: {customer_spending.shape}")
        
        # 5. Joins and data enrichment
        logger.info("\n=== Join Operations ===")
        
        # Enrich transactions with customer and merchant info
        enriched_transactions = transactions_df.merge(
            customers_df[['customer_id', 'customer_type', 'country', 'credit_score']], 
            on='customer_id', how='left'
        ).merge(
            merchants_df[['merchant_id', 'merchant_name', 'merchant_category']], 
            on='merchant_id', how='left'
        )
        
        logger.info(f"Enriched transactions shape: {enriched_transactions.shape}")
        
        # 6. Window functions (simulated)
        logger.info("\n=== Window Function Operations ===")
        
        # Customer ranking by spending within country
        customer_ranking = enriched_transactions.groupby('country').apply(
            lambda x: x.assign(
                country_rank=x['amount'].rank(ascending=False, method='dense')
            )
        ).reset_index(drop=True)
        
        # Top customers by country
        top_customers_by_country = customer_ranking[
            customer_ranking['country_rank'] <= 10
        ].sort_values(['country', 'country_rank'])
        
        logger.info(f"Top customers by country: {len(top_customers_by_country)}")
        
        return {
            'customer_spending': customer_spending,
            'enriched_transactions': enriched_transactions,
            'top_customers_by_country': top_customers_by_country,
            'high_value_transactions': high_value_txns,
            'failed_by_category': failed_by_category
        }
    
    return spark_like_operations()

# Exercise 2: Spark Performance Optimization
def exercise_2_spark_performance_optimization():
    """
    Exercise 2: Spark Performance Optimization
    
    Learn Spark performance optimization techniques:
    1. Partitioning strategies
    2. Caching and persistence
    3. Broadcast joins and optimizations
    4. Memory management
    5. Query optimization
    """
    
    data = create_mock_spark_data()
    
    def demonstrate_optimization_techniques():
        """Demonstrate Spark optimization techniques"""
        
        logger.info("=== Spark Performance Optimization Techniques ===")
        
        # 1. Partitioning strategies
        logger.info("\n1. Partitioning Strategies:")
        
        # Simulate partitioning by date
        transactions_df = data['transactions'].copy()
        transactions_df['year_month'] = transactions_df['transaction_date'].dt.to_period('M')
        
        # Partition by year_month for better query performance
        partitioned_data = {}
        for period in transactions_df['year_month'].unique():
            partitioned_data[period] = transactions_df[transactions_df['year_month'] == period]
            
        logger.info(f"Data partitioned into {len(partitioned_data)} partitions by month")
        
        # 2. Caching strategies (simulated)
        logger.info("\n2. Caching Strategies:")
        
        # Identify frequently accessed data
        frequently_accessed = {
            'customer_lookup': data['customers'][['customer_id', 'customer_name', 'customer_type']],
            'product_lookup': data['products'][['product_id', 'product_name', 'category']],
            'merchant_lookup': data['merchants'][['merchant_id', 'merchant_name', 'country']]
        }
        
        logger.info("Frequently accessed lookup tables identified for caching")
        
        # 3. Broadcast join optimization (simulated)
        logger.info("\n3. Broadcast Join Optimization:")
        
        # Small lookup tables that can be broadcast
        small_tables = {
            'countries': pd.DataFrame({
                'country_code': ['US', 'UK', 'DE', 'FR', 'CA', 'JP', 'AU'],
                'country_name': ['United States', 'United Kingdom', 'Germany', 'France', 'Canada', 'Japan', 'Australia'],
                'region': ['North America', 'Europe', 'Europe', 'Europe', 'North America', 'Asia', 'Oceania']
            }),
            'currencies': pd.DataFrame({
                'currency_code': ['USD', 'EUR', 'GBP', 'JPY'],
                'currency_name': ['US Dollar', 'Euro', 'British Pound', 'Japanese Yen'],
                'exchange_rate_usd': [1.0, 1.1, 1.3, 0.007]
            })
        }
        
        logger.info("Small lookup tables identified for broadcast joins")
        
        # 4. Memory optimization
        logger.info("\n4. Memory Optimization:")
        
        # Optimize data types
        transactions_df_optimized = data['transactions'].copy()
        
        # Convert to smaller data types where possible
        transactions_df_optimized['customer_id'] = transactions_df_optimized['customer_id'].astype('int32')
        transactions_df_optimized['merchant_id'] = transactions_df_optimized['merchant_id'].astype('int32')
        
        # Use categorical for repeated string values
        transactions_df_optimized['currency'] = transactions_df_optimized['currency'].astype('category')
        transactions_df_optimized['category'] = transactions_df_optimized['category'].astype('category')
        transactions_df_optimized['payment_method'] = transactions_df_optimized['payment_method'].astype('category')
        transactions_df_optimized['status'] = transactions_df_optimized['status'].astype('category')
        
        # Memory usage comparison
        original_memory = data['transactions'].memory_usage(deep=True).sum()
        optimized_memory = transactions_df_optimized.memory_usage(deep=True).sum()
        memory_savings = ((original_memory - optimized_memory) / original_memory) * 100
        
        logger.info(f"Memory optimization: {memory_savings:.2f}% reduction")
        
        # 5. Query optimization
        logger.info("\n5. Query Optimization:")
        
        # Create optimized indexes (simulated)
        optimized_indexes = {
            'customer_transactions': ['customer_id', 'transaction_date'],
            'merchant_transactions': ['merchant_id', 'transaction_date'],
            'category_analysis': ['category', 'transaction_date'],
            'country_analysis': ['country', 'transaction_date']
        }
        
        logger.info("Optimized indexes created for common query patterns")
        
        return {
            'partitioned_data': partitioned_data,
            'frequently_accessed': frequently_accessed,
            'small_tables': small_tables,
            'optimized_transactions': transactions_df_optimized,
            'memory_savings': memory_savings,
            'optimized_indexes': optimized_indexes
        }
    
    return demonstrate_optimization_techniques()

# Exercise 3: Spark Streaming and Real-time Processing
def exercise_3_spark_streaming():
    """
    Exercise 3: Spark Streaming and Real-time Processing
    
    Implement Spark streaming patterns:
    1. Structured streaming with Kafka
    2. Real-time aggregations
    3. Watermarking and late data handling
    4. Stateful streaming operations
    5. Streaming joins and windowing
    """
    
    def create_streaming_scenario():
        """Create a streaming data scenario"""
        
        logger.info("=== Spark Streaming and Real-time Processing ===")
        
        # 1. Simulate streaming data
        logger.info("\n1. Streaming Data Generation:")
        
        # Generate streaming-like data with timestamps
        base_time = datetime.now()
        streaming_data = []
        
        for i in range(1000):
            timestamp = base_time + timedelta(minutes=i)
            transaction = {
                'transaction_id': f'txn_{i:06d}',
                'customer_id': np.random.randint(1, 1001),
                'amount': np.random.exponential(100),
                'category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Services']),
                'timestamp': timestamp,
                'event_time': timestamp.isoformat()
            }
            streaming_data.append(transaction)
        
        streaming_df = pd.DataFrame(streaming_data)
        logger.info(f"Generated {len(streaming_df)} streaming transactions")
        
        # 2. Real-time aggregations (simulated)
        logger.info("\n2. Real-time Aggregations:")
        
        # Sliding window aggregations
        def calculate_sliding_windows(df, window_minutes=60, slide_minutes=15):
            """Calculate sliding window aggregations"""
            
            windows = []
            current_time = df['timestamp'].min()
            end_time = df['timestamp'].max()
            
            while current_time <= end_time:
                window_start = current_time
                window_end = current_time + timedelta(minutes=window_minutes)
                
                # Get data in window
                window_data = df[
                    (df['timestamp'] >= window_start) & 
                    (df['timestamp'] < window_end)
                ]
                
                if len(window_data) > 0:
                    window_summary = {
                        'window_start': window_start,
                        'window_end': window_end,
                        'transaction_count': len(window_data),
                        'total_amount': window_data['amount'].sum(),
                        'avg_amount': window_data['amount'].mean(),
                        'unique_customers': window_data['customer_id'].nunique(),
                        'category_distribution': window_data['category'].value_counts().to_dict()
                    }
                    windows.append(window_summary)
                
                current_time += timedelta(minutes=slide_minutes)
            
            return pd.DataFrame(windows)
        
        # Calculate sliding windows
        sliding_windows = calculate_sliding_windows(streaming_df, window_minutes=60, slide_minutes=15)
        logger.info(f"Calculated {len(sliding_windows)} sliding windows")
        
        # 3. Watermarking and late data handling
        logger.info("\n3. Watermarking and Late Data Handling:")
        
        # Simulate watermark processing
        def process_with_watermark(df, watermark_minutes=30):
            """Process data with watermark for late data handling"""
            
            # Add processing time
            df['processing_time'] = df['timestamp'] + timedelta(minutes=np.random.randint(0, 10))
            
            # Apply watermark
            watermark_time = df['processing_time'].max() - timedelta(minutes=watermark_minutes)
            
            # Filter out late data
            on_time_data = df[df['timestamp'] >= watermark_time]
            late_data = df[df['timestamp'] < watermark_time]
            
            return {
                'on_time_data': on_time_data,
                'late_data': late_data,
                'watermark_time': watermark_time,
                'late_data_count': len(late_data)
            }
        
        watermark_results = process_with_watermark(streaming_df, watermark_minutes=30)
        logger.info(f"Watermark processing: {watermark_results['late_data_count']} late records detected")
        
        # 4. Stateful streaming operations
        logger.info("\n4. Stateful Streaming Operations:")
        
        # Customer session tracking
        def track_customer_sessions(df, session_timeout_minutes=30):
            """Track customer sessions based on activity"""
            
            sessions = []
            customer_activity = {}
            
            for _, row in df.sort_values('timestamp').iterrows():
                customer_id = row['customer_id']
                timestamp = row['timestamp']
                
                if customer_id not in customer_activity:
                    # Start new session
                    customer_activity[customer_id] = {
                        'session_start': timestamp,
                        'last_activity': timestamp,
                        'transaction_count': 1,
                        'total_amount': row['amount']
                    }
                else:
                    # Check if within session timeout
                    time_diff = (timestamp - customer_activity[customer_id]['last_activity']).total_seconds() / 60
                    
                    if time_diff <= session_timeout_minutes:
                        # Continue session
                        customer_activity[customer_id]['last_activity'] = timestamp
                        customer_activity[customer_id]['transaction_count'] += 1
                        customer_activity[customer_id]['total_amount'] += row['amount']
                    else:
                        # End previous session and start new one
                        sessions.append(customer_activity[customer_id].copy())
                        customer_activity[customer_id] = {
                            'session_start': timestamp,
                            'last_activity': timestamp,
                            'transaction_count': 1,
                            'total_amount': row['amount']
                        }
            
            # Add final sessions
            sessions.extend(customer_activity.values())
            
            return pd.DataFrame(sessions)
        
        customer_sessions = track_customer_sessions(streaming_df, session_timeout_minutes=30)
        logger.info(f"Tracked {len(customer_sessions)} customer sessions")
        
        # 5. Streaming joins (simulated)
        logger.info("\n5. Streaming Joins:")
        
        # Simulate streaming join with reference data
        reference_data = {
            'fraud_rules': pd.DataFrame({
                'rule_id': range(1, 6),
                'condition': ['amount > 1000', 'multiple_categories', 'unusual_hours', 'high_frequency', 'geographic_anomaly'],
                'threshold': [1000, 3, 2, 10, 1000],
                'risk_score': [0.3, 0.5, 0.4, 0.6, 0.7]
            }),
            'customer_risk_profiles': data['customers'][['customer_id', 'credit_score']].copy()
        }
        
        # Apply fraud detection rules
        def apply_fraud_rules(transactions, rules, risk_profiles):
            """Apply fraud detection rules to streaming transactions"""
            
            fraud_scores = []
            
            for _, txn in transactions.iterrows():
                score = 0.0
                
                # Rule 1: High amount
                if txn['amount'] > rules.iloc[0]['threshold']:
                    score += rules.iloc[0]['risk_score']
                
                # Rule 2: Multiple categories (simplified)
                if txn['category'] in ['Electronics', 'Services']:
                    score += rules.iloc[1]['risk_score']
                
                # Rule 3: Unusual hours (simplified)
                hour = txn['timestamp'].hour
                if hour < 6 or hour > 22:
                    score += rules.iloc[2]['risk_score']
                
                # Rule 4: High frequency (would need more context in real scenario)
                # Rule 5: Geographic anomaly (would need location data)
                
                fraud_scores.append({
                    'transaction_id': txn['transaction_id'],
                    'fraud_score': score,
                    'risk_level': 'High' if score > 0.5 else 'Medium' if score > 0.2 else 'Low'
                })
            
            return pd.DataFrame(fraud_scores)
        
        fraud_results = apply_fraud_rules(streaming_df, reference_data['fraud_rules'], reference_data['customer_risk_profiles'])
        high_risk_transactions = fraud_results[fraud_results['risk_level'] == 'High']
        
        logger.info(f"Fraud detection applied: {len(high_risk_transactions)} high-risk transactions identified")
        
        return {
            'streaming_data': streaming_df,
            'sliding_windows': sliding_windows,
            'watermark_results': watermark_results,
            'customer_sessions': customer_sessions,
            'fraud_results': fraud_results,
            'high_risk_transactions': high_risk_transactions
        }
    
    return create_streaming_scenario()

# Exercise 4: Spark Data Lake and Delta Lake Patterns
def exercise_4_spark_data_lake_patterns():
    """
    Exercise 4: Spark Data Lake and Delta Lake Patterns
    
    Implement data lake patterns with Spark:
    1. Data lake architecture and organization
    2. Delta Lake operations (ACID, versioning)
    3. Data lake house patterns
    4. Schema evolution and governance
    5. Data quality and validation
    """
    
    def implement_data_lake_patterns():
        """Implement data lake patterns"""
        
        logger.info("=== Spark Data Lake and Delta Lake Patterns ===")
        
        # 1. Data Lake Architecture
        logger.info("\n1. Data Lake Architecture:")
        
        data_lake_structure = {
            'raw_zone': {
                'description': 'Unprocessed, raw data from source systems',
                'format': 'JSON, CSV, Parquet',
                'retention': '7 years',
                'examples': ['api_logs', 'database_dumps', 'file_uploads']
            },
            'staging_zone': {
                'description': 'Data undergoing initial processing and validation',
                'format': 'Parquet, Delta',
                'retention': '30 days',
                'examples': ['validated_transactions', 'cleaned_customer_data']
            },
            'processed_zone': {
                'description': 'Business-ready, processed data',
                'format': 'Delta, Parquet',
                'retention': '3 years',
                'examples': ['customer_analytics', 'transaction_summaries']
            },
            'curated_zone': {
                'description': 'Business-approved, governed data',
                'format': 'Delta, Iceberg',
                'retention': '10 years',
                'examples': ['financial_reports', 'compliance_data']
            }
        }
        
        logger.info("Data lake zones defined with clear responsibilities")
        
        # 2. Delta Lake Operations (simulated)
        logger.info("\n2. Delta Lake Operations:")
        
        # Simulate Delta table operations
        class DeltaTableSimulator:
            """Simulate Delta Lake table operations"""
            
            def __init__(self, table_name: str):
                self.table_name = table_name
                self.versions = []
                self.current_data = None
                self.metadata = {
                    'created_at': datetime.now(),
                    'last_modified': datetime.now(),
                    'version_count': 0,
                    'schema': None
                }
            
            def write_data(self, data: pd.DataFrame, operation: str = 'append'):
                """Write data to Delta table"""
                
                if operation == 'append':
                    if self.current_data is None:
                        self.current_data = data.copy()
                    else:
                        self.current_data = pd.concat([self.current_data, data], ignore_index=True)
                elif operation == 'overwrite':
                    self.current_data = data.copy()
                elif operation == 'merge':
                    # Simplified merge operation
                    if self.current_data is None:
                        self.current_data = data.copy()
                    else:
                        # Merge on common columns (simplified)
                        common_cols = set(self.current_data.columns) & set(data.columns)
                        if 'id' in common_cols:
                            self.current_data = pd.concat([
                                self.current_data[~self.current_data['id'].isin(data['id'])],
                                data
                            ], ignore_index=True)
                        else:
                            self.current_data = pd.concat([self.current_data, data], ignore_index=True)
                
                # Create new version
                version_info = {
                    'version': self.metadata['version_count'] + 1,
                    'timestamp': datetime.now(),
                    'operation': operation,
                    'records_count': len(self.current_data),
                    'schema': list(self.current_data.columns)
                }
                
                self.versions.append(version_info)
                self.metadata['version_count'] += 1
                self.metadata['last_modified'] = datetime.now()
                
                logger.info(f"Delta table {self.table_name}: {operation} operation completed, version {version_info['version']}")
                
            def read_version(self, version: int = None):
                """Read data from specific version"""
                if version is None:
                    return self.current_data
                elif 0 <= version < len(self.versions):
                    # In real Delta, this would read from specific version
                    logger.info(f"Reading version {version} from {self.table_name}")
                    return self.current_data
                else:
                    raise ValueError(f"Invalid version: {version}")
            
            def get_table_info(self):
                """Get table metadata and version history"""
                return {
                    'table_name': self.table_name,
                    'metadata': self.metadata,
                    'versions': self.versions,
                    'current_schema': list(self.current_data.columns) if self.current_data is not None else []
                }
        
        # Create Delta tables
        customer_delta = DeltaTableSimulator('customers')
        transaction_delta = DeltaTableSimulator('transactions')
        
        # Load data into Delta tables
        data = create_mock_spark_data()
        customer_delta.write_data(data['customers'], 'append')
        transaction_delta.write_data(data['transactions'], 'append')
        
        # 3. Data Lake House Patterns
        logger.info("\n3. Data Lake House Patterns:")
        
        # Implement medallion architecture
        medallion_architecture = {
            'bronze_layer': {
                'description': 'Raw data as-is from source systems',
                'tables': ['raw_customers', 'raw_transactions', 'raw_products'],
                'characteristics': ['immutable', 'append-only', 'schema-on-read']
            },
            'silver_layer': {
                'description': 'Cleaned, validated, and standardized data',
                'tables': ['clean_customers', 'clean_transactions', 'clean_products'],
                'characteristics': ['cleaned', 'validated', 'standardized', 'deduplicated']
            },
            'gold_layer': {
                'description': 'Business-ready, aggregated data for analytics',
                'tables': ['customer_analytics', 'transaction_summaries', 'business_metrics'],
                'characteristics': ['aggregated', 'business-logic', 'optimized-for-querying']
            }
        }
        
        # 4. Schema Evolution
        logger.info("\n4. Schema Evolution:")
        
        # Simulate schema evolution
        def evolve_schema(original_data: pd.DataFrame, new_columns: Dict[str, Any]):
            """Simulate schema evolution by adding new columns"""
            
            evolved_data = original_data.copy()
            
            for col_name, col_config in new_columns.items():
                if col_config['type'] == 'constant':
                    evolved_data[col_name] = col_config['value']
                elif col_config['type'] == 'calculated':
                    if col_config['formula'] == 'amount * 0.1':
                        evolved_data[col_name] = evolved_data['amount'] * 0.1
                elif col_config['type'] == 'conditional':
                    evolved_data[col_name] = np.where(
                        evolved_data[col_config['condition_column']] > col_config['threshold'],
                        col_config['true_value'],
                        col_config['false_value']
                    )
            
            return evolved_data
        
        # Evolve transaction schema
        new_columns = {
            'tax_amount': {'type': 'calculated', 'formula': 'amount * 0.1'},
            'processing_fee': {'type': 'constant', 'value': 2.50},
            'is_international': {'type': 'conditional', 'condition_column': 'amount', 'threshold': 500, 'true_value': True, 'false_value': False}
        }
        
        evolved_transactions = evolve_schema(data['transactions'], new_columns)
        logger.info(f"Schema evolved: added {len(new_columns)} new columns")
        
        # 5. Data Quality and Validation
        logger.info("\n5. Data Quality and Validation:")
        
        # Implement data quality checks
        def validate_data_quality(df: pd.DataFrame, quality_rules: Dict[str, Any]):
            """Validate data quality against defined rules"""
            
            validation_results = {
                'total_records': len(df),
                'passed_checks': 0,
                'failed_checks': 0,
                'quality_score': 0.0,
                'detailed_results': []
            }
            
            for rule_name, rule_config in quality_rules.items():
                check_result = {
                    'rule_name': rule_name,
                    'status': 'passed',
                    'details': {}
                }
                
                if rule_config['type'] == 'completeness':
                    null_count = df[rule_config['column']].isnull().sum()
                    completeness_rate = (len(df) - null_count) / len(df)
                    
                    if completeness_rate >= rule_config['threshold']:
                        check_result['status'] = 'passed'
                        validation_results['passed_checks'] += 1
                    else:
                        check_result['status'] = 'failed'
                        validation_results['failed_checks'] += 1
                    
                    check_result['details'] = {
                        'completeness_rate': completeness_rate,
                        'threshold': rule_config['threshold']
                    }
                
                elif rule_config['type'] == 'uniqueness':
                    unique_count = df[rule_config['column']].nunique()
                    uniqueness_rate = unique_count / len(df)
                    
                    if uniqueness_rate >= rule_config['threshold']:
                        check_result['status'] = 'passed'
                        validation_results['passed_checks'] += 1
                    else:
                        check_result['status'] = 'failed'
                        validation_results['failed_checks'] += 1
                    
                    check_result['details'] = {
                        'uniqueness_rate': uniqueness_rate,
                        'threshold': rule_config['threshold']
                    }
                
                elif rule_config['type'] == 'range':
                    valid_count = (
                        (df[rule_config['column']] >= rule_config['min']) & 
                        (df[rule_config['column']] <= rule_config['max'])
                    ).sum()
                    range_rate = valid_count / len(df)
                    
                    if range_rate >= rule_config['threshold']:
                        check_result['status'] = 'passed'
                        validation_results['passed_checks'] += 1
                    else:
                        check_result['status'] = 'failed'
                        validation_results['failed_checks'] += 1
                    
                    check_result['details'] = {
                        'range_rate': range_rate,
                        'threshold': rule_config['threshold']
                    }
                
                validation_results['detailed_results'].append(check_result)
            
            # Calculate overall quality score
            total_checks = validation_results['passed_checks'] + validation_results['failed_checks']
            if total_checks > 0:
                validation_results['quality_score'] = validation_results['passed_checks'] / total_checks
            
            return validation_results
        
        # Define quality rules
        quality_rules = {
            'customer_id_completeness': {
                'type': 'completeness',
                'column': 'customer_id',
                'threshold': 0.99
            },
            'amount_range': {
                'type': 'range',
                'column': 'amount',
                'min': 0,
                'max': 10000,
                'threshold': 0.95
            },
            'transaction_id_uniqueness': {
                'type': 'uniqueness',
                'column': 'transaction_id',
                'threshold': 0.99
            }
        }
        
        # Validate data quality
        quality_results = validate_data_quality(evolved_transactions, quality_rules)
        logger.info(f"Data quality validation completed: {quality_results['quality_score']:.2%} score")
        
        return {
            'data_lake_structure': data_lake_structure,
            'delta_tables': {
                'customers': customer_delta.get_table_info(),
                'transactions': transaction_delta.get_table_info()
            },
            'medallion_architecture': medallion_architecture,
            'evolved_transactions': evolved_transactions,
            'quality_results': quality_results
        }
    
    return implement_data_lake_patterns()

# Main execution function
def run_all_spark_exercises():
    """Run all Spark data engineering exercises"""
    
    logger.info("Starting Apache Spark Data Engineering Exercises...")
    
    # Exercise 1: Spark DataFrame Operations
    logger.info("\n=== Exercise 1: Spark DataFrame Operations ===")
    df_operations = exercise_1_spark_dataframe_operations()
    logger.info("Spark DataFrame operations completed successfully")
    
    # Exercise 2: Performance Optimization
    logger.info("\n=== Exercise 2: Performance Optimization ===")
    optimization = exercise_2_spark_performance_optimization()
    logger.info("Performance optimization techniques demonstrated")
    
    # Exercise 3: Spark Streaming
    logger.info("\n=== Exercise 3: Spark Streaming ===")
    streaming = exercise_3_spark_streaming()
    logger.info("Spark streaming patterns implemented")
    
    # Exercise 4: Data Lake Patterns
    logger.info("\n=== Exercise 4: Data Lake Patterns ===")
    data_lake = exercise_4_spark_data_lake_patterns()
    logger.info("Data lake patterns implemented")
    
    logger.info("\nAll Spark data engineering exercises completed!")
    
    return {
        'dataframe_operations': df_operations,
        'performance_optimization': optimization,
        'streaming': streaming,
        'data_lake_patterns': data_lake
    }

if __name__ == "__main__":
    # Run all Spark exercises
    results = run_all_spark_exercises()
    
    # Display summary
    print("\n" + "="*60)
    print("APACHE SPARK DATA ENGINEERING EXERCISES SUMMARY")
    print("="*60)
    
    print("\n1. Spark DataFrame Operations:")
    print("   - Core transformations and aggregations")
    print("   - Joins and data enrichment")
    print("   - Window functions and analytics")
    
    print("\n2. Performance Optimization:")
    print("   - Partitioning and caching strategies")
    print("   - Broadcast joins and memory optimization")
    print("   - Query optimization techniques")
    
    print("\n3. Spark Streaming:")
    print("   - Real-time data processing")
    print("   - Sliding windows and aggregations")
    print("   - Watermarking and late data handling")
    
    print("\n4. Data Lake Patterns:")
    print("   - Delta Lake operations (ACID, versioning)")
    print("   - Medallion architecture implementation")
    print("   - Schema evolution and data quality")
    
    print(f"\nTotal Spark components created: {len(results)}")
    print("\nNote: These exercises demonstrate Spark concepts using pandas for simulation.")
    print("In production, replace with actual PySpark operations and SparkSession.")
