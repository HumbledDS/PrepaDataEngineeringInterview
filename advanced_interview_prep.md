# Advanced Data Engineer Interview Prep - Part 2
*Additional exercises, system design, and practice schedule*

---

## 🛠️ Additional Technology-Specific Exercises

### **Apache Kafka & Streaming**
*Essential for real-time data engineering roles*

#### **Exercise 1: Kafka Producer/Consumer Setup**
```python
from kafka import KafkaProducer, KafkaConsumer
import json
import time
from datetime import datetime

# Producer - E-commerce Events
class EcommerceEventProducer:
    def __init__(self, bootstrap_servers=['localhost:9092']):
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda x: json.dumps(x).encode('utf-8'),
            key_serializer=lambda x: x.encode('utf-8') if x else None
        )
    
    def send_user_event(self, user_id, event_type, product_id=None):
        event = {
            'user_id': user_id,
            'event_type': event_type,  # 'view', 'cart', 'purchase'
            'product_id': product_id,
            'timestamp': datetime.utcnow().isoformat(),
            'session_id': f"session_{user_id}_{int(time.time())}"
        }
        
        # Partition by user_id for ordering
        self.producer.send(
            topic='user_events',
            key=str(user_id),
            value=event
        )
        self.producer.flush()

# Consumer - Real-time Analytics
class RealTimeAnalyticsConsumer:
    def __init__(self, bootstrap_servers=['localhost:9092']):
        self.consumer = KafkaConsumer(
            'user_events',
            bootstrap_servers=bootstrap_servers,
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            group_id='analytics_group',
            enable_auto_commit=True
        )
        self.user_sessions = {}
    
    def process_events(self):
        for message in self.consumer:
            event = message.value
            user_id = event['user_id']
            
            # Track user session
            if user_id not in self.user_sessions:
                self.user_sessions[user_id] = {
                    'events': [],
                    'first_seen': event['timestamp']
                }
            
            self.user_sessions[user_id]['events'].append(event)
            
            # Trigger alerts for high-value customers
            if len(self.user_sessions[user_id]['events']) > 10:
                self.send_alert(f"High activity user: {user_id}")
    
    def send_alert(self, message):
        print(f"ALERT: {message}")

# Interview Question: "How would you handle exactly-once delivery?"
# Answer: Use Kafka transactions + idempotent consumers with unique message IDs
```

#### **Exercise 2: Kafka Streams Processing**
```python
# Using kafka-python for stream processing simulation
import json
from collections import defaultdict, deque
from datetime import datetime, timedelta

class StreamProcessor:
    def __init__(self, window_size_minutes=5):
        self.window_size = timedelta(minutes=window_size_minutes)
        self.event_windows = defaultdict(deque)
        
    def process_windowed_analytics(self, events):
        """
        Calculate real-time metrics in sliding windows
        Similar to your TrouveTout 1M+ events processing
        """
        current_time = datetime.utcnow()
        window_start = current_time - self.window_size
        
        # Clean old events
        for user_id in self.event_windows:
            while (self.event_windows[user_id] and 
                   datetime.fromisoformat(self.event_windows[user_id][0]['timestamp']) < window_start):
                self.event_windows[user_id].popleft()
        
        # Add new events
        for event in events:
            user_id = event['user_id']
            self.event_windows[user_id].append(event)
        
        # Calculate metrics
        metrics = {
            'active_users': len([uid for uid in self.event_windows if self.event_windows[uid]]),
            'total_events': sum(len(events) for events in self.event_windows.values()),
            'top_products': self.get_top_products()
        }
        
        return metrics
    
    def get_top_products(self):
        product_counts = defaultdict(int)
        for user_events in self.event_windows.values():
            for event in user_events:
                if event.get('product_id'):
                    product_counts[event['product_id']] += 1
        
        return sorted(product_counts.items(), key=lambda x: x[1], reverse=True)[:10]

# Interview Question: "How do you handle late-arriving data?"
# Answer: Use watermarks, grace periods, and separate late data handling pipelines
```

### **Databricks & Delta Lake**
*Critical for modern data lakehouse architecture*

#### **Exercise 3: Delta Lake Operations**
```python
from pyspark.sql import SparkSession
from delta.tables import DeltaTable
from pyspark.sql.functions import col, current_timestamp, when

# Initialize Spark with Delta
spark = SparkSession.builder \
    .appName("DeltaLakeDemo") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .getOrCreate()

class DeltaLakeProcessor:
    def __init__(self, spark_session):
        self.spark = spark_session
        
    def create_customer_table(self, data_path):
        """
        Create Delta table with schema evolution and time travel
        """
        # Initial customer data
        customer_df = self.spark.createDataFrame([
            (1, "John Doe", "john@email.com", "Premium", "2024-01-15"),
            (2, "Jane Smith", "jane@email.com", "Standard", "2024-02-10"),
            (3, "Bob Johnson", "bob@email.com", "Premium", "2024-03-05")
        ], ["customer_id", "name", "email", "tier", "signup_date"])
        
        # Write as Delta table
        customer_df.write.format("delta").mode("overwrite").save(f"{data_path}/customers")
        
        return f"{data_path}/customers"
    
    def upsert_customers(self, table_path, new_data):
        """
        Implement MERGE operation for customer updates
        Similar to your real-time scoring updates
        """
        delta_table = DeltaTable.forPath(self.spark, table_path)
        
        # New/updated customer data
        updates_df = self.spark.createDataFrame(new_data, 
            ["customer_id", "name", "email", "tier", "signup_date"])
        
        # MERGE operation
        delta_table.alias("customers") \
            .merge(
                updates_df.alias("updates"),
                "customers.customer_id = updates.customer_id"
            ) \
            .whenMatchedUpdate(set={
                "tier": "updates.tier",
                "email": "updates.email",
                "last_updated": current_timestamp()
            }) \
            .whenNotMatchedInsert(values={
                "customer_id": "updates.customer_id",
                "name": "updates.name", 
                "email": "updates.email",
                "tier": "updates.tier",
                "signup_date": "updates.signup_date",
                "last_updated": current_timestamp()
            }) \
            .execute()
    
    def time_travel_analysis(self, table_path):
        """
        Use Delta Lake time travel for data lineage
        """
        # Current version
        current_df = self.spark.read.format("delta").load(table_path)
        
        # Previous version (useful for debugging)
        previous_df = self.spark.read.format("delta") \
            .option("versionAsOf", 1) \
            .load(table_path)
        
        # Compare versions
        current_count = current_df.count()
        previous_count = previous_df.count()
        
        print(f"Current version: {current_count} records")
        print(f"Previous version: {previous_count} records")
        print(f"Change: {current_count - previous_count} records")
        
        return current_df, previous_df

# Interview Question: "What are the benefits of Delta Lake over Parquet?"
# Answer: ACID transactions, time travel, schema evolution, DML operations, better performance
```

### **Terraform & Infrastructure as Code**
*Essential for cloud data engineering*

#### **Exercise 4: AWS Data Pipeline Infrastructure**
```hcl
# terraform/main.tf
# Based on your AWS expertise and pipeline architecture

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# S3 Bucket for Data Lake
resource "aws_s3_bucket" "data_lake" {
  bucket = "${var.project_name}-data-lake-${random_string.suffix.result}"
}

resource "aws_s3_bucket_versioning" "data_lake_versioning" {
  bucket = aws_s3_bucket.data_lake.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Separate buckets for different data zones
resource "aws_s3_bucket" "raw_data" {
  bucket = "${var.project_name}-raw-data-${random_string.suffix.result}"
}

resource "aws_s3_bucket" "processed_data" {
  bucket = "${var.project_name}-processed-data-${random_string.suffix.result}"
}

# Glue Data Catalog Database
resource "aws_glue_catalog_database" "main" {
  name = "${var.project_name}_catalog"
  description = "Main data catalog for ${var.project_name}"
}

# Glue ETL Job
resource "aws_glue_job" "etl_job" {
  name     = "${var.project_name}-etl-job"
  role_arn = aws_iam_role.glue_role.arn

  command {
    script_location = "s3://${aws_s3_bucket.scripts.bucket}/etl_script.py"
    python_version  = "3"
  }

  default_arguments = {
    "--TempDir"                = "s3://${aws_s3_bucket.temp.bucket}/temp/"
    "--job-bookmark-option"    = "job-bookmark-enable"
    "--enable-metrics"         = "true"
    "--enable-continuous-cloudwatch-log" = "true"
  }

  max_retries = 1
  timeout     = 60
  glue_version = "4.0"

  execution_property {
    max_concurrent_runs = 2
  }
}

# Lambda for real-time processing
resource "aws_lambda_function" "data_processor" {
  filename         = "lambda_function.zip"
  function_name    = "${var.project_name}-data-processor"
  role            = aws_iam_role.lambda_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.9"
  timeout         = 300

  environment {
    variables = {
      RAW_BUCKET = aws_s3_bucket.raw_data.bucket
      PROCESSED_BUCKET = aws_s3_bucket.processed_data.bucket
      GLUE_DATABASE = aws_glue_catalog_database.main.name
    }
  }
}

# EventBridge for scheduling
resource "aws_cloudwatch_event_rule" "daily_etl" {
  name                = "${var.project_name}-daily-etl"
  description         = "Trigger ETL job daily"
  schedule_expression = "cron(0 2 * * ? *)"  # 2 AM daily
}

resource "aws_cloudwatch_event_target" "glue_target" {
  rule      = aws_cloudwatch_event_rule.daily_etl.name
  target_id = "GlueJobTarget"
  arn       = aws_glue_job.etl_job.arn
  role_arn  = aws_iam_role.eventbridge_role.arn
}

# Variables
variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "financial-analytics"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "eu-west-1"
}

# Outputs
output "data_lake_bucket" {
  value = aws_s3_bucket.data_lake.bucket
}

output "glue_job_name" {
  value = aws_glue_job.etl_job.name
}
```

### **dbt (Data Build Tool)**
*Modern SQL transformations*

#### **Exercise 5: dbt Models for Analytics**
```sql
-- models/staging/stg_orders.sql
-- Clean and standardize raw order data

{{ config(materialized='view') }}

WITH source_data AS (
    SELECT * FROM {{ source('raw', 'orders') }}
),

cleaned_orders AS (
    SELECT
        order_id,
        customer_id,
        CAST(order_date AS DATE) AS order_date,
        CAST(order_amount AS DECIMAL(10,2)) AS order_amount,
        order_status,
        LOWER(TRIM(product_category)) AS product_category,
        created_at,
        updated_at
    FROM source_data
    WHERE order_id IS NOT NULL
      AND customer_id IS NOT NULL
      AND order_amount > 0
)

SELECT * FROM cleaned_orders

-- models/marts/dim_customers.sql
-- Customer dimension table

{{ config(materialized='table') }}

WITH customer_orders AS (
    SELECT
        customer_id,
        MIN(order_date) AS first_order_date,
        MAX(order_date) AS last_order_date,
        COUNT(*) AS total_orders,
        SUM(order_amount) AS total_spent,
        AVG(order_amount) AS avg_order_value
    FROM {{ ref('stg_orders') }}
    GROUP BY customer_id
),

customer_segments AS (
    SELECT
        *,
        CASE 
            WHEN total_spent >= 1000 THEN 'VIP'
            WHEN total_spent >= 500 THEN 'Premium'
            WHEN total_spent >= 100 THEN 'Standard'
            ELSE 'Bronze'
        END AS customer_segment,
        
        CASE
            WHEN last_order_date >= CURRENT_DATE - INTERVAL '30 days' THEN 'Active'
            WHEN last_order_date >= CURRENT_DATE - INTERVAL '90 days' THEN 'At Risk'
            ELSE 'Churned'
        END AS customer_status
        
    FROM customer_orders
)

SELECT * FROM customer_segments

-- models/marts/fact_daily_sales.sql
-- Daily sales fact table

{{ config(
    materialized='incremental',
    unique_key='sales_date'
) }}

SELECT
    order_date AS sales_date,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    SUM(order_amount) AS total_revenue,
    AVG(order_amount) AS avg_order_value,
    SUM(CASE WHEN order_status = 'completed' THEN order_amount ELSE 0 END) AS completed_revenue
FROM {{ ref('stg_orders') }}
{% if is_incremental() %}
    WHERE order_date > (SELECT MAX(sales_date) FROM {{ this }})
{% endif %}
GROUP BY order_date

-- tests/assert_positive_revenue.sql
-- Data quality test
SELECT *
FROM {{ ref('fact_daily_sales') }}
WHERE total_revenue < 0
```

---

## 🏗️ System Design Questions for Senior Roles

### **System Design 1: Real-Time Fraud Detection Pipeline**
*30-minute interview question*

**Scenario**: "Design a real-time fraud detection system for a financial services company processing 10M transactions/day with <100ms response time requirement."

#### **Your Approach:**
```
1. REQUIREMENTS GATHERING (5 min)
   - Scale: 10M transactions/day = ~115 TPS
   - Latency: <100ms response time
   - Accuracy: High precision to minimize false positives
   - Availability: 99.99% uptime required

2. HIGH-LEVEL ARCHITECTURE (10 min)
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │   Banking   │───▶│   Kafka     │───▶│  Stream     │
   │   System    │    │  (Events)   │    │ Processing  │
   └─────────────┘    └─────────────┘    └─────────────┘
                              │                   │
                              ▼                   ▼
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │  Historical │    │   Feature   │    │   ML Model  │
   │    Data     │───▶│   Store     │───▶│  (Real-time)│
   └─────────────┘    └─────────────┘    └─────────────┘
                                                  │
                                                  ▼
                              ┌─────────────────────────────┐
                              │    Response (Approve/Deny)   │
                              └─────────────────────────────┘

3. DETAILED COMPONENTS (10 min)
   - Ingestion: Kafka for transaction events
   - Stream Processing: Kafka Streams or Flink
   - Feature Store: Redis for real-time features
   - ML Model: Lightweight model (Random Forest/XGBoost)
   - Storage: Cassandra for transaction history
   - Monitoring: Grafana + Prometheus

4. TRADE-OFFS & SCALING (5 min)
   - CAP Theorem: Choose AP (Availability + Partition tolerance)
   - Caching: Redis for frequently accessed customer data
   - Model Updates: Blue/green deployment for model updates
   - Fallback: Rule-based system if ML model fails
```

**Interview Tips:**
- Start with clarifying questions
- Draw the architecture on whiteboard
- Discuss trade-offs (latency vs accuracy)
- Mention monitoring and alerting
- Consider edge cases (network partitions, model failures)

### **System Design 2: Data Warehouse Migration**
*45-minute interview question*

**Scenario**: "Your company needs to migrate from on-premise Oracle data warehouse to cloud. 500TB of data, 200+ ETL jobs, minimal downtime."

#### **Your Migration Strategy:**
```
1. ASSESSMENT PHASE (Week 1-2)
   - Data inventory and dependencies mapping
   - ETL job complexity analysis
   - Performance baseline establishment
   - Cost estimation (current vs cloud)

2. ARCHITECTURE DESIGN (Week 3-4)
   Target Architecture:
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │  Source     │───▶│   AWS DMS   │───▶│  S3 Data    │
   │  Systems    │    │ (CDC)       │    │   Lake      │
   └─────────────┘    └─────────────┘    └─────────────┘
                              │                   │
                              ▼                   ▼
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │  Redshift   │◄───│    Glue     │◄───│  Historical │
   │(Data Warehouse)│  │   (ETL)     │    │    Data     │
   └─────────────┘    └─────────────┘    └─────────────┘

3. MIGRATION PHASES
   Phase 1: Infrastructure Setup (Week 5-6)
   - Set up AWS accounts and networking
   - Deploy Redshift cluster with appropriate sizing
   - Set up S3 buckets with proper partitioning
   
   Phase 2: Data Migration (Week 7-10)
   - Historical data: AWS DataSync for initial load
   - Incremental data: DMS with CDC
   - Validation: Row counts, checksums, data quality tests
   
   Phase 3: ETL Migration (Week 11-14)
   - Convert stored procedures to Glue/dbt
   - Implement new scheduling with Airflow
   - Performance testing and optimization
   
   Phase 4: Cutover (Week 15-16)
   - Parallel run validation
   - DNS switch and application updates
   - Rollback plan ready

4. RISK MITIGATION
   - Parallel systems during transition
   - Comprehensive testing environment
   - Data validation at every step
   - Performance monitoring and alerting
```

### **System Design 3: Multi-Tenant SaaS Analytics Platform**
*Advanced system design question*

**Scenario**: "Design analytics platform for SaaS company with 1000+ customers, each with different data schemas and security requirements."

#### **Your Architecture:**
```
1. MULTI-TENANCY STRATEGY
   Option A: Shared Database + Row-Level Security
   Option B: Database Per Tenant (Chosen for isolation)
   Option C: Hybrid Approach
   
   Chosen: Database per tenant for security + shared compute

2. ARCHITECTURE OVERVIEW
   ┌─────────────────────────────────────────────────────┐
   │                   API Gateway                        │
   │              (Authentication/Routing)                │
   └─────────────────┬───────────────────────────────────┘
                     │
   ┌─────────────────▼───────────────────────────────────┐
   │              Metadata Service                        │
   │         (Tenant Config, Schema Registry)             │
   └─────────────────┬───────────────────────────────────┘
                     │
   ┌─────────────────▼───────────────────────────────────┐
   │              Data Processing Layer                   │
   │    ┌──────────┐  ┌──────────┐  ┌──────────┐       │
   │    │Tenant A  │  │Tenant B  │  │Tenant C  │  ...  │
   │    │Database  │  │Database  │  │Database  │       │
   │    └──────────┘  └──────────┘  └──────────┘       │
   └─────────────────────────────────────────────────────┘
                     │
   ┌─────────────────▼───────────────────────────────────┐
   │              Analytics Engine                        │
   │        (Spark Cluster with Dynamic Allocation)      │
   └─────────────────────────────────────────────────────┘

3. KEY COMPONENTS
   - Tenant Isolation: Kubernetes namespaces + network policies
   - Data Storage: PostgreSQL per tenant + S3 for big data
   - Processing: Spark with dynamic resource allocation
   - Caching: Redis cluster with tenant-based partitioning
   - Monitoring: Per-tenant dashboards and alerting

4. SCALING CONSIDERATIONS
   - Auto-scaling based on tenant usage
   - Resource quotas per tenant tier
   - Cross-tenant query optimization
   - Cost allocation and billing integration
```

---

## 📅 30-Day Practice Interview Schedule

### **Week 1: Foundation Building**

#### **Monday - Technical Fundamentals**
- **Morning (9-10 AM)**: Review SQL exercises from guide
- **Evening (7-8 PM)**: Practice Python data manipulation problems

#### **Tuesday - System Design Basics**
- **Morning (9-10 AM)**: Study system design fundamentals
- **Evening (7-8 PM)**: Practice drawing simple architectures

#### **Wednesday - AWS Deep Dive**
- **Morning (9-10 AM)**: Review AWS services (S3, Glue, Lambda, Redshift)
- **Evening (7-8 PM)**: Practice Terraform exercises

#### **Thursday - Pipeline Architecture**
- **Morning (9-10 AM)**: Review your actual project architectures
- **Evening (7-8 PM)**: Practice explaining trade-offs

#### **Friday - Mock Interview #1**
- **Morning (9-11 AM)**: Full technical interview simulation
- **Topics**: SQL + Python + Basic system design
- **Self-record and review**

#### **Weekend - Behavioral Prep**
- **Saturday**: Practice STAR method responses
- **Sunday**: Prepare questions to ask interviewers

---

### **Week 2: Advanced Technical Skills**

#### **Monday - Streaming & Real-time**
- **Morning (9-10 AM)**: Kafka exercises and concepts
- **Evening (7-8 PM)**: Practice explaining streaming architectures

#### **Tuesday - Data Modeling**
- **Morning (9-10 AM)**: Dimensional modeling review
- **Evening (7-8 PM)**: dbt exercises and best practices

#### **Wednesday - Performance Optimization**
- **Morning (9-10 AM)**: Spark optimization techniques
- **Evening (7-8 PM)**: Database performance tuning

#### **Thursday - MLOps & DataOps**
- **Morning (9-10 AM)**: MLflow and model deployment
- **Evening (7-8 PM)**: CI/CD for data pipelines

#### **Friday - Mock Interview #2**
- **Morning (9-11 AM)**: Advanced technical interview
- **Topics**: System design + Streaming + Performance optimization
- **Get feedback from a colleague or mentor**

#### **Weekend - Real Applications**
- **Saturday**: Apply to 10 positions
- **Sunday**: Connect with 10 recruiters on LinkedIn

---

### **Week 3: System Design Mastery**

#### **Monday - Large Scale Systems**
- **Morning (9-10 AM)**: Study distributed systems concepts
- **Evening (7-8 PM)**: Practice fraud detection system design

#### **Tuesday - Data Warehouse Design**
- **Morning (9-10 AM)**: Review OLAP vs OLTP concepts
- **Evening (7-8 PM)**: Practice migration system design

#### **Wednesday - Multi-tenant Architecture**
- **Morning (9-10 AM)**: Study SaaS architecture patterns
- **Evening (7-8 PM)**: Practice multi-tenant system design

#### **Thursday - Cost Optimization**
- **Morning (9-10 AM)**: AWS cost optimization strategies
- **Evening (7-8 PM)**: Practice explaining cost-performance trade-offs

#### **Friday - Mock Interview #3**
- **Morning (9-11 AM)**: Senior-level system design interview
- **Topics**: Complex system design + Trade-off discussions
- **Record and analyze weak points**

#### **Weekend - Application Blitz**
- **Saturday**: Apply to 15 positions
- **Sunday**: Follow up on previous applications

---

### **Week 4: Interview Ready**

#### **Monday - Industry-Specific Prep**
- **Morning (9-10 AM)**: Fintech data challenges (your strength)
- **Evening (7-8 PM)**: E-commerce analytics patterns

#### **Tuesday - Communication Skills**
- **Morning (9-10 AM)**: Practice explaining technical concepts simply
- **Evening (7-8 PM)**: Record yourself explaining your projects

#### **Wednesday - Debugging Scenarios**
- **Morning (9-10 AM)**: Practice troubleshooting data pipeline issues
- **Evening (7-8 PM)**: Prepare for "tell me about a time you fixed..." questions

#### **Thursday - Final Prep**
- **Morning (9-10 AM)**: Review all STAR responses
- **Evening (7-8 PM)**: Prepare questions for different company types

#### **Friday - Mock Interview #4**
- **Morning (9-11 AM)**: Complete interview simulation
- **Topics**: All areas combined - 45 min technical + 15 min behavioral
- **Treat as final exam**

#### **Weekend - Ready to Interview**
- **Saturday**: Schedule real interviews for next week
- **Sunday**: Relax and prepare mentally

---

## 📊 Progress Tracking Checklist

### **Technical Skills Confidence (Rate 1-10 daily)**
```
□ SQL Complex Queries: ___/10
□ Python Data Processing: ___/10  
□ System Architecture Design: ___/10
□ AWS Services Explanation: ___/10
□ Performance Optimization: ___/10
□ Streaming Data Concepts: ___/10
□ Data Modeling: ___/10
```

### **Interview Skills Progress**
```
□ Can explain projects confidently (2 min each)
□ Can draw system architectures quickly
□ Can handle follow-up technical questions
□ Can discuss trade-offs clearly
□ Can ask intelligent questions
□ Can recover from mistakes gracefully
```

### **Application Metrics**
```
Week 1: ___ applications sent
Week 2: ___ applications sent  
Week 3: ___ applications sent
Week 4: ___ applications sent
Total interviews scheduled: ___
```

---

## 🎯 Success Metrics & Goals

### **Week 1 Goals**
- Complete all SQL exercises successfully
- Explain your 3 main projects in under 5 minutes total
- Draw basic pipeline architecture from memory

### **Week 2 Goals**  
- Handle streaming data questions confidently
- Explain performance optimizations with specific examples
- Get positive feedback on mock interview

### **Week 3 Goals**
- Design complex systems in 30 minutes
- Discuss trade-offs for different architectural choices
- Schedule at least 3 real interviews

### **Week 4 Goals**
- Handle any technical question with confidence
- Communicate clearly with both technical and non-technical audiences
- Feel ready to accept the right offer

**Remember**: You already have the experience and skills. This schedule just helps you articulate them clearly and handle any question they throw at you. Your quantified achievements (60% time reduction, 30% performance improvement, 1M+ events processed) are exactly what companies want to hear.

Focus on confidence and clear communication - you've got this! 🚀