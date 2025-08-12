# Data Engineer Interview Preparation Guide
*Comprehensive prep based on Babacar GUEYE's CV*

## 📋 Table of Contents
1. [Technical Interview Questions](#technical-interview-questions)
2. [SQL Exercises](#sql-exercises)
3. [Python Data Manipulation Exercises](#python-data-manipulation-exercises)
4. [Pipeline Architecture Examples](#pipeline-architecture-examples)
5. [STAR Method for CV Experiences](#star-method-for-cv-experiences)
6. [CV Analysis & Improvements](#cv-analysis--improvements)

---

## 🎯 Technical Interview Questions

### **Cloud & AWS (Your Core Strength)**
1. **"Explain the difference between S3, Redshift, and Glue in a data pipeline"**
   - **Answer**: S3 is object storage for raw data ingestion, Redshift is a data warehouse for analytics queries, Glue is ETL service for data transformation between them.

2. **"How would you design a cost-effective architecture for processing 1M+ events daily?"**
   - **Your Answer**: Use S3 for storage (cheap), Lambda for light processing, Glue for heavy ETL, EventBridge for orchestration. Partition data by date, use Parquet format, implement lifecycle policies.

3. **"What's the difference between Lambda and EC2 for data processing?"**
   - **Answer**: Lambda for event-driven, short-duration tasks (<15min), cost-effective for sporadic workloads. EC2 for long-running processes, batch jobs, more control over environment.

### **Airflow & Orchestration (Your Pipeline Expertise)**
4. **"How do you handle dependency management in Airflow DAGs?"**
   - **Your Answer**: Use task dependencies with `>>` operators, external sensors for cross-DAG dependencies, XComs for data passing, and proper task groups for complex workflows.

5. **"What would you do if an Airflow task fails in production?"**
   - **Answer**: Check logs, implement retry logic with exponential backoff, use alerting (email/Slack), set up monitoring with Grafana, create data quality checks.

6. **"Explain backfilling in Airflow with an example from your experience"**
   - **Your Answer**: Reference your TrouveTout experience - when schema changed, used `airflow backfill` to reprocess historical data with new logic while maintaining data integrity.

### **Spark & Big Data Processing**
7. **"When would you choose Spark over Pandas for data processing?"**
   - **Answer**: Spark for >10GB datasets, distributed processing, fault tolerance. Pandas for <1GB, prototyping, complex analysis on single machine.

8. **"Explain partitioning in Spark and how it affects performance"**
   - **Answer**: Data partitioning across nodes. Poor partitioning = data skew, slow performance. Use `.repartition()` for even distribution, `.partitionBy()` for storage optimization.

### **Data Architecture & Modeling**
9. **"Design a data warehouse schema for e-commerce analytics"**
   - **Your Answer**: Star schema with fact tables (orders, page_views) and dimension tables (customers, products, time). Reference your TrouveTout experience with 1M+ events/day.

10. **"Explain the difference between ETL and ELT"**
    - **Answer**: ETL transforms before loading (traditional), ELT loads raw data then transforms (modern cloud approach). ELT better for big data, schema flexibility.

### **Performance Optimization (Your Proven Impact)**
11. **"You reduced processing time by 30% at TrouveTout. How?"**
    - **Your Answer**: Optimized Spark configurations, implemented proper partitioning, used columnar storage (Parquet), added caching for frequently accessed data, optimized SQL queries.

12. **"How do you monitor and optimize data pipeline performance?"**
    - **Answer**: Use CloudWatch metrics, Grafana dashboards, Spark UI for job analysis, query profiling, cost monitoring, SLA tracking.

---

## 💾 SQL Exercises

### **Exercise 1: Window Functions & Analytics**
```sql
-- Scenario: E-commerce order analysis
-- Given tables: orders (order_id, customer_id, order_date, amount)
--               customers (customer_id, customer_name, region)

-- Question: Find customers with orders above their monthly average
WITH monthly_avg AS (
    SELECT 
        customer_id,
        DATE_TRUNC('month', order_date) as month,
        AVG(amount) OVER (PARTITION BY customer_id, DATE_TRUNC('month', order_date)) as avg_monthly_amount
    FROM orders
)
SELECT DISTINCT
    c.customer_name,
    o.order_date,
    o.amount,
    ma.avg_monthly_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN monthly_avg ma ON o.customer_id = ma.customer_id 
    AND DATE_TRUNC('month', o.order_date) = ma.month
WHERE o.amount > ma.avg_monthly_amount;
```

### **Exercise 2: Data Quality & Deduplication**
```sql
-- Question: Clean customer data with duplicates
-- Find and merge duplicate customers based on email similarity

WITH customer_ranks AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY created_date DESC
        ) as rn
    FROM customers
    WHERE email IS NOT NULL 
    AND email LIKE '%@%'
)
SELECT customer_id, customer_name, email, created_date
FROM customer_ranks 
WHERE rn = 1;
```

### **Exercise 3: Complex Aggregations**
```sql
-- Question: Calculate customer cohort retention rates
WITH first_purchase AS (
    SELECT 
        customer_id,
        MIN(order_date) as first_order_date
    FROM orders
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT 
        f.customer_id,
        f.first_order_date,
        DATE_TRUNC('month', o.order_date) as activity_month,
        DATE_DIFF('month', f.first_order_date, o.order_date) as months_since_first
    FROM first_purchase f
    JOIN orders o ON f.customer_id = o.customer_id
)
SELECT 
    DATE_TRUNC('month', first_order_date) as cohort_month,
    months_since_first,
    COUNT(DISTINCT customer_id) as active_customers,
    COUNT(DISTINCT customer_id) * 100.0 / 
        FIRST_VALUE(COUNT(DISTINCT customer_id)) OVER (
            PARTITION BY DATE_TRUNC('month', first_order_date) 
            ORDER BY months_since_first
        ) as retention_rate
FROM monthly_activity
GROUP BY cohort_month, months_since_first
ORDER BY cohort_month, months_since_first;
```

---

## 🐍 Python Data Manipulation Exercises

### **Exercise 1: Data Cleaning Pipeline**
```python
import pandas as pd
import numpy as np
from datetime import datetime

def clean_financial_data(df):
    """
    Clean financial data similar to your due-diligence tool
    """
    # Handle missing values
    df['revenue'] = df['revenue'].fillna(df['revenue'].median())
    
    # Standardize company names
    df['company_name'] = df['company_name'].str.strip().str.title()
    
    # Create financial health score
    df['debt_to_equity'] = df['total_debt'] / df['total_equity']
    df['current_ratio'] = df['current_assets'] / df['current_liabilities']
    
    # Scoring logic (similar to your automated scoring)
    conditions = [
        (df['debt_to_equity'] < 0.3) & (df['current_ratio'] > 2),
        (df['debt_to_equity'] < 0.5) & (df['current_ratio'] > 1.5),
        (df['debt_to_equity'] < 1.0) & (df['current_ratio'] > 1.0)
    ]
    choices = ['Excellent', 'Good', 'Average']
    df['financial_health'] = np.select(conditions, choices, default='Poor')
    
    return df

# Test with sample data
sample_data = {
    'company_name': [' Apple Inc ', 'microsoft corp', 'Google LLC'],
    'revenue': [100000, 50000, None],
    'total_debt': [10000, 15000, 8000],
    'total_equity': [50000, 30000, 40000],
    'current_assets': [30000, 25000, 35000],
    'current_liabilities': [15000, 20000, 15000]
}
df = pd.DataFrame(sample_data)
cleaned_df = clean_financial_data(df)
print(cleaned_df)
```

### **Exercise 2: PySpark Data Processing**
```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, avg, count, desc
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

def process_large_dataset(spark, input_path):
    """
    Process large dataset similar to your TrouveTout experience
    """
    # Read data (handles 1M+ records)
    df = spark.read.option("header", "true").csv(input_path)
    
    # Data quality checks
    df_clean = df.filter(col("user_id").isNotNull() & 
                        col("event_timestamp").isNotNull())
    
    # Feature engineering
    df_features = df_clean.withColumn(
        "hour_of_day", 
        hour(col("event_timestamp"))
    ).withColumn(
        "is_weekend",
        when(dayofweek(col("event_timestamp")).isin([1, 7]), 1).otherwise(0)
    )
    
    # Aggregations for analytics
    user_metrics = df_features.groupBy("user_id").agg(
        count("*").alias("total_events"),
        avg("session_duration").alias("avg_session_duration"),
        countDistinct("page_url").alias("unique_pages_visited")
    )
    
    # Partitioning for performance (your optimization technique)
    user_metrics.coalesce(10).write.mode("overwrite").partitionBy("date").parquet("output/user_metrics")
    
    return user_metrics

# Spark session setup
spark = SparkSession.builder.appName("DataProcessing").getOrCreate()
```

### **Exercise 3: API Data Ingestion**
```python
import requests
import pandas as pd
from typing import Dict, List
import time

class APIDataIngester:
    """
    Similar to your INSEE/DataGouv API ingestion
    """
    
    def __init__(self, base_url: str, rate_limit: float = 1.0):
        self.base_url = base_url
        self.rate_limit = rate_limit
        
    def fetch_company_data(self, company_ids: List[str]) -> pd.DataFrame:
        """
        Fetch company data with rate limiting and error handling
        """
        results = []
        
        for company_id in company_ids:
            try:
                response = requests.get(
                    f"{self.base_url}/companies/{company_id}",
                    timeout=30
                )
                response.raise_for_status()
                
                data = response.json()
                results.append({
                    'company_id': company_id,
                    'name': data.get('name'),
                    'sector': data.get('sector'),
                    'revenue': data.get('revenue'),
                    'employees': data.get('employees'),
                    'last_updated': data.get('last_updated')
                })
                
                time.sleep(self.rate_limit)  # Rate limiting
                
            except requests.exceptions.RequestException as e:
                print(f"Error fetching {company_id}: {e}")
                continue
                
        return pd.DataFrame(results)
    
    def validate_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Data validation similar to your quality checks
        """
        # Remove duplicates
        df = df.drop_duplicates(subset=['company_id'])
        
        # Validate data types
        df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')
        df['employees'] = pd.to_numeric(df['employees'], errors='coerce')
        
        # Filter out invalid records
        df = df[df['revenue'] > 0]
        
        return df
```

---

## 🏗️ Pipeline Architecture Examples

### **Pipeline 1: Real-time Financial Data Pipeline**
*Based on your due-diligence automation project*

```python
# Architecture Components:
"""
1. Data Ingestion Layer:
   - AWS Lambda → Triggered by EventBridge (daily)
   - APIs: INSEE, DataGouv, Financial Reports
   - Raw data → S3 (JSON format)

2. Processing Layer:
   - AWS Glue Jobs → Spark for 500K+ records
   - Data cleaning & transformation
   - Processed data → S3 (Parquet format)

3. Storage Layer:
   - S3 Data Lake → Raw & processed data
   - Redshift → Analytics-ready data
   - DynamoDB → Real-time scoring results

4. Analytics Layer:
   - Streamlit → Real-time dashboard
   - FastAPI → Scoring endpoint
   - Power BI → Executive reports

Why this architecture?
- Lambda: Serverless, cost-effective for scheduled tasks
- Glue: Managed Spark, scales automatically
- S3: Cheap storage, integrates with all AWS services
- EventBridge: Reliable scheduling and event routing
"""
```

### **Pipeline 2: E-commerce Event Streaming**
*Based on your TrouveTout experience*

```python
# Architecture Components:
"""
1. Real-time Ingestion:
   - Kafka → Stream user events (clicks, purchases)
   - Kafka Connect → Stream to S3 & PostgreSQL
   - Schema Registry → Event schema management

2. Batch Processing:
   - Airflow → Orchestrate daily ETL (1M+ events)
   - Spark → Process large datasets
   - dbt → Transform data in warehouse

3. Storage:
   - PostgreSQL → Transactional data
   - S3 → Event data lake
   - Snowflake → Analytics warehouse

4. Monitoring:
   - Grafana → Pipeline monitoring
   - Prometheus → Metrics collection
   - CloudWatch → AWS service monitoring

Why this architecture?
- Kafka: Handle high-volume real-time events
- Airflow: Complex workflow orchestration
- dbt: Version-controlled SQL transformations
- Mixed storage: Right tool for right data type
"""
```

### **Pipeline 3: ML-Driven Customer Analytics**
*Based on your Orange churn prediction project*

```python
# Architecture Components:
"""
1. Data Sources:
   - CRM System → Customer profiles
   - Usage Database → Service consumption
   - Support System → Interaction history

2. Data Processing:
   - Airflow → Daily customer data sync
   - Spark → Feature engineering (200K+ profiles)
   - MLflow → Model training & versioning

3. ML Pipeline:
   - AWS SageMaker → Model training
   - Model Registry → Version control
   - A/B Testing → Model performance comparison

4. Deployment:
   - AWS Lambda → Real-time predictions
   - Redshift → Batch scoring results
   - Tableau → Business intelligence

Why this architecture?
- Spark: Handle large-scale feature engineering
- MLflow: Track experiments and model versions
- SageMaker: Managed ML infrastructure
- Lambda: Low-latency real-time predictions
"""
```

---

## ⭐ STAR Method for CV Experiences

### **Experience 1: Due-Diligence Automation (Current Role)**

**Situation**: Cabinet de conseil needed to accelerate financial analysis process for investment decisions. Manual analysis took 8 hours per company dossier, creating bottleneck.

**Task**: Design and build automated pre-due-diligence tool to reduce analysis time while maintaining accuracy for financial health assessment.

**Action**: 
- Built real-time data pipeline ingesting from INSEE & DataGouv APIs plus financial reports
- Implemented Spark-based processing engine handling 500K+ daily entries
- Developed automated scoring algorithm for financial health assessment
- Created real-time web interface for instant results
- Used Python, Spark, Airflow, AWS (S3, Glue, Lambda), Docker

**Result**: 
- Reduced analysis time by 60% (from 8h to 3h per dossier)
- Processed 500K+ entries daily with 99.9% uptime
- Enabled faster investment decision-making
- Automated scoring system improved consistency across analysts

### **Experience 2: TrouveTout E-commerce Platform**

**Situation**: Fast-growing e-commerce startup needed scalable data architecture to handle increasing traffic and provide real-time analytics for business decisions.

**Task**: Design and implement end-to-end data infrastructure capable of processing 1M+ daily events with reliable monitoring and multi-environment deployment.

**Action**:
- Built robust ETL pipeline using Airflow with proactive monitoring
- Implemented scalable Django backend with complete CI/CD pipeline
- Set up automated deployment across Dev/Staging/Prod environments using IaC
- Optimized performance through proper partitioning and caching strategies
- Technologies: Python, Airflow, Django, PostgreSQL, Docker, AWS, GitHub Actions

**Result**:
- Successfully processed 1M+ events daily with 99.95% reliability
- Improved processing performance by 30% (4h to 2h45 per batch)
- Enabled real-time business analytics and decision-making
- Zero-downtime deployments across all environments

### **Experience 3: Orange B2B Customer Satisfaction**

**Situation**: Orange telecom was experiencing B2B customer churn and needed data-driven approach to identify at-risk customers and improve retention.

**Task**: Develop predictive model to identify churn risk and migrate existing analytics infrastructure to cloud for better scalability and cost optimization.

**Action**:
- Developed machine learning algorithm for churn prediction using customer behavior data
- Migrated complete analytics infrastructure to AWS (S3, Glue, Redshift)
- Processed and analyzed 200K+ customer profiles for risk segmentation
- Optimized cloud architecture for cost/performance balance
- Technologies: Python, SQL, AWS services, Spark, Machine Learning

**Result**:
- Improved churn prediction accuracy by 15%
- Successfully migrated to cloud with 40% cost reduction
- Identified high-risk customer segments enabling proactive retention
- Provided actionable insights for customer success team

### **Personal Project: Stock Market Analytics**

**Situation**: Wanted to create comprehensive financial analysis system to test algorithmic trading strategies with real market data.

**Task**: Build end-to-end pipeline for financial data ingestion, processing, prediction, and backtesting with proven ROI.

**Action**:
- Ingested 30 years of S&P 500 data (2M+ data points) via financial APIs
- Built serverless architecture using AWS Lambda, S3, EventBridge
- Developed real-time prediction dashboard with portfolio optimization
- Implemented comprehensive backtesting framework
- Technologies: Python, Pandas, AWS, Streamlit, MLflow

**Result**:
- Successfully backtested over 10-year period showing market-beating performance
- Created real-time dashboard with optimized portfolio strategies
- Demonstrated ability to handle large-scale financial data processing
- Available on GitHub: Stock-Market-Analysis-Strat1

---

## 📊 CV Analysis & Rating

### **Strengths (9/10)**
1. **Perfect Technical Stack Alignment**: Your skills match exactly what companies want
2. **Quantified Impact**: Every role shows measurable business results
3. **Full-Stack Data Engineer**: From ingestion to analytics - complete pipeline experience
4. **Cloud Expertise**: Strong AWS focus with multiple cloud certifications
5. **Recent & Relevant**: Current freelance work shows you're actively practicing

### **Areas for Enhancement**

#### **1. CV Structure Improvements**
- **Add "Key Achievements" section** at the top with your best metrics
- **Strengthen technical skills section** with proficiency levels
- **Add "Notable Projects" summary** before detailed experience

#### **2. Missing Keywords for ATS**
Add these trending keywords:
- "Real-time data streaming"
- "Data mesh architecture" 
- "DataOps practices"
- "Cost optimization"
- "Data governance"

#### **3. Enhanced Project Descriptions**
For each project, add:
- **Data volume processed**
- **Team size** (if applicable)
- **Timeline** for completion
- **Business KPIs** impacted

### **Recommended CV Updates**

```markdown
## Add This Section at Top:
**KEY ACHIEVEMENTS**
• Reduced financial analysis time by 60% through automated due-diligence pipeline
• Optimized data processing performance by 30% handling 1M+ daily events
• Improved ML model accuracy by 15% for customer churn prediction
• Successfully migrated enterprise analytics to cloud with 40% cost reduction

## Enhanced Technical Skills:
**Data Engineering** (Expert): Python, PySpark, Airflow, Kafka, dbt
**Cloud Platforms** (Expert): AWS (S3, Glue, Lambda, Redshift), GCP basics
**Data Storage** (Advanced): Snowflake, PostgreSQL, MongoDB, Databricks
**ML/Analytics** (Intermediate): MLflow, Scikit-learn, Streamlit, Power BI
```

### **Interview Readiness Score: 8.5/10**

**Strengths:**
- Technical depth matches job requirements
- Real quantifiable business impact
- Diverse industry experience (finance, telecom, e-commerce)
- Current hands-on experience

**Focus Areas:**
- Practice explaining complex architectures simply
- Prepare for system design questions
- Review data modeling best practices
- Brush up on cost optimization strategies

---

## 🚀 Final Interview Tips

### **Technical Deep-Dive Preparation**
1. **Be ready to whiteboard** a complete data pipeline architecture
2. **Know your numbers**: Exactly how you achieved those performance improvements
3. **Prepare for debugging scenarios**: "What if your Airflow DAG fails at 2 AM?"

### **Behavioral Interview Prep**
1. **Leadership examples**: Even as individual contributor, show initiative
2. **Problem-solving approach**: Walk through your systematic debugging process
3. **Communication skills**: Explain technical concepts to non-technical stakeholders

### **Questions to Ask Them**
1. "What does your current data architecture look like?"
2. "What are the biggest data challenges you're facing?"
3. "How do you handle data quality and governance?"
4. "What's the team structure and collaboration process?"

**You're well-positioned for senior data engineer roles. Your combination of technical skills, proven business impact, and recent hands-on experience makes you a strong candidate. Focus on confidently explaining your architecture decisions and quantified achievements.**