"""
System Design Exercise: Machine Learning Infrastructure and MLOps Platform
=======================================================================

This exercise focuses on designing a comprehensive machine learning infrastructure
and MLOps platform that can handle model development, deployment, monitoring,
and lifecycle management at scale.

Scenario: You're designing an MLOps platform for a financial services company
that needs to deploy and monitor hundreds of ML models in production, handling
real-time predictions and batch scoring with high reliability and compliance.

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

class ModelType(Enum):
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    RECOMMENDATION = "recommendation"
    NLP = "nlp"
    COMPUTER_VISION = "computer_vision"
    TIME_SERIES = "time_series"

class DeploymentType(Enum):
    REAL_TIME = "real_time"
    BATCH = "batch"
    STREAMING = "streaming"
    EDGE = "edge"

@dataclass
class MLModel:
    model_id: str
    name: str
    model_type: ModelType
    version: str
    framework: str
    deployment_type: DeploymentType
    performance_metrics: Dict[str, float]
    created_at: datetime
    last_updated: datetime

@dataclass
class ModelDeployment:
    deployment_id: str
    model_id: str
    environment: str
    replicas: int
    resources: Dict[str, Any]
    health_status: str
    created_at: datetime

def exercise_1_ml_platform_architecture():
    """
    Exercise 1: Design ML Platform Architecture
    
    Requirements:
    - Support 1000+ ML models in production
    - Handle real-time and batch inference
    - Support multiple ML frameworks
    - Ensure model reproducibility and versioning
    - Provide model governance and compliance
    """
    
    print("=== Exercise 1: ML Platform Architecture ===\n")
    
    # Core ML platform components
    ml_platform_components = {
        "model_development": {
            "components": [
                "Jupyter Notebooks and IDEs",
                "Experiment tracking and MLflow",
                "Feature store and management",
                "Model training orchestration",
                "Hyperparameter optimization"
            ],
            "technologies": ["MLflow", "Kubeflow", "Weights & Biases", "SageMaker"],
            "responsibilities": [
                "Model experimentation and development",
                "Feature engineering and selection",
                "Model training and validation",
                "Experiment tracking and reproducibility"
            ]
        },
        "model_registry": {
            "components": [
                "Model versioning and storage",
                "Model metadata management",
                "Model lineage and artifacts",
                "Approval workflows",
                "Model catalog and search"
            ],
            "technologies": ["MLflow Model Registry", "AWS Model Registry", "Azure ML"],
            "responsibilities": [
                "Centralized model storage and versioning",
                "Model approval and governance",
                "Model artifact management",
                "Compliance and audit trails"
            ]
        },
        "model_serving": {
            "components": [
                "Real-time inference endpoints",
                "Batch scoring services",
                "Model load balancing",
                "A/B testing framework",
                "Canary deployments"
            ],
            "technologies": ["TensorFlow Serving", "TorchServe", "Seldon Core", "KServe"],
            "responsibilities": [
                "Model deployment and serving",
                "Inference optimization",
                "Traffic routing and load balancing",
                "Performance monitoring"
            ]
        },
        "mlops_orchestration": {
            "components": [
                "CI/CD pipeline for ML",
                "Model deployment automation",
                "Infrastructure provisioning",
                "Monitoring and alerting",
                "Rollback and recovery"
            ],
            "technologies": ["Kubeflow", "Airflow", "Jenkins", "GitHub Actions"],
            "responsibilities": [
                "Automated model deployment",
                "Pipeline orchestration",
                "Infrastructure management",
                "Operational automation"
            ]
        }
    }
    
    print("ML Platform Architecture Components:")
    for component, details in ml_platform_components.items():
        print(f"\n{component.replace('_', ' ').title()}:")
        print("  Components:")
        for comp in details["components"]:
            print(f"    - {comp}")
        print("  Technologies:")
        for tech in details["technologies"]:
            print(f"    - {tech}")
        print("  Responsibilities:")
        for resp in details["responsibilities"]:
            print(f"    - {resp}")
    
    return ml_platform_components

def exercise_2_model_development_workflow():
    """
    Exercise 2: Design Model Development Workflow
    
    Implement:
    - Experiment tracking and reproducibility
    - Feature engineering and management
    - Model training and validation
    - Hyperparameter optimization
    - Model evaluation and selection
    """
    
    print("\n=== Exercise 2: Model Development Workflow ===\n")
    
    # Model development lifecycle
    development_lifecycle = {
        "data_preparation": {
            "data_sources": [
                "Structured databases (PostgreSQL, MySQL)",
                "Data lakes (S3, Delta Lake)",
                "Streaming data (Kafka, Kinesis)",
                "External APIs and third-party data"
            ],
            "data_quality": [
                "Data validation and profiling",
                "Missing value handling",
                "Outlier detection and treatment",
                "Data consistency checks"
            ],
            "feature_engineering": [
                "Feature extraction and transformation",
                "Feature selection and dimensionality reduction",
                "Temporal feature engineering",
                "Domain-specific feature creation"
            ]
        },
        "model_training": {
            "training_strategies": [
                "Supervised learning (classification, regression)",
                "Unsupervised learning (clustering, dimensionality reduction)",
                "Reinforcement learning",
                "Ensemble methods and model stacking"
            ],
            "validation_approaches": [
                "Cross-validation (k-fold, stratified)",
                "Time-series validation",
                "Holdout validation sets",
                "Business metric validation"
            ],
            "hyperparameter_optimization": [
                "Grid search and random search",
                "Bayesian optimization",
                "Genetic algorithms",
                "Multi-objective optimization"
            ]
        },
        "model_evaluation": {
            "evaluation_metrics": [
                "Classification: Accuracy, Precision, Recall, F1, AUC",
                "Regression: MSE, MAE, R², MAPE",
                "Business metrics: Revenue impact, Cost savings",
                "Fairness metrics: Demographic parity, Equal opportunity"
            ],
            "model_comparison": [
                "Statistical significance testing",
                "Business impact assessment",
                "Performance vs. complexity trade-offs",
                "Interpretability and explainability"
            ]
        }
    }
    
    print("Model Development Lifecycle:")
    for phase, details in development_lifecycle.items():
        print(f"\n{phase.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # Experiment tracking
    experiment_tracking = {
        "tracked_artifacts": [
            "Code version and git commit",
            "Data versions and lineage",
            "Hyperparameters and configuration",
            "Model artifacts and weights",
            "Performance metrics and logs"
        ],
        "reproducibility_guarantees": [
            "Deterministic random seeds",
            "Environment containerization",
            "Dependency version pinning",
            "Data versioning and checksums"
        ],
        "collaboration_features": [
            "Experiment sharing and collaboration",
            "Model comparison dashboards",
            "Comment and discussion threads",
            "Team-based experiment organization"
        ]
    }
    
    print("\nExperiment Tracking and Reproducibility:")
    for aspect, items in experiment_tracking.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return development_lifecycle, experiment_tracking

def exercise_3_model_deployment_and_serving():
    """
    Exercise 3: Design Model Deployment and Serving Infrastructure
    
    Implement:
    - Real-time inference endpoints
    - Batch scoring pipelines
    - Model versioning and rollbacks
    - A/B testing and canary deployments
    - Performance optimization and scaling
    """
    
    print("\n=== Exercise 3: Model Deployment and Serving ===\n")
    
    # Deployment strategies
    deployment_strategies = {
        "real_time_inference": {
            "architecture": [
                "Load balancer for traffic distribution",
                "Model serving containers (Docker/Kubernetes)",
                "Model caching and optimization",
                "Request/response validation",
                "Performance monitoring and alerting"
            ],
            "scaling": [
                "Horizontal scaling based on CPU/memory",
                "Auto-scaling based on request volume",
                "Resource quotas and limits",
                "Graceful degradation under load"
            ],
            "technologies": [
                "TensorFlow Serving for TensorFlow models",
                "TorchServe for PyTorch models",
                "Seldon Core for multi-framework support",
                "KServe for Kubernetes-native serving"
            ]
        },
        "batch_scoring": {
            "architecture": [
                "Scheduled batch jobs",
                "Distributed processing (Spark, Dask)",
                "Result storage and management",
                "Error handling and retry logic",
                "Resource optimization and cost control"
            ],
            "scheduling": [
                "Cron-based scheduling",
                "Event-driven triggers",
                "Dependency-based orchestration",
                "Resource-aware scheduling"
            ],
            "technologies": [
                "Apache Airflow for job orchestration",
                "Kubeflow for ML pipeline management",
                "Apache Spark for large-scale processing",
                "AWS Batch for managed batch computing"
            ]
        },
        "model_versioning": {
            "version_management": [
                "Semantic versioning (major.minor.patch)",
                "Model artifact versioning",
                "Configuration and dependency versioning",
                "Rollback and recovery procedures"
            ],
            "deployment_patterns": [
                "Blue-green deployment for zero downtime",
                "Canary deployment for gradual rollout",
                "Rolling updates for continuous deployment",
                "Shadow deployment for testing"
            ]
        }
    }
    
    print("Model Deployment and Serving Strategies:")
    for strategy, details in deployment_strategies.items():
        print(f"\n{strategy.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # A/B testing framework
    ab_testing = {
        "traffic_routing": [
            "Percentage-based traffic splitting",
            "User-based cohort assignment",
            "Feature flag-based routing",
            "Dynamic traffic allocation"
        ],
        "experiment_management": [
            "Experiment design and setup",
            "Statistical significance testing",
            "Performance monitoring and analysis",
            "Winner selection and promotion"
        ],
        "metrics_tracking": [
            "Business metrics (conversion, revenue)",
            "Model performance metrics",
            "User experience metrics",
            "Operational metrics (latency, throughput)"
        ]
    }
    
    print("\nA/B Testing Framework:")
    for aspect, items in ab_testing.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return deployment_strategies, ab_testing

def exercise_4_model_monitoring_and_observability():
    """
    Exercise 4: Design Model Monitoring and Observability
    
    Implement:
    - Model performance monitoring
    - Data drift detection
    - Prediction quality tracking
    - Infrastructure monitoring
    - Alerting and incident response
    """
    
    print("\n=== Exercise 4: Model Monitoring and Observability ===\n")
    
    # Model monitoring components
    model_monitoring = {
        "performance_monitoring": {
            "accuracy_metrics": [
                "Real-time accuracy tracking",
                "Performance degradation detection",
                "Drift in prediction distributions",
                "Business impact assessment"
            ],
            "latency_monitoring": [
                "Inference latency (p50, p95, p99)",
                "End-to-end response time",
                "Resource utilization tracking",
                "Bottleneck identification"
            ],
            "throughput_monitoring": [
                "Requests per second (RPS)",
                "Concurrent request handling",
                "Queue depth and processing rate",
                "Capacity planning and scaling"
            ]
        },
        "data_quality_monitoring": {
            "data_drift_detection": [
                "Statistical drift detection (KS test, Chi-square)",
                "Distribution comparison (KL divergence)",
                "Feature drift monitoring",
                "Concept drift identification"
            ],
            "data_quality_checks": [
                "Missing value detection",
                "Outlier detection and analysis",
                "Data type and format validation",
                "Business rule validation"
            ],
            "feature_monitoring": [
                "Feature distribution tracking",
                "Feature correlation monitoring",
                "Feature importance changes",
                "Feature engineering validation"
            ]
        },
        "business_impact_monitoring": {
            "key_metrics": [
                "Revenue impact and cost savings",
                "User engagement and satisfaction",
                "Operational efficiency improvements",
                "Risk mitigation and compliance"
            ],
            "alerting_strategies": [
                "Threshold-based alerting",
                "Trend-based anomaly detection",
                "Statistical process control",
                "Machine learning-based alerting"
            ]
        }
    }
    
    print("Model Monitoring and Observability:")
    for category, details in model_monitoring.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # Monitoring tools and infrastructure
    monitoring_tools = {
        "metrics_collection": [
            "Prometheus for time-series metrics",
            "StatsD for application metrics",
            "Custom ML-specific metrics",
            "Business KPI tracking"
        ],
        "visualization": [
            "Grafana for real-time dashboards",
            "Kibana for log analysis",
            "Custom ML monitoring dashboards",
            "Executive reporting dashboards"
        ],
        "alerting": [
            "Prometheus AlertManager",
            "PagerDuty for incident management",
            "Slack for team notifications",
            "Email for critical alerts"
        ]
    }
    
    print("\nMonitoring Tools and Infrastructure:")
    for category, tools in monitoring_tools.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for tool in tools:
            print(f"  - {tool}")
    
    return model_monitoring, monitoring_tools

def exercise_5_mlops_automation():
    """
    Exercise 5: Design MLOps Automation and CI/CD
    
    Implement:
    - Automated model training pipelines
    - Continuous integration for ML code
    - Automated testing and validation
    - Deployment automation and rollbacks
    - Infrastructure as code for ML
    """
    
    print("\n=== Exercise 5: MLOps Automation and CI/CD ===\n")
    
    # MLOps pipeline components
    mlops_pipeline = {
        "continuous_integration": {
            "code_quality": [
                "Automated code linting and formatting",
                "Unit test execution and coverage",
                "Code review automation",
                "Security vulnerability scanning"
            ],
            "ml_specific_checks": [
                "Model code validation",
                "Data schema validation",
                "Feature engineering tests",
                "Model performance regression tests"
            ],
            "testing_strategies": [
                "Unit tests for ML components",
                "Integration tests for pipelines",
                "End-to-end model validation",
                "Performance and load testing"
            ]
        },
        "continuous_training": {
            "automated_training": [
                "Scheduled model retraining",
                "Trigger-based retraining (data drift, performance)",
                "Incremental model updates",
                "Hyperparameter optimization automation"
            ],
            "training_validation": [
                "Automated model evaluation",
                "Performance comparison with baseline",
                "Business metric validation",
                "Automated approval workflows"
            ],
            "model_promotion": [
                "Automated model promotion to staging",
                "A/B testing integration",
                "Production deployment automation",
                "Rollback procedures"
            ]
        },
        "continuous_deployment": {
            "deployment_automation": [
                "Infrastructure provisioning",
                "Model containerization and deployment",
                "Traffic routing and load balancing",
                "Health checks and validation"
            ],
            "rollback_strategies": [
                "Automated rollback triggers",
                "Version-based rollbacks",
                "Traffic shifting strategies",
                "Data consistency validation"
            ]
        }
    }
    
    print("MLOps Pipeline Components:")
    for component, details in mlops_pipeline.items():
        print(f"\n{component.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # Infrastructure as Code for ML
    ml_infrastructure = {
        "containerization": [
            "Docker containers for model serving",
            "Multi-stage builds for optimization",
            "Base image management and security",
            "Container registry and versioning"
        ],
        "orchestration": [
            "Kubernetes for container orchestration",
            "Helm charts for ML deployments",
            "Service mesh for inter-service communication",
            "Resource management and quotas"
        ],
        "automation_tools": [
            "Terraform for infrastructure provisioning",
            "Ansible for configuration management",
            "ArgoCD for GitOps deployment",
            "Tekton for CI/CD pipelines"
        ]
    }
    
    print("\nML Infrastructure as Code:")
    for category, items in ml_infrastructure.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return mlops_pipeline, ml_infrastructure

def exercise_6_governance_and_compliance():
    """
    Exercise 6: Design ML Governance and Compliance Framework
    
    Implement:
    - Model governance and approval workflows
    - Compliance monitoring and reporting
    - Data privacy and security
    - Audit trails and lineage tracking
    - Risk management and mitigation
    """
    
    print("\n=== Exercise 6: ML Governance and Compliance ===\n")
    
    # Governance framework
    governance_framework = {
        "model_governance": {
            "approval_workflows": [
                "Technical review and validation",
                "Business impact assessment",
                "Risk assessment and mitigation",
                "Stakeholder approval and sign-off"
            ],
            "model_lifecycle_management": [
                "Model development standards",
                "Testing and validation requirements",
                "Deployment approval processes",
                "Retirement and archival procedures"
            ],
            "documentation_requirements": [
                "Model design and architecture",
                "Training data and methodology",
                "Performance metrics and validation",
                "Business logic and assumptions"
            ]
        },
        "compliance_monitoring": {
            "regulatory_compliance": [
                "GDPR compliance for data privacy",
                "SOX compliance for financial models",
                "HIPAA compliance for healthcare models",
                "Industry-specific regulations"
            ],
            "compliance_reporting": [
                "Automated compliance dashboards",
                "Regular compliance audits",
                "Incident reporting and tracking",
                "Regulatory submission support"
            ],
            "risk_assessment": [
                "Model risk categorization",
                "Impact assessment and mitigation",
                "Regular risk reviews and updates",
                "Contingency planning"
            ]
        },
        "data_privacy_and_security": {
            "data_protection": [
                "Data encryption at rest and in transit",
                "Access control and authentication",
                "Data anonymization and pseudonymization",
                "Data retention and deletion policies"
            ],
            "privacy_compliance": [
                "Data subject rights management",
                "Consent management and tracking",
                "Data minimization and purpose limitation",
                "Privacy impact assessments"
            ],
            "security_measures": [
                "Secure model development environments",
                "Model artifact security and integrity",
                "API security and rate limiting",
                "Incident detection and response"
            ]
        }
    }
    
    print("ML Governance and Compliance Framework:")
    for aspect, details in governance_framework.items():
        print(f"\n{aspect.replace('_', ' ').title()}:")
        if isinstance(details, dict):
            for key, value in details.items():
                print(f"  {key.replace('_', ' ').title()}:")
                for item in value:
                    print(f"    - {item}")
        else:
            for item in details:
                print(f"    - {item}")
    
    # Audit and lineage tracking
    audit_tracking = {
        "model_lineage": [
            "Data lineage from source to model",
            "Code version and dependency tracking",
            "Training configuration and parameters",
            "Model artifact versioning and storage"
        ],
        "audit_trails": [
            "All model operations and changes",
            "User access and modification logs",
            "Performance and quality metrics",
            "Compliance and governance actions"
        ],
        "reporting_and_analytics": [
            "Governance dashboard and reporting",
            "Compliance status and metrics",
            "Risk assessment and trending",
            "Stakeholder communication tools"
        ]
    }
    
    print("\nAudit and Lineage Tracking:")
    for category, items in audit_tracking.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for item in items:
            print(f"  - {item}")
    
    return governance_framework, audit_tracking

def main():
    """Run all ML infrastructure and MLOps system design exercises"""
    print("Machine Learning Infrastructure and MLOps Platform System Design Exercises")
    print("=" * 80)
    
    # Run all exercises
    exercise_1_ml_platform_architecture()
    exercise_2_model_development_workflow()
    exercise_3_model_deployment_and_serving()
    exercise_4_model_monitoring_and_observability()
    exercise_5_mlops_automation()
    exercise_6_governance_and_compliance()
    
    print("\n" + "=" * 80)
    print("Exercise Summary:")
    print("1. ML Platform Architecture - Core components and infrastructure")
    print("2. Model Development Workflow - Experiment tracking and reproducibility")
    print("3. Model Deployment and Serving - Real-time and batch inference")
    print("4. Model Monitoring and Observability - Performance and drift detection")
    print("5. MLOps Automation - CI/CD and deployment automation")
    print("6. Governance and Compliance - Risk management and regulatory compliance")
    
    print("\nNext Steps:")
    print("- Implement the core ML platform infrastructure")
    print("- Set up experiment tracking and model registry")
    print("- Configure automated training and deployment pipelines")
    print("- Implement comprehensive monitoring and alerting")
    print("- Establish governance and compliance frameworks")

if __name__ == "__main__":
    main()
