"""
CI/CD for Data Engineering Exercises
===================================

This file contains exercises for implementing CI/CD practices
in data engineering scenarios, including pipeline automation,
testing, and deployment strategies.
"""

import pandas as pd
import numpy as np
import json
import logging
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
import yaml
import requests
from pathlib import Path
import subprocess
import hashlib
import tempfile
import shutil

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Exercise 1: CI/CD Pipeline Framework
def exercise_1_cicd_pipeline_framework():
    """
    Exercise 1: Design a CI/CD Pipeline Framework for Data Engineering
    
    Create a framework that can:
    - Automate data pipeline testing
    - Handle different deployment environments
    - Implement rollback strategies
    - Monitor pipeline health
    """
    
    print("=== Exercise 1: CI/CD Pipeline Framework ===\n")
    
    # Pipeline configuration
    pipeline_config = {
        "environments": {
            "development": {
                "database": "dev_db",
                "data_lake": "dev_s3_bucket",
                "auto_deploy": True,
                "testing_required": ["unit", "integration"]
            },
            "staging": {
                "database": "staging_db",
                "data_lake": "staging_s3_bucket",
                "auto_deploy": False,
                "testing_required": ["unit", "integration", "end_to_end"]
            },
            "production": {
                "database": "prod_db",
                "data_lake": "prod_s3_bucket",
                "auto_deploy": False,
                "testing_required": ["unit", "integration", "end_to_end", "performance"],
                "approval_required": True
            }
        },
        "testing_strategies": {
            "unit": {
                "framework": "pytest",
                "coverage_threshold": 80,
                "timeout": 300
            },
            "integration": {
                "framework": "custom_integration_tests",
                "timeout": 600,
                "data_validation": True
            },
            "end_to_end": {
                "framework": "airflow_dag_tests",
                "timeout": 1800,
                "full_pipeline_execution": True
            },
            "performance": {
                "framework": "locust",
                "timeout": 3600,
                "performance_thresholds": {
                    "max_execution_time": 300,
                    "max_memory_usage": "2GB",
                    "max_cpu_usage": 80
                }
            }
        }
    }
    
    print("Pipeline Configuration:")
    print(json.dumps(pipeline_config, indent=2))
    
    return pipeline_config

def exercise_2_automated_testing_framework():
    """
    Exercise 2: Implement Automated Testing Framework
    
    Create automated tests for:
    - Data quality validation
    - Pipeline functionality
    - Performance benchmarks
    - Integration testing
    """
    
    print("\n=== Exercise 2: Automated Testing Framework ===\n")
    
    # Test data for exercises
    def create_test_data():
        """Create sample data for testing"""
        np.random.seed(42)
        
        # Sample customer data
        customers = pd.DataFrame({
            'customer_id': range(1, 1001),
            'name': [f'Customer_{i}' for i in range(1, 1001)],
            'email': [f'customer_{i}@example.com' for i in range(1, 1001)],
            'age': np.random.randint(18, 80, 1000),
            'income': np.random.randint(30000, 150000, 1000),
            'created_date': pd.date_range('2023-01-01', periods=1000, freq='D')
        })
        
        # Sample order data
        orders = pd.DataFrame({
            'order_id': range(1, 5001),
            'customer_id': np.random.randint(1, 1001, 5000),
            'order_date': pd.date_range('2023-01-01', periods=5000, freq='H'),
            'amount': np.random.uniform(10, 1000, 5000),
            'status': np.random.choice(['pending', 'completed', 'cancelled'], 5000)
        })
        
        return customers, orders
    
    customers, orders = create_test_data()
    
    # Data quality tests
    def test_data_quality():
        """Test data quality aspects"""
        print("Running Data Quality Tests...")
        
        tests = {
            "completeness": {
                "customers_missing_values": customers.isnull().sum().sum(),
                "orders_missing_values": orders.isnull().sum().sum(),
                "expected_completeness": 0
            },
            "uniqueness": {
                "unique_customers": customers['customer_id'].nunique(),
                "unique_orders": orders['order_id'].nunique(),
                "expected_customers": 1000,
                "expected_orders": 5000
            },
            "validity": {
                "valid_ages": customers['age'].between(18, 80).sum(),
                "valid_emails": customers['email'].str.contains('@').sum(),
                "valid_amounts": orders['amount'].between(0, 10000).sum()
            }
        }
        
        # Run assertions
        assert tests["completeness"]["customers_missing_values"] == 0, "Customer data has missing values"
        assert tests["completeness"]["orders_missing_values"] == 0, "Order data has missing values"
        assert tests["uniqueness"]["unique_customers"] == 1000, "Duplicate customer IDs found"
        assert tests["uniqueness"]["unique_orders"] == 5000, "Duplicate order IDs found"
        
        print("✅ All data quality tests passed!")
        return tests
    
    # Pipeline functionality tests
    def test_pipeline_functionality():
        """Test pipeline functionality"""
        print("Running Pipeline Functionality Tests...")
        
        # Test data transformation
        def transform_data(customers_df, orders_df):
            """Sample data transformation"""
            # Join customers and orders
            customer_orders = orders_df.merge(customers_df, on='customer_id', how='inner')
            
            # Calculate customer metrics
            customer_metrics = customer_orders.groupby('customer_id').agg({
                'order_id': 'count',
                'amount': ['sum', 'mean'],
                'age': 'first'
            }).round(2)
            
            customer_metrics.columns = ['total_orders', 'total_spent', 'avg_order_value', 'age']
            customer_metrics = customer_metrics.reset_index()
            
            return customer_metrics
        
        # Test the transformation
        customer_metrics = transform_data(customers, orders)
        
        tests = {
            "transformation_output": {
                "rows": len(customer_metrics),
                "columns": len(customer_metrics.columns),
                "expected_columns": ['customer_id', 'total_orders', 'total_spent', 'avg_order_value', 'age']
            },
            "data_integrity": {
                "total_orders_sum": customer_metrics['total_orders'].sum(),
                "expected_total_orders": 5000,
                "positive_amounts": (customer_metrics['total_spent'] > 0).sum()
            }
        }
        
        # Run assertions
        assert tests["transformation_output"]["rows"] > 0, "Transformation produced no results"
        assert tests["transformation_output"]["columns"] == 5, "Unexpected number of columns"
        assert tests["data_integrity"]["total_orders_sum"] == 5000, "Order count mismatch"
        assert tests["data_integrity"]["positive_amounts"] == len(customer_metrics), "Negative amounts found"
        
        print("✅ All pipeline functionality tests passed!")
        return tests
    
    # Performance tests
    def test_performance():
        """Test performance benchmarks"""
        print("Running Performance Tests...")
        
        start_time = time.time()
        
        # Simulate data processing
        large_dataset = pd.DataFrame({
            'id': range(100000),
            'value': np.random.randn(100000)
        })
        
        # Perform operations
        result = large_dataset.groupby(large_dataset['id'] // 1000).agg({
            'value': ['mean', 'std', 'count']
        })
        
        processing_time = time.time() - start_time
        
        tests = {
            "processing_time": {
                "actual_time": processing_time,
                "max_allowed_time": 5.0,  # 5 seconds
                "passed": processing_time < 5.0
            },
            "memory_usage": {
                "dataset_size_mb": large_dataset.memory_usage(deep=True).sum() / 1024 / 1024,
                "max_allowed_mb": 100,  # 100 MB
                "passed": large_dataset.memory_usage(deep=True).sum() / 1024 / 1024 < 100
            }
        }
        
        # Run assertions
        assert tests["processing_time"]["passed"], f"Processing too slow: {processing_time:.2f}s > 5s"
        assert tests["memory_usage"]["passed"], f"Memory usage too high: {tests['memory_usage']['dataset_size_mb']:.2f}MB > 100MB"
        
        print("✅ All performance tests passed!")
        return tests
    
    # Run all tests
    print("Starting automated testing...\n")
    
    try:
        quality_results = test_data_quality()
        functionality_results = test_pipeline_functionality()
        performance_results = test_performance()
        
        print("\n🎉 All tests completed successfully!")
        
        return {
            "quality": quality_results,
            "functionality": functionality_results,
            "performance": performance_results
        }
        
    except AssertionError as e:
        print(f"❌ Test failed: {e}")
        return None

def exercise_3_deployment_automation():
    """
    Exercise 3: Implement Deployment Automation
    
    Create deployment automation for:
    - Environment management
    - Configuration management
    - Rollback procedures
    - Health checks
    """
    
    print("\n=== Exercise 3: Deployment Automation ===\n")
    
    # Environment configuration
    environments = {
        "dev": {
            "database_url": "postgresql://dev:password@localhost:5432/dev_db",
            "s3_bucket": "dev-data-lake",
            "airflow_url": "http://localhost:8080",
            "max_workers": 2,
            "auto_scale": True
        },
        "staging": {
            "database_url": "postgresql://staging:password@staging-db:5432/staging_db",
            "s3_bucket": "staging-data-lake",
            "airflow_url": "http://staging-airflow:8080",
            "max_workers": 5,
            "auto_scale": True
        },
        "production": {
            "database_url": "postgresql://prod:password@prod-db:5432/prod_db",
            "s3_bucket": "prod-data-lake",
            "airflow_url": "http://prod-airflow:8080",
            "max_workers": 20,
            "auto_scale": False
        }
    }
    
    # Deployment configuration
    deployment_config = {
        "rollback_strategy": {
            "automatic_rollback": True,
            "rollback_triggers": [
                "health_check_failure",
                "performance_degradation",
                "error_rate_threshold"
            ],
            "rollback_timeout": 300,  # 5 minutes
            "max_rollback_attempts": 3
        },
        "health_checks": {
            "endpoints": [
                "/health",
                "/metrics",
                "/ready"
            ],
            "timeout": 30,
            "retries": 3,
            "success_threshold": 2,
            "failure_threshold": 3
        },
        "monitoring": {
            "metrics": [
                "response_time",
                "error_rate",
                "throughput",
                "resource_utilization"
            ],
            "alerts": {
                "critical": ["pagerduty", "slack"],
                "warning": ["slack", "email"],
                "info": ["slack"]
            }
        }
    }
    
    print("Environment Configuration:")
    for env, config in environments.items():
        print(f"\n{env.upper()} Environment:")
        for key, value in config.items():
            if "password" in key:
                print(f"  {key}: {'*' * len(str(value))}")
            else:
                print(f"  {key}: {value}")
    
    print(f"\nDeployment Configuration:")
    print(json.dumps(deployment_config, indent=2))
    
    # Deployment automation functions
    def deploy_to_environment(environment: str, version: str):
        """Simulate deployment to environment"""
        print(f"\n🚀 Deploying version {version} to {environment}...")
        
        # Simulate deployment steps
        steps = [
            "Validating configuration",
            "Backing up current deployment",
            "Deploying new version",
            "Running health checks",
            "Updating load balancer",
            "Verifying deployment"
        ]
        
        for i, step in enumerate(steps, 1):
            print(f"  {i}. {step}")
            time.sleep(0.5)  # Simulate processing time
        
        print(f"✅ Successfully deployed to {environment}")
        return True
    
    def rollback_deployment(environment: str, version: str):
        """Simulate rollback procedure"""
        print(f"\n🔄 Rolling back {environment} to previous version...")
        
        rollback_steps = [
            "Stopping new deployment",
            "Restoring previous version",
            "Running health checks",
            "Verifying rollback"
        ]
        
        for i, step in enumerate(rollback_steps, 1):
            print(f"  {i}. {step}")
            time.sleep(0.5)
        
        print(f"✅ Successfully rolled back {environment}")
        return True
    
    def run_health_checks(environment: str):
        """Run health checks for environment"""
        print(f"\n🏥 Running health checks for {environment}...")
        
        health_metrics = {
            "database_connection": "healthy",
            "airflow_status": "healthy",
            "s3_access": "healthy",
            "worker_status": "healthy"
        }
        
        all_healthy = True
        for service, status in health_metrics.items():
            if status == "healthy":
                print(f"  ✅ {service}: {status}")
            else:
                print(f"  ❌ {service}: {status}")
                all_healthy = False
        
        if all_healthy:
            print(f"✅ All health checks passed for {environment}")
        else:
            print(f"❌ Some health checks failed for {environment}")
        
        return all_healthy
    
    # Demonstrate deployment automation
    print("\n" + "="*50)
    print("DEPLOYMENT AUTOMATION DEMONSTRATION")
    print("="*50)
    
    # Deploy to dev (auto-deploy)
    deploy_to_environment("dev", "v1.2.3")
    run_health_checks("dev")
    
    # Deploy to staging (manual approval required)
    print("\n" + "-"*30)
    print("Staging deployment requires manual approval...")
    approval = input("Approve staging deployment? (y/n): ").lower().strip()
    
    if approval == 'y':
        deploy_to_environment("staging", "v1.2.3")
        run_health_checks("staging")
    else:
        print("Staging deployment cancelled")
    
    return environments, deployment_config

def exercise_4_monitoring_and_observability():
    """
    Exercise 4: Implement Monitoring and Observability
    
    Create monitoring for:
    - Pipeline performance metrics
    - Data quality metrics
    - System health monitoring
    - Alerting and notification
    """
    
    print("\n=== Exercise 4: Monitoring and Observability ===\n")
    
    # Monitoring configuration
    monitoring_config = {
        "metrics_collection": {
            "pipeline_metrics": [
                "execution_time",
                "success_rate",
                "data_volume_processed",
                "error_count"
            ],
            "data_quality_metrics": [
                "completeness_score",
                "accuracy_score",
                "consistency_score",
                "timeliness_score"
            ],
            "system_metrics": [
                "cpu_utilization",
                "memory_utilization",
                "disk_io",
                "network_throughput"
            ]
        },
        "alerting": {
            "critical_alerts": {
                "pipeline_failure": "immediate",
                "data_quality_below_threshold": "5_minutes",
                "system_resource_exhaustion": "immediate"
            },
            "warning_alerts": {
                "pipeline_slowdown": "15_minutes",
                "data_quality_degradation": "30_minutes",
                "high_resource_usage": "10_minutes"
            }
        },
        "dashboards": {
            "real_time": "Grafana real-time dashboard",
            "historical": "Historical trend analysis",
            "business": "Business impact metrics",
            "operational": "System health overview"
        }
    }
    
    print("Monitoring Configuration:")
    print(json.dumps(monitoring_config, indent=2))
    
    # Simulate monitoring data
    def generate_monitoring_data():
        """Generate sample monitoring data"""
        np.random.seed(42)
        
        # Generate 24 hours of data
        timestamps = pd.date_range('2024-01-01', periods=24, freq='H')
        
        monitoring_data = pd.DataFrame({
            'timestamp': timestamps,
            'pipeline_execution_time': np.random.normal(120, 30, 24),  # seconds
            'pipeline_success_rate': np.random.uniform(0.95, 0.99, 24),
            'data_volume_gb': np.random.uniform(50, 200, 24),
            'error_count': np.random.poisson(2, 24),
            'cpu_utilization': np.random.uniform(40, 80, 24),
            'memory_utilization': np.random.uniform(50, 85, 24),
            'data_quality_score': np.random.uniform(0.85, 0.98, 24)
        })
        
        return monitoring_data
    
    monitoring_data = generate_monitoring_data()
    
    # Monitoring analysis functions
    def analyze_pipeline_performance(data):
        """Analyze pipeline performance metrics"""
        print("\n📊 Pipeline Performance Analysis:")
        
        analysis = {
            "avg_execution_time": data['pipeline_execution_time'].mean(),
            "execution_time_std": data['pipeline_execution_time'].std(),
            "avg_success_rate": data['pipeline_success_rate'].mean(),
            "total_data_processed": data['data_volume_gb'].sum(),
            "total_errors": data['error_count'].sum()
        }
        
        for metric, value in analysis.items():
            if "time" in metric:
                print(f"  {metric}: {value:.2f} seconds")
            elif "rate" in metric:
                print(f"  {metric}: {value:.2%}")
            elif "gb" in metric:
                print(f"  {metric}: {value:.2f} GB")
            else:
                print(f"  {metric}: {value}")
        
        return analysis
    
    def analyze_system_health(data):
        """Analyze system health metrics"""
        print("\n🏥 System Health Analysis:")
        
        # Check for anomalies
        cpu_high = data[data['cpu_utilization'] > 75]
        memory_high = data[data['memory_utilization'] > 80]
        
        analysis = {
            "avg_cpu_utilization": data['cpu_utilization'].mean(),
            "avg_memory_utilization": data['memory_utilization'].mean(),
            "cpu_high_usage_periods": len(cpu_high),
            "memory_high_usage_periods": len(memory_high),
            "system_health_score": 100 - (len(cpu_high) + len(memory_high)) / len(data) * 100
        }
        
        for metric, value in analysis.items():
            if "utilization" in metric:
                print(f"  {metric}: {value:.2f}%")
            elif "periods" in metric:
                print(f"  {metric}: {value}")
            else:
                print(f"  {metric}: {value:.2f}")
        
        return analysis
    
    def analyze_data_quality(data):
        """Analyze data quality metrics"""
        print("\n🔍 Data Quality Analysis:")
        
        analysis = {
            "avg_quality_score": data['data_quality_score'].mean(),
            "quality_score_std": data['data_quality_score'].std(),
            "min_quality_score": data['data_quality_score'].min(),
            "quality_trend": "stable" if data['data_quality_score'].std() < 0.05 else "variable"
        }
        
        for metric, value in analysis.items():
            if "score" in metric and "trend" not in metric:
                print(f"  {metric}: {value:.3f}")
            else:
                print(f"  {metric}: {value}")
        
        return analysis
    
    # Run monitoring analysis
    print("Starting monitoring analysis...")
    
    pipeline_analysis = analyze_pipeline_performance(monitoring_data)
    system_analysis = analyze_system_health(monitoring_data)
    quality_analysis = analyze_data_quality(monitoring_data)
    
    # Generate alerts based on thresholds
    def generate_alerts(analysis_results):
        """Generate alerts based on analysis results"""
        print("\n🚨 Alert Generation:")
        
        alerts = []
        
        # Pipeline performance alerts
        if pipeline_analysis['avg_execution_time'] > 150:
            alerts.append("WARNING: Average pipeline execution time is high")
        
        if pipeline_analysis['avg_success_rate'] < 0.97:
            alerts.append("CRITICAL: Pipeline success rate below threshold")
        
        # System health alerts
        if system_analysis['avg_cpu_utilization'] > 70:
            alerts.append("WARNING: High CPU utilization detected")
        
        if system_analysis['system_health_score'] < 80:
            alerts.append("CRITICAL: System health score below threshold")
        
        # Data quality alerts
        if quality_analysis['avg_quality_score'] < 0.90:
            alerts.append("CRITICAL: Data quality score below threshold")
        
        if not alerts:
            print("  ✅ No alerts generated - all systems healthy")
        else:
            for alert in alerts:
                print(f"  {alert}")
        
        return alerts
    
    alerts = generate_alerts({
        'pipeline': pipeline_analysis,
        'system': system_analysis,
        'quality': quality_analysis
    })
    
    return monitoring_config, monitoring_data, alerts

def main():
    """Run all CI/CD exercises"""
    print("CI/CD for Data Engineering Exercises")
    print("=" * 50)
    
    # Run all exercises
    pipeline_config = exercise_1_cicd_pipeline_framework()
    test_results = exercise_2_automated_testing_framework()
    deployment_info = exercise_3_deployment_automation()
    monitoring_info = exercise_4_monitoring_and_observability()
    
    print("\n" + "=" * 50)
    print("Exercise Summary:")
    print("1. CI/CD Pipeline Framework - Pipeline configuration and testing strategies")
    print("2. Automated Testing Framework - Data quality, functionality, and performance tests")
    print("3. Deployment Automation - Environment management and deployment procedures")
    print("4. Monitoring and Observability - Metrics collection and alerting")
    
    print("\nNext Steps:")
    print("- Implement the CI/CD pipeline framework in your data engineering projects")
    print("- Set up automated testing for data quality and pipeline functionality")
    print("- Configure deployment automation for different environments")
    print("- Implement comprehensive monitoring and alerting")
    print("- Integrate with your existing CI/CD tools (Jenkins, GitHub Actions, etc.)")

if __name__ == "__main__":
    main()
