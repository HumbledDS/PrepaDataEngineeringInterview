"""
System Design Exercise: Real-Time Data Lake Analytics Platform
============================================================

This exercise focuses on designing a real-time data lake analytics platform
that can handle streaming data ingestion, processing, and interactive analytics
for a large-scale e-commerce platform.

Scenario: You're designing a real-time analytics platform for an e-commerce
company that needs to process 100M+ events per day and provide sub-second
query response times for business intelligence dashboards.

"""

import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time
from datetime import datetime, timedelta
import random

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataFormat(Enum):
    JSON = "json"
    AVRO = "avro"
    PARQUET = "parquet"
    DELTA = "delta"

class StorageTier(Enum):
    HOT = "hot"      # SSD, fast access
    WARM = "warm"    # HDD, moderate access
    COLD = "cold"    # Object storage, archive

@dataclass
class DataEvent:
    event_id: str
    timestamp: datetime
    event_type: str
    user_id: str
    session_id: str
    payload: Dict[str, Any]
    source: str
    partition_key: str

@dataclass
class QueryRequest:
    query_id: str
    sql: str
    user_id: str
    priority: int
    timeout: int
    created_at: datetime

def exercise_1_data_lake_architecture():
    """
    Exercise 1: Design Real-Time Data Lake Architecture
    
    Requirements:
    - Handle 100M+ events per day
    - Sub-second query response times
    - Support both batch and streaming processing
    - Multi-tenant data isolation
    - Cost-effective storage with performance
    """
    
    print("=== Exercise 1: Real-Time Data Lake Architecture ===\n")
    
    # Architecture layers
    architecture_layers = {
        "ingestion_layer": {
            "components": [
                "API Gateway for real-time events",
                "Kafka clusters for event streaming",
                "CDC connectors for database changes",
                "Batch file processors"
            ],
            "technologies": ["Kafka", "Kinesis", "Flink", "Debezium"]
        },
        "storage_layer": {
            "components": [
                "Hot storage (SSD) for recent data",
                "Warm storage (HDD) for historical data",
                "Cold storage (S3) for archival data",
                "Metadata catalog and schema registry"
            ],
            "technologies": ["Delta Lake", "Iceberg", "Hudi", "S3", "HDFS"]
        },
        "processing_layer": {
            "components": [
                "Stream processing engine",
                "Batch processing engine",
                "Interactive query engine",
                "ML model serving"
            ],
            "technologies": ["Spark Streaming", "Flink", "Presto", "Trino"]
        },
        "serving_layer": {
            "components": [
                "Query optimization engine",
                "Result caching layer",
                "API gateway for queries",
                "Dashboard and visualization tools"
            ],
            "technologies": ["Presto", "Trino", "Redis", "Grafana"]
        }
    }
    
    print("Data Lake Architecture Layers:")
    for layer, details in architecture_layers.items():
        print(f"\n{layer.replace('_', ' ').title()}:")
        print("  Components:")
        for component in details["components"]:
            print(f"    - {component}")
        print("  Technologies:")
        for tech in details["technologies"]:
            print(f"    - {tech}")
    
    return architecture_layers

def exercise_2_streaming_data_ingestion():
    """
    Exercise 2: Design Streaming Data Ingestion Pipeline
    
    Implement:
    - High-throughput event ingestion
    - Schema validation and evolution
    - Data quality checks
    - Partitioning and bucketing strategies
    - Dead letter queue for failed events
    """
    
    print("\n=== Exercise 2: Streaming Data Ingestion Pipeline ===\n")
    
    # Event types and volumes
    event_types = {
        "page_view": {
            "volume_per_second": 5000,
            "data_size": "2KB",
            "priority": "normal",
            "retention_days": 90
        },
        "product_view": {
            "volume_per_second": 3000,
            "data_size": "3KB",
            "priority": "high",
            "retention_days": 365
        },
        "add_to_cart": {
            "volume_per_second": 1000,
            "data_size": "4KB",
            "priority": "high",
            "retention_days": 365
        },
        "purchase": {
            "volume_per_second": 100,
            "data_size": "8KB",
            "priority": "critical",
            "retention_days": 2555  # 7 years
        },
        "user_login": {
            "volume_per_second": 500,
            "data_size": "1KB",
            "priority": "normal",
            "retention_days": 365
        }
    }
    
    print("Event Types and Processing Requirements:")
    total_events_per_second = 0
    for event_type, config in event_types.items():
        print(f"\n{event_type.replace('_', ' ').title()}:")
        for key, value in config.items():
            print(f"  {key}: {value}")
        total_events_per_second += config["volume_per_second"]
    
    print(f"\nTotal Events per Second: {total_events_per_second:,}")
    print(f"Total Events per Day: {total_events_per_second * 86400:,}")
    
    # Partitioning strategy
    partitioning_strategy = {
        "primary_partition": "date (YYYY-MM-DD)",
        "secondary_partition": "hour (HH)",
        "bucketing": "user_id (mod 100)",
        "file_size_target": "128MB",
        "compression": "Snappy",
        "format": "Delta Lake"
    }
    
    print("\nPartitioning Strategy:")
    for key, value in partitioning_strategy.items():
        print(f"  {key}: {value}")
    
    return event_types, partitioning_strategy

def exercise_3_storage_optimization():
    """
    Exercise 3: Design Storage Optimization and Data Lifecycle
    
    Implement:
    - Multi-tier storage strategy
    - Data compression and encoding
    - Partition pruning and predicate pushdown
    - Data lifecycle management
    - Cost optimization strategies
    """
    
    print("\n=== Exercise 3: Storage Optimization and Data Lifecycle ===\n")
    
    # Storage tiers configuration
    storage_tiers = {
        "hot": {
            "storage_type": "SSD",
            "retention_days": 7,
            "compression": "Snappy",
            "cost_per_gb_month": 0.25,
            "access_pattern": "Random access, high frequency"
        },
        "warm": {
            "storage_type": "HDD",
            "retention_days": 90,
            "compression": "Gzip",
            "cost_per_gb_month": 0.05,
            "access_pattern": "Sequential access, moderate frequency"
        },
        "cold": {
            "storage_type": "Object Storage (S3)",
            "retention_days": 2555,
            "compression": "Zstandard",
            "cost_per_gb_month": 0.01,
            "access_pattern": "Batch access, low frequency"
        }
    }
    
    print("Storage Tiers Configuration:")
    for tier, config in storage_tiers.items():
        print(f"\n{tier.upper()} Storage:")
        for key, value in config.items():
            print(f"  {key}: {value}")
    
    # Data lifecycle policies
    lifecycle_policies = {
        "data_ingestion": {
            "hot_storage": "0-7 days",
            "warm_storage": "8-90 days",
            "cold_storage": "91+ days"
        },
        "compression_evolution": {
            "hot": "Snappy (fast compression/decompression)",
            "warm": "Gzip (good compression ratio)",
            "cold": "Zstandard (best compression ratio)"
        },
        "partition_evolution": {
            "daily_partitions": "Keep for 90 days",
            "monthly_partitions": "Keep for 1 year",
            "yearly_partitions": "Keep for 7 years"
        }
    }
    
    print("\nData Lifecycle Policies:")
    for policy, config in lifecycle_policies.items():
        print(f"\n{policy.replace('_', ' ').title()}:")
        if isinstance(config, dict):
            for key, value in config.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {config}")
    
    return storage_tiers, lifecycle_policies

def exercise_4_query_optimization():
    """
    Exercise 4: Design Query Optimization and Caching
    
    Implement:
    - Query planning and optimization
    - Result caching strategies
    - Materialized views and pre-aggregations
    - Query routing and load balancing
    - Performance monitoring and tuning
    """
    
    print("\n=== Exercise 4: Query Optimization and Caching ===\n")
    
    # Query types and optimization strategies
    query_categories = {
        "real_time_dashboard": {
            "response_time_target": "< 100ms",
            "optimization_strategies": [
                "Materialized views for common aggregations",
                "Result caching with TTL",
                "Partition pruning",
                "Columnar storage optimization"
            ],
            "cache_strategy": "Redis with 5-minute TTL"
        },
        "ad_hoc_analytics": {
            "response_time_target": "< 5 seconds",
            "optimization_strategies": [
                "Query result caching",
                "Intelligent partition scanning",
                "Dynamic resource allocation",
                "Query queuing and prioritization"
            ],
            "cache_strategy": "Distributed cache with 1-hour TTL"
        },
        "batch_reporting": {
            "response_time_target": "< 30 minutes",
            "optimization_strategies": [
                "Background job scheduling",
                "Incremental processing",
                "Resource reservation",
                "Parallel execution"
            ],
            "cache_strategy": "Persistent storage with daily refresh"
        }
    }
    
    print("Query Categories and Optimization Strategies:")
    for category, config in query_categories.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        print(f"  Response Time Target: {config['response_time_target']}")
        print("  Optimization Strategies:")
        for strategy in config["optimization_strategies"]:
            print(f"    - {strategy}")
        print(f"  Cache Strategy: {config['cache_strategy']}")
    
    # Materialized views strategy
    materialized_views = {
        "daily_user_metrics": {
            "refresh_frequency": "Every hour",
            "query_pattern": "SELECT date, user_id, COUNT(*) FROM events GROUP BY date, user_id",
            "storage_cost": "Medium",
            "query_benefit": "High"
        },
        "product_performance": {
            "refresh_frequency": "Every 6 hours",
            "query_pattern": "SELECT product_id, SUM(revenue), COUNT(orders) FROM purchases GROUP BY product_id",
            "storage_cost": "Low",
            "query_benefit": "High"
        },
        "customer_segments": {
            "refresh_frequency": "Daily",
            "query_pattern": "SELECT segment, COUNT(*), AVG(lifetime_value) FROM customers GROUP BY segment",
            "storage_cost": "Low",
            "query_benefit": "Medium"
        }
    }
    
    print("\nMaterialized Views Strategy:")
    for view, config in materialized_views.items():
        print(f"\n{view.replace('_', ' ').title()}:")
        for key, value in config.items():
            print(f"  {key}: {value}")
    
    return query_categories, materialized_views

def exercise_5_scalability_and_performance():
    """
    Exercise 5: Design for Scalability and Performance
    
    Implement:
    - Horizontal scaling of compute resources
    - Load balancing and query distribution
    - Resource isolation and quotas
    - Performance monitoring and alerting
    - Auto-scaling based on demand
    """
    
    print("\n=== Exercise 5: Scalability and Performance ===\n")
    
    # Scaling configuration
    scaling_config = {
        "compute_clusters": {
            "query_cluster": {
                "min_nodes": 10,
                "max_nodes": 100,
                "node_type": "r5.2xlarge (8 vCPU, 64GB RAM)",
                "auto_scaling": True,
                "scale_up_threshold": "CPU > 70% for 5 minutes",
                "scale_down_threshold": "CPU < 30% for 15 minutes"
            },
            "processing_cluster": {
                "min_nodes": 20,
                "max_nodes": 200,
                "node_type": "r5.4xlarge (16 vCPU, 128GB RAM)",
                "auto_scaling": True,
                "scale_up_threshold": "Queue depth > 1000",
                "scale_down_threshold": "Queue depth < 100"
            }
        },
        "load_balancing": {
            "algorithm": "Least loaded + Round robin",
            "health_check_interval": "30 seconds",
            "session_affinity": False,
            "failover_strategy": "Active-passive with automatic failover"
        },
        "resource_quotas": {
            "per_user_query_limit": "10 concurrent queries",
            "per_query_timeout": "5 minutes",
            "per_query_memory_limit": "8GB",
            "daily_query_quota": "1000 queries per user"
        }
    }
    
    print("Scaling and Performance Configuration:")
    for category, config in scaling_config.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        if isinstance(config, dict):
            for key, value in config.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {config}")
    
    # Performance SLAs
    performance_slas = {
        "query_response_times": {
            "simple_queries": "< 100ms (95th percentile)",
            "complex_queries": "< 5 seconds (95th percentile)",
            "batch_queries": "< 30 minutes (95th percentile)"
        },
        "system_availability": {
            "uptime": "99.9%",
            "planned_maintenance": "< 4 hours per month",
            "recovery_time_objective": "< 15 minutes"
        },
        "data_freshness": {
            "real_time_data": "< 1 minute lag",
            "batch_data": "< 1 hour lag",
            "historical_data": "< 24 hours lag"
        }
    }
    
    print("\nPerformance SLAs:")
    for sla, config in performance_slas.items():
        print(f"\n{sla.replace('_', ' ').title()}:")
        for key, value in config.items():
            print(f"  {key}: {value}")
    
    return scaling_config, performance_slas

def exercise_6_monitoring_and_observability():
    """
    Exercise 6: Implement Monitoring and Observability
    
    Design a comprehensive monitoring system for:
    - Query performance and SLAs
    - System resource utilization
    - Data quality and freshness
    - Cost tracking and optimization
    - Alerting and incident response
    """
    
    print("\n=== Exercise 6: Monitoring and Observability ===\n")
    
    # Monitoring architecture
    monitoring_components = {
        "metrics_collection": {
            "system_metrics": ["Prometheus", "Node Exporter", "cAdvisor"],
            "application_metrics": ["Custom metrics", "Business KPIs", "Query performance"],
            "infrastructure_metrics": ["CloudWatch", "Datadog", "New Relic"]
        },
        "distributed_tracing": {
            "trace_collection": "Jaeger",
            "instrumentation": "OpenTelemetry",
            "correlation": "Request ID propagation",
            "sampling": "100% for errors, 10% for successful requests"
        },
        "logging": {
            "log_collection": "Fluentd",
            "log_storage": "Elasticsearch",
            "log_analysis": "Kibana",
            "log_retention": "90 days for application logs, 7 years for audit logs"
        },
        "alerting": {
            "alert_manager": "Prometheus AlertManager",
            "notification_channels": ["Slack", "PagerDuty", "Email"],
            "escalation_policies": "5-minute response for critical, 30-minute for warning",
            "on_call_rotation": "24/7 coverage with 8-hour shifts"
        }
    }
    
    print("Monitoring and Observability Components:")
    for component, tools in monitoring_components.items():
        print(f"\n{component.replace('_', ' ').title()}:")
        if isinstance(tools, dict):
            for key, value in tools.items():
                print(f"  {key}: {value}")
        else:
            for tool in tools:
                print(f"  - {tool}")
    
    # Key performance indicators
    kpis = {
        "query_performance": [
            "Query response time (p50, p95, p99)",
            "Query success rate",
            "Query timeout rate",
            "Concurrent query count"
        ],
        "system_health": [
            "CPU and memory utilization",
            "Disk I/O and network throughput",
            "Queue depth and processing rate",
            "Error rates and failure counts"
        ],
        "data_quality": [
            "Data freshness (lag from source)",
            "Data completeness and accuracy",
            "Schema validation failures",
            "Duplicate record counts"
        ],
        "cost_metrics": [
            "Storage cost per GB per month",
            "Compute cost per query",
            "Network egress costs",
            "Total cost of ownership"
        ]
    }
    
    print("\nKey Performance Indicators:")
    for category, metrics in kpis.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for metric in metrics:
            print(f"  - {metric}")
    
    return monitoring_components, kpis

def main():
    """Run all real-time data lake analytics system design exercises"""
    print("Real-Time Data Lake Analytics Platform System Design Exercises")
    print("=" * 70)
    
    # Run all exercises
    exercise_1_data_lake_architecture()
    exercise_2_streaming_data_ingestion()
    exercise_3_storage_optimization()
    exercise_4_query_optimization()
    exercise_5_scalability_and_performance()
    exercise_6_monitoring_and_observability()
    
    print("\n" + "=" * 70)
    print("Exercise Summary:")
    print("1. Data Lake Architecture - Multi-layer real-time analytics platform")
    print("2. Streaming Data Ingestion - High-throughput event processing pipeline")
    print("3. Storage Optimization - Multi-tier storage and lifecycle management")
    print("4. Query Optimization - Performance tuning and caching strategies")
    print("5. Scalability and Performance - Horizontal scaling and resource management")
    print("6. Monitoring and Observability - Comprehensive monitoring and alerting")
    
    print("\nNext Steps:")
    print("- Implement the streaming ingestion pipeline")
    print("- Set up multi-tier storage with Delta Lake")
    print("- Configure query optimization and caching")
    print("- Implement monitoring and alerting")
    print("- Set up auto-scaling and performance tuning")

if __name__ == "__main__":
    main()
