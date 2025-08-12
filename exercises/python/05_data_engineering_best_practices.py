"""
Data Engineering Best Practices and Real-World Scenarios
=======================================================

This file contains exercises for data engineering best practices,
production patterns, and real-world scenarios commonly encountered
in industry.
"""

import pandas as pd
import numpy as np
import json
import logging
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
import hashlib
import zipfile
import tempfile
from dataclasses import dataclass
from enum import Enum
import yaml
import requests
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Exercise 1: Production-Ready Data Pipeline Architecture
def exercise_1_production_pipeline_architecture():
    """
    Exercise 1: Production-Ready Data Pipeline Architecture
    
    Design and implement production-ready data pipeline patterns:
    1. Configuration management and environment handling
    2. Error handling and retry mechanisms
    3. Monitoring and observability
    4. Security and data governance
    5. Testing and validation frameworks
    """
    
    # 1. Configuration Management
    class PipelineConfig:
        """Configuration management for data pipelines"""
        
        def __init__(self, config_path: str = None):
            self.config_path = config_path or 'pipeline_config.yaml'
            self.config = self._load_config()
            self.environment = os.getenv('ENVIRONMENT', 'development')
            
        def _load_config(self) -> Dict[str, Any]:
            """Load configuration from YAML file"""
            try:
                if os.path.exists(self.config_path):
                    with open(self.config_path, 'r') as f:
                        return yaml.safe_load(f)
                else:
                    return self._get_default_config()
            except Exception as e:
                logger.warning(f"Failed to load config from {self.config_path}: {e}")
                return self._get_default_config()
        
        def _get_default_config(self) -> Dict[str, Any]:
            """Get default configuration"""
            return {
                'database': {
                    'host': os.getenv('DB_HOST', 'localhost'),
                    'port': int(os.getenv('DB_PORT', 5432)),
                    'database': os.getenv('DB_NAME', 'data_warehouse'),
                    'username': os.getenv('DB_USER', 'user'),
                    'password': os.getenv('DB_PASSWORD', 'password')
                },
                'storage': {
                    's3_bucket': os.getenv('S3_BUCKET', 'data-lake-bucket'),
                    'local_path': os.getenv('LOCAL_PATH', './data')
                },
                'processing': {
                    'batch_size': int(os.getenv('BATCH_SIZE', 10000)),
                    'max_workers': int(os.getenv('MAX_WORKERS', 4)),
                    'timeout_seconds': int(os.getenv('TIMEOUT_SECONDS', 3600))
                },
                'monitoring': {
                    'metrics_enabled': os.getenv('METRICS_ENABLED', 'true').lower() == 'true',
                    'alerting_enabled': os.getenv('ALERTING_ENABLED', 'true').lower() == 'true',
                    'log_level': os.getenv('LOG_LEVEL', 'INFO')
                }
            }
        
        def get(self, key: str, default: Any = None) -> Any:
            """Get configuration value"""
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
        
        def get_environment_specific(self, key: str, default: Any = None) -> Any:
            """Get environment-specific configuration"""
            env_key = f"{self.environment}.{key}"
            return self.get(env_key, self.get(key, default))
    
    # 2. Error Handling and Retry Mechanisms
    class RetryHandler:
        """Retry mechanism for failed operations"""
        
        def __init__(self, max_retries: int = 3, backoff_factor: float = 2.0):
            self.max_retries = max_retries
            self.backoff_factor = backoff_factor
        
        def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
            """Execute function with retry logic"""
            
            last_exception = None
            
            for attempt in range(self.max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    
                    if attempt < self.max_retries:
                        wait_time = self.backoff_factor ** attempt
                        logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"All {self.max_retries + 1} attempts failed. Last error: {e}")
            
            raise last_exception
    
    # 3. Monitoring and Observability
    class PipelineMetrics:
        """Pipeline metrics and monitoring"""
        
        def __init__(self, pipeline_name: str):
            self.pipeline_name = pipeline_name
            self.start_time = None
            self.end_time = None
            self.metrics = {
                'records_processed': 0,
                'records_failed': 0,
                'processing_time_seconds': 0,
                'memory_usage_mb': 0,
                'error_count': 0
            }
            self.checkpoints = []
        
        def start_pipeline(self):
            """Start pipeline execution tracking"""
            self.start_time = datetime.now()
            self.add_checkpoint('pipeline_started')
            logger.info(f"Pipeline {self.pipeline_name} started at {self.start_time}")
        
        def end_pipeline(self, success: bool = True):
            """End pipeline execution tracking"""
            self.end_time = datetime.now()
            
            if self.start_time:
                self.metrics['processing_time_seconds'] = (
                    self.end_time - self.start_time
                ).total_seconds()
            
            self.add_checkpoint('pipeline_completed' if success else 'pipeline_failed')
            
            logger.info(f"Pipeline {self.pipeline_name} completed in {self.metrics['processing_time_seconds']:.2f}s")
        
        def add_checkpoint(self, checkpoint_name: str, metadata: Dict[str, Any] = None):
            """Add execution checkpoint"""
            checkpoint = {
                'name': checkpoint_name,
                'timestamp': datetime.now().isoformat(),
                'metadata': metadata or {}
            }
            self.checkpoints.append(checkpoint)
        
        def update_metric(self, metric_name: str, value: Any):
            """Update metric value"""
            if metric_name in self.metrics:
                if isinstance(self.metrics[metric_name], (int, float)):
                    self.metrics[metric_name] = value
                else:
                    logger.warning(f"Cannot update non-numeric metric: {metric_name}")
        
        def increment_metric(self, metric_name: str, increment: int = 1):
            """Increment metric value"""
            if metric_name in self.metrics and isinstance(self.metrics[metric_name], (int, float)):
                self.metrics[metric_name] += increment
        
        def get_summary(self) -> Dict[str, Any]:
            """Get pipeline execution summary"""
            return {
                'pipeline_name': self.pipeline_name,
                'start_time': self.start_time.isoformat() if self.start_time else None,
                'end_time': self.end_time.isoformat() if self.end_time else None,
                'metrics': self.metrics.copy(),
                'checkpoints': self.checkpoints.copy(),
                'success': self.end_time is not None and len([c for c in self.checkpoints if 'failed' in c['name']]) == 0
            }
    
    # 4. Security and Data Governance
    class DataGovernance:
        """Data governance and security utilities"""
        
        def __init__(self):
            self.sensitive_columns = set()
            self.encryption_keys = {}
            self.access_controls = {}
        
        def identify_sensitive_data(self, df: pd.DataFrame) -> List[str]:
            """Identify potentially sensitive columns"""
            
            sensitive_patterns = [
                'ssn', 'social_security', 'credit_card', 'cc_', 'password',
                'secret', 'key', 'token', 'auth', 'private', 'personal',
                'address', 'phone', 'email', 'birth', 'age', 'income'
            ]
            
            sensitive_columns = []
            
            for col in df.columns:
                col_lower = col.lower()
                if any(pattern in col_lower for pattern in sensitive_patterns):
                    sensitive_columns.append(col)
                    self.sensitive_columns.add(col)
            
            return sensitive_columns
        
        def mask_sensitive_data(self, df: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
            """Mask sensitive data columns"""
            
            if columns is None:
                columns = list(self.sensitive_columns)
            
            masked_df = df.copy()
            
            for col in columns:
                if col in masked_df.columns:
                    if masked_df[col].dtype == 'object':
                        # Mask string data
                        masked_df[col] = masked_df[col].astype(str).apply(
                            lambda x: '***MASKED***' if pd.notna(x) and x != 'nan' else x
                        )
                    else:
                        # Mask numeric data
                        masked_df[col] = -999999
            
            return masked_df
        
        def validate_data_access(self, user_id: str, dataset_name: str) -> bool:
            """Validate user access to dataset"""
            
            # Simple access control (in production, use proper authentication)
            if dataset_name in self.access_controls:
                allowed_users = self.access_controls[dataset_name]
                return user_id in allowed_users
            
            return True  # Default to allow if no restrictions defined
        
        def audit_data_access(self, user_id: str, dataset_name: str, action: str):
            """Audit data access for compliance"""
            
            audit_log = {
                'timestamp': datetime.now().isoformat(),
                'user_id': user_id,
                'dataset_name': dataset_name,
                'action': action,
                'ip_address': '127.0.0.1',  # In production, get actual IP
                'session_id': hashlib.md5(f"{user_id}_{time.time()}".encode()).hexdigest()
            }
            
            logger.info(f"Data access audit: {audit_log}")
            return audit_log
    
    # 5. Testing and Validation Framework
    class DataValidationFramework:
        """Comprehensive data validation framework"""
        
        def __init__(self):
            self.validation_rules = {}
            self.validation_results = {}
        
        def add_validation_rule(self, rule_name: str, rule_config: Dict[str, Any]):
            """Add a validation rule"""
            self.validation_rules[rule_name] = rule_config
        
        def validate_dataset(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
            """Validate dataset against all rules"""
            
            validation_results = {
                'dataset_name': dataset_name,
                'validation_timestamp': datetime.now().isoformat(),
                'total_records': len(df),
                'passed_rules': 0,
                'failed_rules': 0,
                'rule_results': {},
                'overall_score': 0.0
            }
            
            for rule_name, rule_config in self.validation_rules.items():
                rule_result = self._execute_validation_rule(df, rule_config)
                validation_results['rule_results'][rule_name] = rule_result
                
                if rule_result['passed']:
                    validation_results['passed_rules'] += 1
                else:
                    validation_results['failed_rules'] += 1
            
            # Calculate overall score
            total_rules = len(self.validation_rules)
            if total_rules > 0:
                validation_results['overall_score'] = validation_results['passed_rules'] / total_rules
            
            self.validation_results[dataset_name] = validation_results
            return validation_results
        
        def _execute_validation_rule(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Execute a single validation rule"""
            
            rule_result = {
                'rule_name': rule_config.get('name', 'unknown'),
                'rule_type': rule_config.get('type', 'unknown'),
                'passed': False,
                'details': {},
                'error_message': None
            }
            
            try:
                if rule_config['type'] == 'completeness':
                    rule_result = self._validate_completeness(df, rule_config)
                elif rule_config['type'] == 'uniqueness':
                    rule_result = self._validate_uniqueness(df, rule_config)
                elif rule_config['type'] == 'range':
                    rule_result = self._validate_range(df, rule_config)
                elif rule_config['type'] == 'format':
                    rule_result = self._validate_format(df, rule_config)
                elif rule_config['type'] == 'business_logic':
                    rule_result = self._validate_business_logic(df, rule_config)
                else:
                    rule_result['error_message'] = f"Unknown rule type: {rule_config['type']}"
            
            except Exception as e:
                rule_result['error_message'] = str(e)
                rule_result['passed'] = False
            
            return rule_result
        
        def _validate_completeness(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Validate data completeness"""
            
            column = rule_config['column']
            threshold = rule_config.get('threshold', 0.95)
            
            if column not in df.columns:
                return {
                    'rule_name': rule_config.get('name', 'completeness'),
                    'rule_type': 'completeness',
                    'passed': False,
                    'details': {'error': f'Column {column} not found'},
                    'error_message': f'Column {column} not found'
                }
            
            null_count = df[column].isnull().sum()
            completeness_rate = (len(df) - null_count) / len(df)
            
            return {
                'rule_name': rule_config.get('name', 'completeness'),
                'rule_type': 'completeness',
                'passed': completeness_rate >= threshold,
                'details': {
                    'column': column,
                    'completeness_rate': completeness_rate,
                    'threshold': threshold,
                    'null_count': null_count
                }
            }
        
        def _validate_uniqueness(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Validate data uniqueness"""
            
            column = rule_config['column']
            threshold = rule_config.get('threshold', 0.99)
            
            if column not in df.columns:
                return {
                    'rule_name': rule_config.get('name', 'uniqueness'),
                    'rule_type': 'uniqueness',
                    'passed': False,
                    'details': {'error': f'Column {column} not found'},
                    'error_message': f'Column {column} not found'
                }
            
            unique_count = df[column].nunique()
            uniqueness_rate = unique_count / len(df)
            
            return {
                'rule_name': rule_config.get('name', 'uniqueness'),
                'rule_type': 'uniqueness',
                'passed': uniqueness_rate >= threshold,
                'details': {
                    'column': column,
                    'uniqueness_rate': uniqueness_rate,
                    'threshold': threshold,
                    'unique_count': unique_count
                }
            }
        
        def _validate_range(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Validate data range"""
            
            column = rule_config['column']
            min_val = rule_config.get('min')
            max_val = rule_config.get('max')
            threshold = rule_config.get('threshold', 0.95)
            
            if column not in df.columns:
                return {
                    'rule_name': rule_config.get('name', 'range'),
                    'rule_type': 'range',
                    'passed': False,
                    'details': {'error': f'Column {column} not found'},
                    'error_message': f'Column {column} not found'
                }
            
            if min_val is not None and max_val is not None:
                valid_mask = (df[column] >= min_val) & (df[column] <= max_val)
            elif min_val is not None:
                valid_mask = df[column] >= min_val
            elif max_val is not None:
                valid_mask = df[column] <= max_val
            else:
                return {
                    'rule_name': rule_config.get('name', 'range'),
                    'rule_type': 'range',
                    'passed': False,
                    'details': {'error': 'No min/max values specified'},
                    'error_message': 'No min/max values specified'
                }
            
            valid_count = valid_mask.sum()
            range_rate = valid_count / len(df)
            
            return {
                'rule_name': rule_config.get('name', 'range'),
                'rule_type': 'range',
                'passed': range_rate >= threshold,
                'details': {
                    'column': column,
                    'range_rate': range_rate,
                    'threshold': threshold,
                    'valid_count': valid_count,
                    'min_value': min_val,
                    'max_value': max_val
                }
            }
        
        def _validate_format(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Validate data format"""
            
            column = rule_config['column']
            pattern = rule_config.get('pattern')
            threshold = rule_config.get('threshold', 0.95)
            
            if column not in df.columns:
                return {
                    'rule_name': rule_config.get('name', 'format'),
                    'rule_type': 'format',
                    'passed': False,
                    'details': {'error': f'Column {column} not found'},
                    'error_message': f'Column {column} not found'
                }
            
            if not pattern:
                return {
                    'rule_name': rule_config.get('name', 'format'),
                    'rule_type': 'format',
                    'passed': False,
                    'details': {'error': 'No pattern specified'},
                    'error_message': 'No pattern specified'
                }
            
            # Simple pattern matching (in production, use regex)
            if pattern == 'email':
                valid_mask = df[column].astype(str).str.contains('@', na=False)
            elif pattern == 'phone':
                valid_mask = df[column].astype(str).str.contains(r'\d{10}', na=False)
            else:
                valid_mask = df[column].notna()
            
            valid_count = valid_mask.sum()
            format_rate = valid_count / len(df)
            
            return {
                'rule_name': rule_config.get('name', 'format'),
                'rule_type': 'format',
                'passed': format_rate >= threshold,
                'details': {
                    'column': column,
                    'format_rate': format_rate,
                    'threshold': threshold,
                    'valid_count': valid_count,
                    'pattern': pattern
                }
            }
        
        def _validate_business_logic(self, df: pd.DataFrame, rule_config: Dict[str, Any]) -> Dict[str, Any]:
            """Validate business logic rules"""
            
            rule_name = rule_config.get('name', 'business_logic')
            condition = rule_config.get('condition')
            threshold = rule_config.get('threshold', 0.95)
            
            if not condition:
                return {
                    'rule_name': rule_name,
                    'rule_type': 'business_logic',
                    'passed': False,
                    'details': {'error': 'No condition specified'},
                    'error_message': 'No condition specified'
                }
            
            try:
                # Evaluate business logic condition
                if condition == 'positive_amounts':
                    valid_mask = df['amount'] > 0
                elif condition == 'valid_dates':
                    valid_mask = pd.to_datetime(df['date'], errors='coerce').notna()
                elif condition == 'customer_age_valid':
                    valid_mask = (df['age'] >= 0) & (df['age'] <= 120)
                else:
                    valid_mask = df.notna().all(axis=1)  # Default to all non-null
                
                valid_count = valid_mask.sum()
                logic_rate = valid_count / len(df)
                
                return {
                    'rule_name': rule_name,
                    'rule_type': 'business_logic',
                    'passed': logic_rate >= threshold,
                    'details': {
                        'condition': condition,
                        'logic_rate': logic_rate,
                        'threshold': threshold,
                        'valid_count': valid_count
                    }
                }
            
            except Exception as e:
                return {
                    'rule_name': rule_name,
                    'rule_type': 'business_logic',
                    'passed': False,
                    'details': {'error': str(e)},
                    'error_message': str(e)
                }
    
    # Create and configure components
    config = PipelineConfig()
    retry_handler = RetryHandler(max_retries=3)
    metrics = PipelineMetrics('production_pipeline')
    governance = DataGovernance()
    validation = DataValidationFramework()
    
    # Add validation rules
    validation.add_validation_rule('customer_id_completeness', {
        'name': 'customer_id_completeness',
        'type': 'completeness',
        'column': 'customer_id',
        'threshold': 0.99
    })
    
    validation.add_validation_rule('amount_range', {
        'name': 'amount_range',
        'type': 'range',
        'column': 'amount',
        'min': 0,
        'max': 10000,
        'threshold': 0.95
    })
    
    validation.add_validation_rule('positive_amounts', {
        'name': 'positive_amounts',
        'type': 'business_logic',
        'condition': 'positive_amounts',
        'threshold': 0.99
    })
    
    return {
        'config': config,
        'retry_handler': retry_handler,
        'metrics': metrics,
        'governance': governance,
        'validation': validation
    }

# Exercise 2: Real-World Data Engineering Scenarios
def exercise_2_real_world_scenarios():
    """
    Exercise 2: Real-World Data Engineering Scenarios
    
    Implement solutions for common real-world scenarios:
    1. Data migration and legacy system integration
    2. Multi-tenant data architecture
    3. Real-time data synchronization
    4. Data lineage and impact analysis
    5. Disaster recovery and backup strategies
    """
    
    # 1. Data Migration and Legacy System Integration
    class LegacySystemIntegrator:
        """Integrate with legacy systems and migrate data"""
        
        def __init__(self):
            self.legacy_connections = {}
            self.migration_log = []
        
        def connect_legacy_system(self, system_name: str, connection_config: Dict[str, Any]):
            """Connect to legacy system"""
            
            # Simulate legacy system connection
            self.legacy_connections[system_name] = {
                'config': connection_config,
                'connected': True,
                'last_connection': datetime.now(),
                'schema_info': self._get_legacy_schema(system_name)
            }
            
            logger.info(f"Connected to legacy system: {system_name}")
        
        def _get_legacy_schema(self, system_name: str) -> Dict[str, Any]:
            """Get legacy system schema information"""
            
            # Simulate schema discovery
            if 'mainframe' in system_name.lower():
                return {
                    'tables': ['CUSTOMER', 'TRANSACTION', 'ACCOUNT'],
                    'data_types': ['COBOL', 'EBCDIC'],
                    'encoding': 'EBCDIC',
                    'date_format': 'YYYYMMDD'
                }
            elif 'oracle' in system_name.lower():
                return {
                    'tables': ['customers', 'transactions', 'accounts'],
                    'data_types': ['VARCHAR2', 'NUMBER', 'DATE'],
                    'encoding': 'UTF-8',
                    'date_format': 'DD-MON-YYYY'
                }
            else:
                return {
                    'tables': ['unknown'],
                    'data_types': ['unknown'],
                    'encoding': 'unknown',
                    'date_format': 'unknown'
                }
        
        def migrate_data(self, source_system: str, target_system: str, 
                        table_mapping: Dict[str, str]) -> Dict[str, Any]:
            """Migrate data between systems"""
            
            migration_result = {
                'source_system': source_system,
                'target_system': target_system,
                'start_time': datetime.now(),
                'table_mappings': table_mapping,
                'migration_status': 'in_progress',
                'records_migrated': 0,
                'errors': []
            }
            
            try:
                for source_table, target_table in table_mapping.items():
                    logger.info(f"Migrating {source_table} to {target_table}")
                    
                    # Simulate data migration
                    records_migrated = np.random.randint(1000, 10000)
                    migration_result['records_migrated'] += records_migrated
                    
                    # Simulate potential errors
                    if np.random.random() < 0.1:  # 10% chance of error
                        error = f"Migration error for table {source_table}"
                        migration_result['errors'].append(error)
                        logger.warning(error)
                
                migration_result['migration_status'] = 'completed'
                migration_result['end_time'] = datetime.now()
                
                # Log migration
                self.migration_log.append(migration_result)
                
            except Exception as e:
                migration_result['migration_status'] = 'failed'
                migration_result['errors'].append(str(e))
                migration_result['end_time'] = datetime.now()
            
            return migration_result
    
    # 2. Multi-Tenant Data Architecture
    class MultiTenantArchitecture:
        """Multi-tenant data architecture implementation"""
        
        def __init__(self):
            self.tenants = {}
            self.tenant_data = {}
            self.isolation_level = 'schema'  # schema, database, or row
        
        def create_tenant(self, tenant_id: str, tenant_config: Dict[str, Any]):
            """Create a new tenant"""
            
            self.tenants[tenant_id] = {
                'id': tenant_id,
                'name': tenant_config.get('name', f'Tenant_{tenant_id}'),
                'created_at': datetime.now(),
                'status': 'active',
                'config': tenant_config,
                'data_sources': tenant_config.get('data_sources', []),
                'storage_quota_gb': tenant_config.get('storage_quota_gb', 100)
            }
            
            # Initialize tenant data storage
            if self.isolation_level == 'schema':
                self.tenant_data[tenant_id] = {
                    'schema_name': f'tenant_{tenant_id}',
                    'tables': {},
                    'data_size_gb': 0
                }
            
            logger.info(f"Created tenant: {tenant_id}")
        
        def isolate_tenant_data(self, tenant_id: str, data: pd.DataFrame, 
                               table_name: str) -> pd.DataFrame:
            """Isolate data for specific tenant"""
            
            if tenant_id not in self.tenants:
                raise ValueError(f"Tenant {tenant_id} not found")
            
            # Add tenant isolation
            isolated_data = data.copy()
            
            if self.isolation_level == 'row':
                isolated_data['tenant_id'] = tenant_id
            elif self.isolation_level == 'schema':
                # Prefix table names with tenant schema
                isolated_data['_tenant_schema'] = f'tenant_{tenant_id}'
            
            # Store tenant data
            if tenant_id in self.tenant_data:
                self.tenant_data[tenant_id]['tables'][table_name] = {
                    'record_count': len(isolated_data),
                    'columns': list(isolated_data.columns),
                    'last_updated': datetime.now()
                }
            
            return isolated_data
        
        def get_tenant_data_summary(self, tenant_id: str) -> Dict[str, Any]:
            """Get summary of tenant data usage"""
            
            if tenant_id not in self.tenants:
                return {}
            
            tenant_info = self.tenants[tenant_id]
            data_info = self.tenant_data.get(tenant_id, {})
            
            return {
                'tenant_id': tenant_id,
                'tenant_name': tenant_info['name'],
                'status': tenant_info['status'],
                'created_at': tenant_info['created_at'].isoformat(),
                'data_tables': len(data_info.get('tables', {})),
                'total_records': sum(
                    table_info.get('record_count', 0) 
                    for table_info in data_info.get('tables', {}).values()
                ),
                'storage_quota_gb': tenant_info['storage_quota_gb'],
                'data_size_gb': data_info.get('data_size_gb', 0)
            }
    
    # 3. Real-Time Data Synchronization
    class RealTimeDataSync:
        """Real-time data synchronization between systems"""
        
        def __init__(self):
            self.sync_configs = {}
            self.sync_status = {}
            self.change_log = []
        
        def configure_sync(self, sync_id: str, source_config: Dict[str, Any], 
                          target_config: Dict[str, Any], sync_rules: Dict[str, Any]):
            """Configure data synchronization"""
            
            self.sync_configs[sync_id] = {
                'source': source_config,
                'target': target_config,
                'rules': sync_rules,
                'created_at': datetime.now(),
                'last_sync': None,
                'status': 'configured'
            }
            
            self.sync_status[sync_id] = {
                'last_sync_time': None,
                'records_synced': 0,
                'sync_errors': 0,
                'is_running': False
            }
            
            logger.info(f"Configured sync: {sync_id}")
        
        def detect_changes(self, source_data: pd.DataFrame, 
                          previous_state: pd.DataFrame) -> Dict[str, pd.DataFrame]:
            """Detect changes in source data"""
            
            changes = {
                'inserted': pd.DataFrame(),
                'updated': pd.DataFrame(),
                'deleted': pd.DataFrame()
            }
            
            if previous_state is None or len(previous_state) == 0:
                # First sync - all data is new
                changes['inserted'] = source_data
                return changes
            
            # Find inserted records
            if 'id' in source_data.columns and 'id' in previous_state.columns:
                new_ids = set(source_data['id']) - set(previous_state['id'])
                if new_ids:
                    changes['inserted'] = source_data[source_data['id'].isin(new_ids)]
            
            # Find deleted records
            if 'id' in source_data.columns and 'id' in previous_state.columns:
                deleted_ids = set(previous_state['id']) - set(source_data['id'])
                if deleted_ids:
                    changes['deleted'] = previous_state[previous_state['id'].isin(deleted_ids)]
            
            # Find updated records (simplified)
            if 'id' in source_data.columns and 'id' in previous_state.columns:
                common_ids = set(source_data['id']) & set(previous_state['id'])
                if common_ids:
                    # Compare values for common records
                    source_common = source_data[source_data['id'].isin(common_ids)]
                    prev_common = previous_state[previous_state['id'].isin(common_ids)]
                    
                    # Simple update detection (in production, use more sophisticated diff)
                    if len(source_common) > 0:
                        changes['updated'] = source_common
            
            return changes
        
        def sync_changes(self, sync_id: str, changes: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
            """Synchronize detected changes"""
            
            if sync_id not in self.sync_configs:
                raise ValueError(f"Sync {sync_id} not configured")
            
            sync_result = {
                'sync_id': sync_id,
                'sync_time': datetime.now(),
                'changes_synced': {},
                'errors': [],
                'status': 'completed'
            }
            
            try:
                self.sync_status[sync_id]['is_running'] = True
                
                for change_type, data in changes.items():
                    if len(data) > 0:
                        # Simulate sync operation
                        records_synced = len(data)
                        sync_result['changes_synced'][change_type] = records_synced
                        
                        # Update sync status
                        self.sync_status[sync_id]['records_synced'] += records_synced
                        
                        # Log change
                        change_log_entry = {
                            'sync_id': sync_id,
                            'change_type': change_type,
                            'records_count': records_synced,
                            'timestamp': datetime.now().isoformat()
                        }
                        self.change_log.append(change_log_entry)
                        
                        logger.info(f"Synced {change_type}: {records_synced} records")
                
                self.sync_status[sync_id]['last_sync_time'] = datetime.now()
                
            except Exception as e:
                sync_result['status'] = 'failed'
                sync_result['errors'].append(str(e))
                self.sync_status[sync_id]['sync_errors'] += 1
                logger.error(f"Sync failed: {e}")
            
            finally:
                self.sync_status[sync_id]['is_running'] = False
            
            return sync_result
    
    # 4. Data Lineage and Impact Analysis
    class DataLineageTracker:
        """Track data lineage and analyze impact of changes"""
        
        def __init__(self):
            self.lineage_graph = {}
            self.data_flows = []
            self.dependencies = {}
        
        def track_data_flow(self, source: str, target: str, 
                           transformation: str, metadata: Dict[str, Any] = None):
            """Track data flow between systems"""
            
            flow_id = f"{source}_{target}_{int(time.time())}"
            
            flow_record = {
                'flow_id': flow_id,
                'source': source,
                'target': target,
                'transformation': transformation,
                'timestamp': datetime.now().isoformat(),
                'metadata': metadata or {}
            }
            
            self.data_flows.append(flow_record)
            
            # Update lineage graph
            if source not in self.lineage_graph:
                self.lineage_graph[source] = {'downstream': [], 'upstream': []}
            if target not in self.lineage_graph:
                self.lineage_graph[target] = {'downstream': [], 'upstream': []}
            
            self.lineage_graph[source]['downstream'].append(target)
            self.lineage_graph[target]['upstream'].append(source)
            
            logger.info(f"Tracked data flow: {source} -> {target}")
        
        def analyze_impact(self, component: str, change_type: str = 'modification') -> Dict[str, Any]:
            """Analyze impact of changes on data lineage"""
            
            if component not in self.lineage_graph:
                return {'error': f'Component {component} not found in lineage'}
            
            impact_analysis = {
                'component': component,
                'change_type': change_type,
                'analysis_time': datetime.now().isoformat(),
                'downstream_impact': [],
                'upstream_impact': [],
                'total_impacted_components': 0
            }
            
            # Analyze downstream impact
            visited = set()
            queue = [component]
            
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                
                visited.add(current)
                
                if current in self.lineage_graph:
                    downstream = self.lineage_graph[current]['downstream']
                    for downstream_component in downstream:
                        if downstream_component not in visited:
                            impact_analysis['downstream_impact'].append(downstream_component)
                            queue.append(downstream_component)
            
            # Analyze upstream impact
            visited = set()
            queue = [component]
            
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                
                visited.add(current)
                
                if current in self.lineage_graph:
                    upstream = self.lineage_graph[current]['upstream']
                    for upstream_component in upstream:
                        if upstream_component not in visited:
                            impact_analysis['upstream_impact'].append(upstream_component)
                            queue.append(upstream_component)
            
            impact_analysis['total_impacted_components'] = (
                len(impact_analysis['downstream_impact']) + 
                len(impact_analysis['upstream_impact'])
            )
            
            return impact_analysis
        
        def get_lineage_path(self, source: str, target: str) -> List[str]:
            """Get lineage path between two components"""
            
            if source not in self.lineage_graph or target not in self.lineage_graph:
                return []
            
            # Simple BFS to find path
            queue = [(source, [source])]
            visited = set()
            
            while queue:
                current, path = queue.pop(0)
                
                if current == target:
                    return path
                
                if current in visited:
                    continue
                
                visited.add(current)
                
                if current in self.lineage_graph:
                    for downstream in self.lineage_graph[current]['downstream']:
                        if downstream not in visited:
                            queue.append((downstream, path + [downstream]))
            
            return []
    
    # 5. Disaster Recovery and Backup Strategies
    class DisasterRecoveryManager:
        """Manage disaster recovery and backup strategies"""
        
        def __init__(self):
            self.backup_configs = {}
            self.recovery_plans = {}
            self.backup_history = []
        
        def configure_backup(self, backup_id: str, config: Dict[str, Any]):
            """Configure backup strategy"""
            
            self.backup_configs[backup_id] = {
                'id': backup_id,
                'source_systems': config.get('source_systems', []),
                'backup_frequency': config.get('frequency', 'daily'),
                'retention_days': config.get('retention_days', 30),
                'backup_type': config.get('type', 'full'),  # full, incremental, differential
                'storage_location': config.get('storage_location', 'local'),
                'encryption_enabled': config.get('encryption_enabled', True),
                'created_at': datetime.now()
            }
            
            logger.info(f"Configured backup: {backup_id}")
        
        def create_recovery_plan(self, plan_id: str, config: Dict[str, Any]):
            """Create disaster recovery plan"""
            
            self.recovery_plans[plan_id] = {
                'id': plan_id,
                'name': config.get('name', f'Recovery_Plan_{plan_id}'),
                'rto_hours': config.get('rto_hours', 4),  # Recovery Time Objective
                'rpo_hours': config.get('rpo_hours', 1),  # Recovery Point Objective
                'critical_systems': config.get('critical_systems', []),
                'recovery_steps': config.get('recovery_steps', []),
                'backup_dependencies': config.get('backup_dependencies', []),
                'created_at': datetime.now()
            }
            
            logger.info(f"Created recovery plan: {plan_id}")
        
        def simulate_disaster_recovery(self, plan_id: str, scenario: str) -> Dict[str, Any]:
            """Simulate disaster recovery scenario"""
            
            if plan_id not in self.recovery_plans:
                return {'error': f'Recovery plan {plan_id} not found'}
            
            plan = self.recovery_plans[plan_id]
            
            recovery_simulation = {
                'plan_id': plan_id,
                'scenario': scenario,
                'simulation_time': datetime.now().isoformat(),
                'rto_target_hours': plan['rto_hours'],
                'rpo_target_hours': plan['rpo_hours'],
                'recovery_steps': [],
                'actual_rto_hours': 0,
                'actual_rpo_hours': 0,
                'success': True,
                'errors': []
            }
            
            start_time = datetime.now()
            
            try:
                # Simulate recovery steps
                for i, step in enumerate(plan['recovery_steps']):
                    step_start = datetime.now()
                    
                    # Simulate step execution
                    step_duration = np.random.uniform(0.1, 2.0)  # 6 minutes to 2 hours
                    time.sleep(step_duration / 1000)  # Scale down for simulation
                    
                    step_result = {
                        'step_number': i + 1,
                        'step_description': step,
                        'start_time': step_start.isoformat(),
                        'duration_hours': step_duration,
                        'status': 'completed'
                    }
                    
                    recovery_simulation['recovery_steps'].append(step_result)
                    
                    # Simulate potential failures
                    if np.random.random() < 0.1:  # 10% chance of step failure
                        step_result['status'] = 'failed'
                        step_result['error'] = f'Simulated failure in step {i + 1}'
                        recovery_simulation['errors'].append(step_result['error'])
                        recovery_simulation['success'] = False
                        break
                
                end_time = datetime.now()
                recovery_simulation['actual_rto_hours'] = (
                    end_time - start_time
                ).total_seconds() / 3600
                
                # Calculate RPO (simplified)
                recovery_simulation['actual_rpo_hours'] = np.random.uniform(
                    0.5, recovery_simulation['actual_rto_hours']
                )
                
                # Check if RTO and RPO targets were met
                rto_met = recovery_simulation['actual_rto_hours'] <= plan['rto_hours']
                rpo_met = recovery_simulation['actual_rpo_hours'] <= plan['rpo_hours']
                
                recovery_simulation['rto_met'] = rto_met
                recovery_simulation['rpo_met'] = rpo_met
                
            except Exception as e:
                recovery_simulation['success'] = False
                recovery_simulation['errors'].append(str(e))
            
            return recovery_simulation
    
    # Create components
    legacy_integrator = LegacySystemIntegrator()
    multi_tenant = MultiTenantArchitecture()
    real_time_sync = RealTimeDataSync()
    lineage_tracker = DataLineageTracker()
    disaster_recovery = DisasterRecoveryManager()
    
    return {
        'legacy_integrator': legacy_integrator,
        'multi_tenant': multi_tenant,
        'real_time_sync': real_time_sync,
        'lineage_tracker': lineage_tracker,
        'disaster_recovery': disaster_recovery
    }

# Main execution function
def run_all_best_practices_exercises():
    """Run all best practices and real-world scenario exercises"""
    
    logger.info("Starting Data Engineering Best Practices Exercises...")
    
    # Exercise 1: Production Pipeline Architecture
    logger.info("\n=== Exercise 1: Production Pipeline Architecture ===")
    production_architecture = exercise_1_production_pipeline_architecture()
    logger.info("Production pipeline architecture implemented")
    
    # Exercise 2: Real-World Scenarios
    logger.info("\n=== Exercise 2: Real-World Scenarios ===")
    real_world_scenarios = exercise_2_real_world_scenarios()
    logger.info("Real-world scenarios implemented")
    
    logger.info("\nAll best practices exercises completed!")
    
    return {
        'production_architecture': production_architecture,
        'real_world_scenarios': real_world_scenarios
    }

if __name__ == "__main__":
    # Run all best practices exercises
    results = run_all_best_practices_exercises()
    
    # Display summary
    print("\n" + "="*60)
    print("DATA ENGINEERING BEST PRACTICES EXERCISES SUMMARY")
    print("="*60)
    
    print("\n1. Production Pipeline Architecture:")
    print("   - Configuration management and environment handling")
    print("   - Error handling and retry mechanisms")
    print("   - Monitoring and observability")
    print("   - Security and data governance")
    print("   - Testing and validation frameworks")
    
    print("\n2. Real-World Scenarios:")
    print("   - Data migration and legacy system integration")
    print("   - Multi-tenant data architecture")
    print("   - Real-time data synchronization")
    print("   - Data lineage and impact analysis")
    print("   - Disaster recovery and backup strategies")
    
    print(f"\nTotal components created: {len(results)}")
    print("\nThese exercises demonstrate production-ready patterns and")
    print("real-world scenarios commonly encountered in data engineering.")
