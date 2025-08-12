"""
System Design Exercise: Microservices Data Engineering Platform
============================================================

This exercise focuses on designing a microservices-based data engineering platform
that can handle distributed data processing, service communication, and scalability
for enterprise data operations.

Scenario: You're designing a microservices architecture for a data engineering
platform that needs to support multiple data sources, processing engines, and
analytics services while maintaining high availability and scalability.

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

class ServiceType(Enum):
    API_GATEWAY = "api_gateway"
    DATA_INGESTION = "data_ingestion"
    DATA_PROCESSING = "data_processing"
    DATA_STORAGE = "data_storage"
    ANALYTICS = "analytics"
    MONITORING = "monitoring"

class CommunicationPattern(Enum):
    SYNCHRONOUS = "synchronous"
    ASYNCHRONOUS = "asynchronous"
    EVENT_DRIVEN = "event_driven"
    REQUEST_RESPONSE = "request_response"

@dataclass
class Microservice:
    name: str
    service_type: ServiceType
    responsibilities: List[str]
    dependencies: List[str]
    scaling_policy: Dict[str, Any]
    health_check: str
    version: str

@dataclass
class ServiceContract:
    service_name: str
    api_version: str
    endpoints: List[str]
    data_schema: Dict[str, Any]
    rate_limits: Dict[str, int]
    sla: Dict[str, str]

def exercise_1_service_decomposition():
    """
    Exercise 1: Design Service Decomposition Strategy
    
    Requirements:
    - Break down monolithic data platform into microservices
    - Define clear service boundaries and responsibilities
    - Identify data ownership and service contracts
    - Plan for independent deployment and scaling
    """
    
    print("=== Exercise 1: Service Decomposition Strategy ===\n")
    
    # Core microservices architecture
    microservices = {
        "api_gateway": Microservice(
            name="API Gateway",
            service_type=ServiceType.API_GATEWAY,
            responsibilities=[
                "Request routing and load balancing",
                "Authentication and authorization",
                "Rate limiting and throttling",
                "API versioning and documentation",
                "Request/response transformation"
            ],
            dependencies=[],
            scaling_policy={
                "min_instances": 3,
                "max_instances": 20,
                "auto_scaling": True,
                "scale_up_threshold": "CPU > 70%"
            },
            health_check="/health",
            version="v1.0"
        ),
        "data_ingestion_service": Microservice(
            name="Data Ingestion Service",
            service_type=ServiceType.DATA_INGESTION,
            responsibilities=[
                "Data source connectivity",
                "Schema validation and evolution",
                "Data quality checks",
                "Ingestion orchestration",
                "Dead letter queue management"
            ],
            dependencies=["api_gateway", "schema_registry"],
            scaling_policy={
                "min_instances": 5,
                "max_instances": 50,
                "auto_scaling": True,
                "scale_up_threshold": "Queue depth > 1000"
            },
            health_check="/health",
            version="v1.0"
        ),
        "data_processing_service": Microservice(
            name="Data Processing Service",
            service_type=ServiceType.DATA_PROCESSING,
            responsibilities=[
                "ETL pipeline execution",
                "Data transformation logic",
                "Processing job management",
                "Resource allocation",
                "Job monitoring and alerting"
            ],
            dependencies=["data_ingestion_service", "data_storage_service"],
            scaling_policy={
                "min_instances": 10,
                "max_instances": 100,
                "auto_scaling": True,
                "scale_up_threshold": "Job queue > 500"
            },
            health_check="/health",
            version="v1.0"
        ),
        "data_storage_service": Microservice(
            name="Data Storage Service",
            service_type=ServiceType.DATA_STORAGE,
            responsibilities=[
                "Data lake management",
                "Storage optimization",
                "Data lifecycle management",
                "Backup and recovery",
                "Storage cost optimization"
            ],
            dependencies=["data_processing_service"],
            scaling_policy={
                "min_instances": 3,
                "max_instances": 20,
                "auto_scaling": False,
                "manual_scaling": True
            },
            health_check="/health",
            version="v1.0"
        ),
        "analytics_service": Microservice(
            name="Analytics Service",
            service_type=ServiceType.ANALYTICS,
            responsibilities=[
                "Query execution and optimization",
                "Result caching and aggregation",
                "ML model serving",
                "Business intelligence",
                "Report generation"
            ],
            dependencies=["data_storage_service", "cache_service"],
            scaling_policy={
                "min_instances": 5,
                "max_instances": 50,
                "auto_scaling": True,
                "scale_up_threshold": "Query queue > 200"
            },
            health_check="/health",
            version="v1.0"
        )
    }
    
    print("Microservices Architecture:")
    for service_name, service in microservices.items():
        print(f"\n{service.name} ({service.service_type.value}):")
        print(f"  Version: {service.version}")
        print(f"  Dependencies: {', '.join(service.dependencies) if service.dependencies else 'None'}")
        print(f"  Scaling: {service.scaling_policy['min_instances']}-{service.scaling_policy['max_instances']} instances")
        print("  Responsibilities:")
        for resp in service.responsibilities:
            print(f"    - {resp}")
    
    return microservices

def exercise_2_communication_patterns():
    """
    Exercise 2: Design Service Communication Patterns
    
    Implement:
    - Synchronous vs asynchronous communication
    - Event-driven architecture patterns
    - Service discovery and load balancing
    - Circuit breaker and retry mechanisms
    - Message queuing and streaming
    """
    
    print("\n=== Exercise 2: Service Communication Patterns ===\n")
    
    # Communication patterns for different scenarios
    communication_patterns = {
        "synchronous_communication": {
            "use_cases": [
                "User authentication and authorization",
                "Real-time data validation",
                "Immediate query responses",
                "Service health checks"
            ],
            "technologies": ["REST APIs", "gRPC", "GraphQL"],
            "patterns": ["Request-Response", "Client-Server"],
            "considerations": [
                "Latency sensitivity",
                "Error handling and retries",
                "Service availability dependency",
                "Timeout management"
            ]
        },
        "asynchronous_communication": {
            "use_cases": [
                "Data ingestion and processing",
                "Batch job execution",
                "Event notifications",
                "Background tasks"
            ],
            "technologies": ["Apache Kafka", "RabbitMQ", "AWS SQS", "Redis"],
            "patterns": ["Producer-Consumer", "Pub-Sub", "Message Queue"],
            "considerations": [
                "Message ordering and deduplication",
                "Dead letter queue handling",
                "Consumer scaling and load balancing",
                "Message persistence and replay"
            ]
        },
        "event_driven_architecture": {
            "use_cases": [
                "Data pipeline orchestration",
                "Real-time analytics",
                "System integration",
                "Business process automation"
            ],
            "technologies": ["Apache Kafka", "AWS EventBridge", "Apache Pulsar"],
            "patterns": ["Event Sourcing", "CQRS", "Saga Pattern"],
            "considerations": [
                "Event schema evolution",
                "Event ordering and causality",
                "Event replay and recovery",
                "Event versioning and compatibility"
            ]
        }
    }
    
    print("Service Communication Patterns:")
    for pattern, details in communication_patterns.items():
        print(f"\n{pattern.replace('_', ' ').title()}:")
        print("  Use Cases:")
        for use_case in details["use_cases"]:
            print(f"    - {use_case}")
        print("  Technologies:")
        for tech in details["technologies"]:
            print(f"    - {tech}")
        print("  Patterns:")
        for pattern_type in details["patterns"]:
            print(f"    - {pattern_type}")
        print("  Considerations:")
        for consideration in details["considerations"]:
            print(f"    - {consideration}")
    
    # Service discovery and load balancing
    service_discovery = {
        "service_registry": "Consul or etcd for service registration",
        "load_balancing": "Round-robin, least connections, weighted",
        "health_checking": "HTTP health checks every 30 seconds",
        "circuit_breaker": "Hystrix or Resilience4j implementation",
        "retry_policy": "Exponential backoff with max 3 attempts"
    }
    
    print("\nService Discovery and Load Balancing:")
    for key, value in service_discovery.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    
    return communication_patterns, service_discovery

def exercise_3_data_consistency_and_transactions():
    """
    Exercise 3: Design Data Consistency and Transaction Management
    
    Implement:
    - Distributed transaction patterns
    - Eventual consistency strategies
    - Saga pattern for long-running transactions
    - Conflict resolution and reconciliation
    - Data versioning and lineage
    """
    
    print("\n=== Exercise 3: Data Consistency and Transaction Management ===\n")
    
    # Data consistency patterns
    consistency_patterns = {
        "strong_consistency": {
            "use_cases": [
                "Financial transactions",
                "User account management",
                "Inventory management",
                "Critical business operations"
            ],
            "implementation": "Two-phase commit (2PC) or 3PC",
            "trade_offs": [
                "Higher latency due to coordination",
                "Reduced availability during failures",
                "Complex failure handling",
                "Performance impact on high contention"
            ]
        },
        "eventual_consistency": {
            "use_cases": [
                "User preferences and settings",
                "Analytics and reporting data",
                "Social media feeds",
                "Non-critical business data"
            ],
            "implementation": "Event-driven updates with conflict resolution",
            "trade_offs": [
                "Potential for temporary inconsistencies",
                "Complex conflict resolution logic",
                "Eventual consistency guarantees",
                "Better performance and availability"
            ]
        },
        "causal_consistency": {
            "use_cases": [
                "User session management",
                "Real-time collaboration",
                "Message ordering",
                "Temporal data relationships"
            ],
            "implementation": "Vector clocks and causal dependencies",
            "trade_offs": [
                "Moderate complexity in implementation",
                "Good balance of consistency and performance",
                "Causal relationship preservation",
                "Partial ordering guarantees"
            ]
        }
    }
    
    print("Data Consistency Patterns:")
    for pattern, details in consistency_patterns.items():
        print(f"\n{pattern.replace('_', ' ').title()}:")
        print("  Use Cases:")
        for use_case in details["use_cases"]:
            print(f"    - {use_case}")
        print(f"  Implementation: {details['implementation']}")
        print("  Trade-offs:")
        for trade_off in details["trade_offs"]:
            print(f"    - {trade_off}")
    
    # Saga pattern implementation
    saga_pattern = {
        "compensation_actions": {
            "data_ingestion": "Rollback to previous version",
            "data_processing": "Cancel running jobs and cleanup",
            "data_storage": "Delete temporary files and revert changes",
            "analytics": "Clear cached results and recompute"
        },
        "saga_coordination": {
            "orchestration": "Centralized saga coordinator",
            "choreography": "Event-driven saga coordination",
            "mixed_approach": "Hybrid orchestration and choreography"
        },
        "failure_handling": {
            "retry_strategy": "Exponential backoff with max attempts",
            "compensation_order": "Reverse order of successful steps",
            "partial_rollback": "Rollback to last consistent state"
        }
    }
    
    print("\nSaga Pattern Implementation:")
    for aspect, details in saga_pattern.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {details}")
    
    return consistency_patterns, saga_pattern

def exercise_4_scalability_and_performance():
    """
    Exercise 4: Design for Scalability and Performance
    
    Implement:
    - Horizontal scaling strategies
    - Database sharding and partitioning
    - Caching strategies and patterns
    - Performance monitoring and optimization
    - Resource isolation and quotas
    """
    
    print("\n=== Exercise 4: Scalability and Performance ===\n")
    
    # Scaling strategies
    scaling_strategies = {
        "horizontal_scaling": {
            "stateless_services": [
                "API Gateway",
                "Data Processing Service",
                "Analytics Service"
            ],
            "stateful_services": [
                "Data Storage Service",
                "Cache Service",
                "Message Queue"
            ],
            "scaling_considerations": [
                "Load balancing across instances",
                "Session state management",
                "Data partitioning and distribution",
                "Service discovery and registration"
            ]
        },
        "database_scaling": {
            "read_scaling": [
                "Read replicas for analytics queries",
                "Connection pooling and load balancing",
                "Query result caching",
                "Read-only database instances"
            ],
            "write_scaling": [
                "Database sharding by business domain",
                "Partitioning by time or geography",
                "Write-through caching",
                "Asynchronous write operations"
            ],
            "sharding_strategies": [
                "Hash-based sharding for even distribution",
                "Range-based sharding for time-series data",
                "Directory-based sharding for complex rules",
                "Composite sharding for multiple dimensions"
            ]
        },
        "caching_strategies": {
            "cache_layers": [
                "Application-level caching (in-memory)",
                "Distributed caching (Redis, Memcached)",
                "CDN caching for static content",
                "Database query result caching"
            ],
            "cache_patterns": [
                "Cache-Aside (Lazy Loading)",
                "Write-Through (Synchronous)",
                "Write-Behind (Asynchronous)",
                "Refresh-Ahead (Proactive)"
            ],
            "cache_invalidation": [
                "Time-based expiration (TTL)",
                "Event-driven invalidation",
                "Version-based invalidation",
                "Pattern-based invalidation"
            ]
        }
    }
    
    print("Scaling and Performance Strategies:")
    for strategy, details in scaling_strategies.items():
        print(f"\n{strategy.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                if isinstance(value, list):
                    for item in value:
                        print(f"    - {item}")
                else:
                    print(f"    {value}")
        else:
            print(f"  {details}")
    
    # Performance monitoring
    performance_monitoring = {
        "key_metrics": [
            "Response time (p50, p95, p99)",
            "Throughput (requests per second)",
            "Error rate and failure counts",
            "Resource utilization (CPU, memory, I/O)",
            "Queue depth and processing latency"
        ],
        "monitoring_tools": [
            "Prometheus for metrics collection",
            "Grafana for visualization",
            "Jaeger for distributed tracing",
            "ELK Stack for log analysis"
        ],
        "optimization_techniques": [
            "Database query optimization",
            "Connection pooling and multiplexing",
            "Asynchronous processing",
            "Resource pooling and reuse"
        ]
    }
    
    print("\nPerformance Monitoring:")
    for category, items in performance_monitoring.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return scaling_strategies, performance_monitoring

def exercise_5_security_and_compliance():
    """
    Exercise 5: Implement Security and Compliance Features
    
    Design security measures for:
    - Service-to-service authentication
    - Data encryption and privacy
    - Access control and authorization
    - Audit logging and compliance
    - Network security and isolation
    """
    
    print("\n=== Exercise 5: Security and Compliance ===\n")
    
    # Security framework
    security_framework = {
        "authentication": {
            "service_to_service": [
                "mTLS (mutual TLS) for service communication",
                "JWT tokens for API authentication",
                "Service mesh for centralized auth",
                "OAuth2 for user authentication"
            ],
            "user_authentication": [
                "Multi-factor authentication (MFA)",
                "Single sign-on (SSO) integration",
                "Password policies and complexity",
                "Session management and timeout"
            ]
        },
        "authorization": {
            "access_control": [
                "Role-based access control (RBAC)",
                "Attribute-based access control (ABAC)",
                "Resource-level permissions",
                "API endpoint protection"
            ],
            "data_access": [
                "Row-level security (RLS)",
                "Column-level encryption",
                "Data masking and anonymization",
                "Access audit logging"
            ]
        },
        "data_protection": {
            "encryption": [
                "Encryption at rest (AES-256)",
                "Encryption in transit (TLS 1.3)",
                "Key management and rotation",
                "Hardware security modules (HSM)"
            ],
            "privacy": [
                "Data classification and labeling",
                "PII detection and handling",
                "Data retention policies",
                "Right to be forgotten (GDPR)"
            ]
        },
        "compliance": {
            "frameworks": [
                "GDPR (General Data Protection Regulation)",
                "SOX (Sarbanes-Oxley Act)",
                "HIPAA (Health Insurance Portability)",
                "SOC2 (Service Organization Control)"
            ],
            "audit_and_monitoring": [
                "Comprehensive audit logging",
                "Real-time security monitoring",
                "Incident response procedures",
                "Regular compliance assessments"
            ]
        }
    }
    
    print("Security and Compliance Framework:")
    for aspect, details in security_framework.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # Security best practices
    security_best_practices = [
        "Principle of least privilege for all services",
        "Regular security audits and penetration testing",
        "Automated vulnerability scanning and patching",
        "Secure development lifecycle (SDLC)",
        "Incident response plan and procedures",
        "Regular security training for development teams",
        "Third-party security assessments",
        "Continuous security monitoring and alerting"
    ]
    
    print("\nSecurity Best Practices:")
    for i, practice in enumerate(security_best_practices, 1):
        print(f"  {i}. {practice}")
    
    return security_framework

def exercise_6_deployment_and_devops():
    """
    Exercise 6: Design Deployment and DevOps Strategy
    
    Implement:
    - Container orchestration and management
    - CI/CD pipeline automation
    - Infrastructure as code (IaC)
    - Blue-green and canary deployments
    - Monitoring and rollback strategies
    """
    
    print("\n=== Exercise 6: Deployment and DevOps Strategy ===\n")
    
    # Deployment strategies
    deployment_strategies = {
        "container_orchestration": {
            "platform": "Kubernetes or Docker Swarm",
            "containerization": "Docker containers with multi-stage builds",
            "orchestration_features": [
                "Automatic scaling and load balancing",
                "Service discovery and networking",
                "Health checking and self-healing",
                "Rolling updates and rollbacks"
            ]
        },
        "ci_cd_pipeline": {
            "continuous_integration": [
                "Automated testing (unit, integration, e2e)",
                "Code quality checks and linting",
                "Security vulnerability scanning",
                "Automated build and packaging"
            ],
            "continuous_deployment": [
                "Automated deployment to staging",
                "Automated testing in staging",
                "Automated deployment to production",
                "Deployment monitoring and rollback"
            ]
        },
        "deployment_patterns": {
            "blue_green": {
                "description": "Zero-downtime deployment with instant switchover",
                "benefits": "Fast rollback, no downtime",
                "considerations": "Double infrastructure cost during deployment"
            },
            "canary": {
                "description": "Gradual rollout to subset of users",
                "benefits": "Risk mitigation, performance monitoring",
                "considerations": "Complex traffic routing and monitoring"
            },
            "rolling_update": {
                "description": "Gradual replacement of instances",
                "benefits": "Minimal resource overhead",
                "considerations": "Potential for partial failures during update"
            }
        }
    }
    
    print("Deployment and DevOps Strategy:")
    for strategy, details in deployment_strategies.items():
        print(f"\n{strategy.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        print(f"    {sub_key}: {sub_value}")
                elif isinstance(value, list):
                    for item in value:
                        print(f"    - {item}")
                else:
                    print(f"    {value}")
        else:
            print(f"  {details}")
    
    # Infrastructure as Code
    infrastructure_as_code = {
        "tools": [
            "Terraform for cloud infrastructure",
            "Ansible for configuration management",
            "Helm for Kubernetes deployments",
            "CloudFormation for AWS resources"
        ],
        "benefits": [
            "Version-controlled infrastructure",
            "Reproducible environments",
            "Automated provisioning",
            "Infrastructure testing and validation"
        ],
        "best_practices": [
            "Modular and reusable components",
            "Environment-specific configurations",
            "State management and locking",
            "Regular infrastructure updates"
        ]
    }
    
    print("\nInfrastructure as Code:")
    for category, items in infrastructure_as_code.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return deployment_strategies, infrastructure_as_code

def main():
    """Run all microservices data engineering system design exercises"""
    print("Microservices Data Engineering Platform System Design Exercises")
    print("=" * 70)
    
    # Run all exercises
    exercise_1_service_decomposition()
    exercise_2_communication_patterns()
    exercise_3_data_consistency_and_transactions()
    exercise_4_scalability_and_performance()
    exercise_5_security_and_compliance()
    exercise_6_deployment_and_devops()
    
    print("\n" + "=" * 70)
    print("Exercise Summary:")
    print("1. Service Decomposition - Breaking down into microservices")
    print("2. Communication Patterns - Service interaction strategies")
    print("3. Data Consistency - Transaction management and consistency")
    print("4. Scalability and Performance - Horizontal scaling and optimization")
    print("5. Security and Compliance - Security framework and best practices")
    print("6. Deployment and DevOps - CI/CD and infrastructure automation")
    
    print("\nNext Steps:")
    print("- Implement the core microservices architecture")
    print("- Set up service communication and discovery")
    print("- Implement data consistency patterns")
    print("- Configure monitoring and observability")
    print("- Set up CI/CD pipeline and deployment automation")

if __name__ == "__main__":
    main()
