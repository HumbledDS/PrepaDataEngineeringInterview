"""
System Design Exercise: Data Pipeline Orchestration
==================================================

This exercise focuses on designing a robust data pipeline orchestration system
that can handle complex workflows, dependencies, and failure scenarios.

Scenario: You're designing a data pipeline orchestration system for a large
e-commerce company that processes millions of orders daily across multiple
data sources and destinations.

"""

import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import time
from datetime import datetime, timedelta

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    RETRY = "retry"

class TaskPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class Task:
    id: str
    name: str
    command: str
    dependencies: List[str]
    priority: TaskPriority
    timeout: int
    retries: int
    resources: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class Pipeline:
    id: str
    name: str
    tasks: List[Task]
    schedule: str
    owner: str
    created_at: datetime
    updated_at: datetime

def exercise_1_pipeline_orchestration_architecture():
    """
    Exercise 1: Design a Data Pipeline Orchestration Architecture
    
    Requirements:
    - Handle 1000+ concurrent pipelines
    - Support complex task dependencies (DAG)
    - Automatic retry and failure handling
    - Resource management and scheduling
    - Real-time monitoring and alerting
    - Horizontal scaling capability
    """
    
    print("=== Exercise 1: Pipeline Orchestration Architecture ===\n")
    
    # High-level architecture components
    architecture = {
        "components": [
            "API Gateway",
            "Pipeline Scheduler",
            "Task Queue Manager",
            "Worker Pool",
            "Metadata Store",
            "Monitoring & Alerting",
            "Resource Manager"
        ],
        "data_stores": [
            "Pipeline Metadata (PostgreSQL)",
            "Task Queue (Redis/RabbitMQ)",
            "Task Results (S3/Blob Storage)",
            "Monitoring Metrics (TimeSeries DB)"
        ]
    }
    
    print("High-Level Architecture Components:")
    for component in architecture["components"]:
        print(f"  - {component}")
    
    print("\nData Stores:")
    for store in architecture["data_stores"]:
        print(f"  - {store}")
    
    return architecture

def exercise_2_task_dependency_management():
    """
    Exercise 2: Implement Task Dependency Management
    
    Design a system that can:
    - Parse complex DAG dependencies
    - Handle circular dependency detection
    - Optimize task execution order
    - Support conditional dependencies
    """
    
    print("\n=== Exercise 2: Task Dependency Management ===\n")
    
    # Sample pipeline with complex dependencies
    sample_pipeline = {
        "extract_orders": {
            "dependencies": [],
            "estimated_duration": 30
        },
        "extract_customers": {
            "dependencies": [],
            "estimated_duration": 20
        },
        "extract_products": {
            "dependencies": [],
            "estimated_duration": 15
        },
        "validate_orders": {
            "dependencies": ["extract_orders"],
            "estimated_duration": 10
        },
        "enrich_customer_data": {
            "dependencies": ["extract_customers", "extract_orders"],
            "estimated_duration": 25
        },
        "calculate_metrics": {
            "dependencies": ["validate_orders", "enrich_customer_data", "extract_products"],
            "estimated_duration": 45
        },
        "generate_reports": {
            "dependencies": ["calculate_metrics"],
            "estimated_duration": 20
        }
    }
    
    print("Sample Pipeline Dependencies:")
    for task, details in sample_pipeline.items():
        deps = ", ".join(details["dependencies"]) if details["dependencies"] else "None"
        print(f"  {task}: depends on [{deps}], duration: {details['estimated_duration']}min")
    
    # Calculate critical path
    critical_path = calculate_critical_path(sample_pipeline)
    print(f"\nCritical Path: {' -> '.join(critical_path)}")
    
    return sample_pipeline

def calculate_critical_path(pipeline: Dict[str, Any]) -> List[str]:
    """Calculate the critical path of a pipeline"""
    # Simplified critical path calculation
    # In real implementation, use topological sorting and longest path algorithm
    
    # For this example, we'll use a simple approach
    task_durations = {task: details["estimated_duration"] for task, details in pipeline.items()}
    
    # Find tasks with no dependencies (start points)
    start_tasks = [task for task, details in pipeline.items() if not details["dependencies"]]
    
    # Find end tasks (tasks that no other task depends on)
    all_deps = set()
    for details in pipeline.values():
        all_deps.update(details["dependencies"])
    
    end_tasks = [task for task in pipeline.keys() if task not in all_deps]
    
    # Simple critical path: start -> longest path -> end
    if start_tasks and end_tasks:
        return [start_tasks[0], "calculate_metrics", end_tasks[0]]
    
    return list(pipeline.keys())

def exercise_3_fault_tolerance_and_recovery():
    """
    Exercise 3: Design Fault Tolerance and Recovery Mechanisms
    
    Implement strategies for:
    - Task failure detection and handling
    - Automatic retry with exponential backoff
    - Circuit breaker pattern for external services
    - Dead letter queue for failed tasks
    - Pipeline recovery and resumption
    """
    
    print("\n=== Exercise 3: Fault Tolerance and Recovery ===\n")
    
    # Retry strategy configuration
    retry_strategies = {
        "exponential_backoff": {
            "initial_delay": 1,
            "max_delay": 300,
            "multiplier": 2,
            "max_attempts": 5
        },
        "circuit_breaker": {
            "failure_threshold": 5,
            "recovery_timeout": 60,
            "monitoring_window": 300
        },
        "dead_letter_queue": {
            "max_retries": 3,
            "retention_days": 30,
            "alert_threshold": 10
        }
    }
    
    print("Fault Tolerance Configuration:")
    for strategy, config in retry_strategies.items():
        print(f"\n{strategy.replace('_', ' ').title()}:")
        for key, value in config.items():
            print(f"  {key}: {value}")
    
    # Recovery scenarios
    recovery_scenarios = [
        "Worker node failure during task execution",
        "Database connection timeout",
        "External API rate limiting",
        "Resource exhaustion (memory/CPU)",
        "Network partition between services"
    ]
    
    print("\nRecovery Scenarios:")
    for i, scenario in enumerate(recovery_scenarios, 1):
        print(f"  {i}. {scenario}")
    
    return retry_strategies

def exercise_4_scalability_and_performance():
    """
    Exercise 4: Design for Scalability and Performance
    
    Implement:
    - Horizontal scaling of workers
    - Load balancing strategies
    - Resource isolation and quotas
    - Performance monitoring and optimization
    - Auto-scaling based on queue depth
    """
    
    print("\n=== Exercise 4: Scalability and Performance ===\n")
    
    # Scaling strategies
    scaling_strategies = {
        "horizontal_scaling": {
            "worker_pools": ["high_priority", "normal", "batch"],
            "auto_scaling": True,
            "min_workers": 10,
            "max_workers": 100,
            "scale_up_threshold": 0.8,
            "scale_down_threshold": 0.2
        },
        "load_balancing": {
            "algorithm": "least_loaded",
            "health_check_interval": 30,
            "sticky_sessions": False,
            "connection_pooling": True
        },
        "resource_management": {
            "cpu_quota": "4 cores per worker",
            "memory_quota": "8GB per worker",
            "disk_quota": "100GB per worker",
            "network_quota": "1Gbps per worker"
        }
    }
    
    print("Scaling and Performance Configuration:")
    for strategy, config in scaling_strategies.items():
        print(f"\n{strategy.replace('_', ' ').title()}:")
        for key, value in config.items():
            print(f"  {key}: {value}")
    
    # Performance metrics
    performance_metrics = [
        "Task execution time (p50, p95, p99)",
        "Queue depth and processing rate",
        "Worker utilization and efficiency",
        "Pipeline completion time",
        "Resource consumption (CPU, memory, I/O)",
        "External service response times"
    ]
    
    print("\nKey Performance Metrics:")
    for i, metric in enumerate(performance_metrics, 1):
        print(f"  {i}. {metric}")
    
    return scaling_strategies

def exercise_5_monitoring_and_observability():
    """
    Exercise 5: Implement Monitoring and Observability
    
    Design a comprehensive monitoring system that provides:
    - Real-time pipeline status and metrics
    - Distributed tracing for task execution
    - Alerting and notification systems
    - Dashboard and reporting capabilities
    - Log aggregation and analysis
    """
    
    print("\n=== Exercise 5: Monitoring and Observability ===\n")
    
    # Monitoring architecture
    monitoring_components = {
        "metrics_collection": [
            "Prometheus for time-series metrics",
            "StatsD for application metrics",
            "Custom metrics for business KPIs"
        ],
        "distributed_tracing": [
            "Jaeger for trace collection",
            "OpenTelemetry for instrumentation",
            "Correlation IDs for request tracking"
        ],
        "logging": [
            "ELK Stack (Elasticsearch, Logstash, Kibana)",
            "Structured logging with correlation IDs",
            "Log retention and archival policies"
        ],
        "alerting": [
            "AlertManager for notification routing",
            "Slack/Teams integration",
            "Escalation policies and on-call rotation"
        ]
    }
    
    print("Monitoring and Observability Components:")
    for component, tools in monitoring_components.items():
        print(f"\n{component.replace('_', ' ').title()}:")
        for tool in tools:
            print(f"  - {tool}")
    
    # Key metrics to monitor
    key_metrics = {
        "pipeline_health": [
            "Success rate",
            "Failure rate",
            "Average execution time",
            "SLA compliance"
        ],
        "system_performance": [
            "Worker utilization",
            "Queue depth",
            "Resource consumption",
            "Response times"
        ],
        "business_metrics": [
            "Data freshness",
            "Data quality scores",
            "Processing volume",
            "Cost per pipeline run"
        ]
    }
    
    print("\nKey Metrics by Category:")
    for category, metrics in key_metrics.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for metric in metrics:
            print(f"  - {metric}")
    
    return monitoring_components

def exercise_6_security_and_compliance():
    """
    Exercise 6: Implement Security and Compliance Features
    
    Design security measures for:
    - Authentication and authorization
    - Data encryption and privacy
    - Audit logging and compliance
    - Network security and isolation
    - Secrets management
    """
    
    print("\n=== Exercise 6: Security and Compliance ===\n")
    
    # Security framework
    security_framework = {
        "authentication": {
            "methods": ["OAuth2", "JWT", "API Keys", "Service Accounts"],
            "multi_factor": True,
            "session_management": "Stateless with JWT"
        },
        "authorization": {
            "rbac": True,
            "permission_model": "Resource-based with fine-grained controls",
            "pipeline_ownership": "Creator + Team-based access"
        },
        "data_protection": {
            "encryption_at_rest": "AES-256",
            "encryption_in_transit": "TLS 1.3",
            "data_masking": "PII and sensitive data",
            "data_classification": "Public, Internal, Confidential, Restricted"
        },
        "audit_and_compliance": {
            "audit_logging": "All pipeline operations",
            "compliance_frameworks": ["GDPR", "SOX", "HIPAA", "SOC2"],
            "data_retention": "7 years for audit logs",
            "access_reviews": "Quarterly"
        }
    }
    
    print("Security and Compliance Framework:")
    for aspect, config in security_framework.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        if isinstance(config, dict):
            for key, value in config.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {config}")
    
    # Security best practices
    security_best_practices = [
        "Principle of least privilege for all access",
        "Regular security audits and penetration testing",
        "Automated vulnerability scanning",
        "Incident response plan and procedures",
        "Regular security training for team members",
        "Secure development lifecycle (SDLC)",
        "Third-party security assessments"
    ]
    
    print("\nSecurity Best Practices:")
    for i, practice in enumerate(security_best_practices, 1):
        print(f"  {i}. {practice}")
    
    return security_framework

def main():
    """Run all system design exercises"""
    print("Data Pipeline Orchestration System Design Exercises")
    print("=" * 60)
    
    # Run all exercises
    exercise_1_pipeline_orchestration_architecture()
    exercise_2_task_dependency_management()
    exercise_3_fault_tolerance_and_recovery()
    exercise_4_scalability_and_performance()
    exercise_5_monitoring_and_observability()
    exercise_6_security_and_compliance()
    
    print("\n" + "=" * 60)
    print("Exercise Summary:")
    print("1. Pipeline Orchestration Architecture - High-level system design")
    print("2. Task Dependency Management - DAG handling and optimization")
    print("3. Fault Tolerance and Recovery - Error handling and resilience")
    print("4. Scalability and Performance - Horizontal scaling and optimization")
    print("5. Monitoring and Observability - Comprehensive monitoring system")
    print("6. Security and Compliance - Security framework and best practices")
    
    print("\nNext Steps:")
    print("- Implement the core orchestration engine")
    print("- Design the database schema for pipeline metadata")
    print("- Build the worker pool and task execution system")
    print("- Implement monitoring and alerting")
    print("- Add security and compliance features")

if __name__ == "__main__":
    main()
