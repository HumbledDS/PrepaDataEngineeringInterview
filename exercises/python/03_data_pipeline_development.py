"""
Data Pipeline Development Exercises
==================================

This file contains exercises for building robust data pipelines
commonly used in data engineering scenarios.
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

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Exercise 1: ETL Pipeline Framework
def exercise_1_etl_pipeline_framework():
    """
    Exercise 1: ETL Pipeline Framework
    
    Build a robust ETL pipeline framework with:
    1. Configurable data sources and destinations
    2. Error handling and retry mechanisms
    3. Data validation and quality checks
    4. Pipeline monitoring and logging
    5. Incremental processing support
    """
    
    class ETLPipeline:
        """Base ETL Pipeline class with common functionality"""
        
        def __init__(self, config: Dict[str, Any]):
            self.config = config
            self.start_time = None
            self.end_time = None
            self.status = 'pending'
            self.error_log = []
            self.metrics = {}
            
        def log_error(self, error: Exception, context: str = ""):
            """Log errors with context"""
            error_info = {
                'timestamp': datetime.now().isoformat(),
                'error_type': type(error).__name__,
                'error_message': str(error),
                'context': context
            }
            self.error_log.append(error_info)
            logger.error(f"Pipeline error in {context}: {error}")
            
        def start_pipeline(self):
            """Start pipeline execution"""
            self.start_time = datetime.now()
            self.status = 'running'
            logger.info(f"Starting pipeline: {self.__class__.__name__}")
            
        def end_pipeline(self, success: bool = True):
            """End pipeline execution"""
            self.end_time = datetime.now()
            self.status = 'completed' if success else 'failed'
            
            if self.start_time:
                duration = (self.end_time - self.start_time).total_seconds()
                self.metrics['duration_seconds'] = duration
                logger.info(f"Pipeline completed in {duration:.2f} seconds")
                
        def get_pipeline_summary(self) -> Dict[str, Any]:
            """Get pipeline execution summary"""
            return {
                'pipeline_name': self.__class__.__name__,
                'status': self.status,
                'start_time': self.start_time.isoformat() if self.start_time else None,
                'end_time': self.end_time.isoformat() if self.end_time else None,
                'error_count': len(self.error_log),
                'metrics': self.metrics
            }
    
    class DataExtractor:
        """Data extraction component with multiple source support"""
        
        def __init__(self, source_config: Dict[str, Any]):
            self.source_config = source_config
            self.supported_sources = ['csv', 'json', 'database', 'api']
            
        def extract(self, source_type: str, **kwargs) -> pd.DataFrame:
            """Extract data from specified source"""
            
            if source_type not in self.supported_sources:
                raise ValueError(f"Unsupported source type: {source_type}")
                
            try:
                if source_type == 'csv':
                    return self._extract_csv(**kwargs)
                elif source_type == 'json':
                    return self._extract_json(**kwargs)
                elif source_type == 'database':
                    return self._extract_database(**kwargs)
                elif source_type == 'api':
                    return self._extract_api(**kwargs)
            except Exception as e:
                logger.error(f"Extraction failed for {source_type}: {e}")
                raise
                
        def _extract_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
            """Extract data from CSV file"""
            return pd.read_csv(file_path, **kwargs)
            
        def _extract_json(self, file_path: str, **kwargs) -> pd.DataFrame:
            """Extract data from JSON file"""
            with open(file_path, 'r') as f:
                data = json.load(f)
            return pd.DataFrame(data)
            
        def _extract_database(self, connection_string: str, query: str, **kwargs) -> pd.DataFrame:
            """Extract data from database (simulated)"""
            # Simulate database extraction
            logger.info(f"Executing query: {query[:100]}...")
            # In real implementation, use pandas.read_sql or similar
            return pd.DataFrame({'simulated_data': [1, 2, 3, 4, 5]})
            
        def _extract_api(self, endpoint: str, **kwargs) -> pd.DataFrame:
            """Extract data from API (simulated)"""
            # Simulate API call
            logger.info(f"Calling API endpoint: {endpoint}")
            # In real implementation, use requests or similar
            return pd.DataFrame({'api_data': ['response1', 'response2', 'response3']})
    
    class DataTransformer:
        """Data transformation component with validation"""
        
        def __init__(self, transformation_rules: Dict[str, Any]):
            self.transformation_rules = transformation_rules
            self.validation_rules = transformation_rules.get('validation', {})
            
        def transform(self, df: pd.DataFrame) -> pd.DataFrame:
            """Apply transformations to dataframe"""
            
            transformed_df = df.copy()
            
            # Apply column transformations
            if 'columns' in self.transformation_rules:
                transformed_df = self._apply_column_transformations(transformed_df)
                
            # Apply data type conversions
            if 'dtypes' in self.transformation_rules:
                transformed_df = self._apply_dtype_conversions(transformed_df)
                
            # Apply data cleaning
            if 'cleaning' in self.transformation_rules:
                transformed_df = self._apply_data_cleaning(transformed_df)
                
            # Apply business logic
            if 'business_logic' in self.transformation_rules:
                transformed_df = self._apply_business_logic(transformed_df)
                
            # Validate transformed data
            if self.validation_rules:
                self._validate_data(transformed_df)
                
            return transformed_df
            
        def _apply_column_transformations(self, df: pd.DataFrame) -> pd.DataFrame:
            """Apply column-level transformations"""
            
            column_rules = self.transformation_rules['columns']
            
            for col, rule in column_rules.items():
                if col in df.columns:
                    if rule.get('rename'):
                        df = df.rename(columns={col: rule['rename']})
                        
                    if rule.get('drop'):
                        df = df.drop(columns=[col])
                        
                    if rule.get('fillna'):
                        df[col] = df[col].fillna(rule['fillna'])
                        
            return df
            
        def _apply_dtype_conversions(self, df: pd.DataFrame) -> pd.DataFrame:
            """Apply data type conversions"""
            
            dtype_rules = self.transformation_rules['dtypes']
            
            for col, dtype in dtype_rules.items():
                if col in df.columns:
                    try:
                        df[col] = df[col].astype(dtype)
                    except Exception as e:
                        logger.warning(f"Failed to convert {col} to {dtype}: {e}")
                        
            return df
            
        def _apply_data_cleaning(self, df: pd.DataFrame) -> pd.DataFrame:
            """Apply data cleaning rules"""
            
            cleaning_rules = self.transformation_rules['cleaning']
            
            # Remove duplicates
            if cleaning_rules.get('remove_duplicates'):
                df = df.drop_duplicates()
                
            # Handle missing values
            if 'missing_values' in cleaning_rules:
                for col, strategy in cleaning_rules['missing_values'].items():
                    if col in df.columns:
                        if strategy == 'drop':
                            df = df.dropna(subset=[col])
                        elif strategy == 'fill_mean':
                            df[col] = df[col].fillna(df[col].mean())
                        elif strategy == 'fill_median':
                            df[col] = df[col].fillna(df[col].median())
                            
            return df
            
        def _apply_business_logic(self, df: pd.DataFrame) -> pd.DataFrame:
            """Apply business logic transformations"""
            
            business_rules = self.transformation_rules['business_logic']
            
            for rule_name, rule_config in business_rules.items():
                if rule_config['type'] == 'calculated_column':
                    col_name = rule_config['column']
                    formula = rule_config['formula']
                    
                    # Simple formula evaluation (in real implementation, use safer methods)
                    if formula == 'amount * 1.1':  # 10% markup
                        df[col_name] = df['amount'] * 1.1
                        
            return df
            
        def _validate_data(self, df: pd.DataFrame):
            """Validate transformed data against rules"""
            
            for rule_name, rule_config in self.validation_rules.items():
                if rule_config['type'] == 'not_null':
                    col = rule_config['column']
                    null_count = df[col].isnull().sum()
                    if null_count > 0:
                        raise ValueError(f"Validation failed: {null_count} null values in {col}")
                        
                elif rule_config['type'] == 'unique':
                    col = rule_config['column']
                    if df[col].nunique() != len(df):
                        raise ValueError(f"Validation failed: {col} contains duplicates")
                        
                elif rule_config['type'] == 'range':
                    col = rule_config['column']
                    min_val = rule_config['min']
                    max_val = rule_config['max']
                    
                    invalid_count = ((df[col] < min_val) | (df[col] > max_val)).sum()
                    if invalid_count > 0:
                        raise ValueError(f"Validation failed: {invalid_count} values outside range [{min_val}, {max_val}] in {col}")
    
    class DataLoader:
        """Data loading component with multiple destination support"""
        
        def __init__(self, destination_config: Dict[str, Any]):
            self.destination_config = destination_config
            self.supported_destinations = ['csv', 'json', 'database', 'parquet']
            
        def load(self, df: pd.DataFrame, destination_type: str, **kwargs) -> bool:
            """Load data to specified destination"""
            
            if destination_type not in self.supported_destinations:
                raise ValueError(f"Unsupported destination type: {destination_type}")
                
            try:
                if destination_type == 'csv':
                    return self._load_csv(df, **kwargs)
                elif destination_type == 'json':
                    return self._load_json(df, **kwargs)
                elif destination_type == 'database':
                    return self._load_database(df, **kwargs)
                elif destination_type == 'parquet':
                    return self._load_parquet(df, **kwargs)
            except Exception as e:
                logger.error(f"Loading failed for {destination_type}: {e}")
                raise
                
        def _load_csv(self, df: pd.DataFrame, file_path: str, **kwargs) -> bool:
            """Load data to CSV file"""
            df.to_csv(file_path, index=False, **kwargs)
            logger.info(f"Data loaded to CSV: {file_path}")
            return True
            
        def _load_json(self, df: pd.DataFrame, file_path: str, **kwargs) -> bool:
            """Load data to JSON file"""
            df.to_json(file_path, orient='records', **kwargs)
            logger.info(f"Data loaded to JSON: {file_path}")
            return True
            
        def _load_database(self, df: pd.DataFrame, connection_string: str, table_name: str, **kwargs) -> bool:
            """Load data to database (simulated)"""
            logger.info(f"Loading {len(df)} rows to table: {table_name}")
            # In real implementation, use pandas.to_sql or similar
            return True
            
        def _load_parquet(self, df: pd.DataFrame, file_path: str, **kwargs) -> bool:
            """Load data to Parquet file"""
            df.to_parquet(file_path, index=False, **kwargs)
            logger.info(f"Data loaded to Parquet: {file_path}")
            return True
    
    # Example configuration
    config = {
        'source': {
            'type': 'csv',
            'path': 'sample_data.csv'
        },
        'transform': {
            'columns': {
                'amount': {'rename': 'transaction_amount'},
                'date': {'rename': 'transaction_date'}
            },
            'dtypes': {
                'transaction_amount': 'float64',
                'transaction_date': 'datetime64[ns]'
            },
            'cleaning': {
                'remove_duplicates': True,
                'missing_values': {
                    'transaction_amount': 'fill_median'
                }
            },
            'business_logic': {
                'markup': {
                    'type': 'calculated_column',
                    'column': 'final_amount',
                    'formula': 'amount * 1.1'
                }
            },
            'validation': {
                'not_null_amount': {
                    'type': 'not_null',
                    'column': 'transaction_amount'
                },
                'unique_transaction': {
                    'type': 'unique',
                    'column': 'transaction_id'
                },
                'amount_range': {
                    'type': 'range',
                    'column': 'transaction_amount',
                    'min': 0,
                    'max': 10000
                }
            }
        },
        'destination': {
            'type': 'parquet',
            'path': 'processed_data.parquet'
        }
    }
    
    # Create pipeline components
    extractor = DataExtractor(config['source'])
    transformer = DataTransformer(config['transform'])
    loader = DataLoader(config['destination'])
    
    return {
        'extractor': extractor,
        'transformer': transformer,
        'loader': loader,
        'config': config
    }

# Exercise 2: Incremental Processing Pipeline
def exercise_2_incremental_processing():
    """
    Exercise 2: Incremental Processing Pipeline
    
    Build an incremental processing pipeline that:
    1. Tracks data lineage and processing state
    2. Implements change data capture (CDC)
    3. Handles incremental updates efficiently
    4. Manages data versioning and rollback
    5. Provides audit trail and compliance
    """
    
    class IncrementalProcessor:
        """Incremental data processing with state management"""
        
        def __init__(self, state_file: str = 'pipeline_state.json'):
            self.state_file = state_file
            self.state = self._load_state()
            self.processing_log = []
            
        def _load_state(self) -> Dict[str, Any]:
            """Load pipeline state from file"""
            try:
                if os.path.exists(self.state_file):
                    with open(self.state_file, 'r') as f:
                        return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load state: {e}")
                
            return {
                'last_processed_timestamp': None,
                'processed_files': [],
                'data_checksums': {},
                'processing_history': [],
                'version': '1.0'
            }
            
        def _save_state(self):
            """Save pipeline state to file"""
            try:
                with open(self.state_file, 'w') as f:
                    json.dump(self.state, f, indent=2, default=str)
            except Exception as e:
                logger.error(f"Failed to save state: {e}")
                
        def get_incremental_data(self, source_data: pd.DataFrame, 
                               timestamp_column: str = 'timestamp') -> pd.DataFrame:
            """Get only new/updated data since last processing"""
            
            if self.state['last_processed_timestamp'] is None:
                # First run - process all data
                incremental_data = source_data
                logger.info("First run - processing all data")
            else:
                # Get data after last processed timestamp
                last_timestamp = pd.to_datetime(self.state['last_processed_timestamp'])
                incremental_data = source_data[
                    source_data[timestamp_column] > last_timestamp
                ]
                logger.info(f"Processing {len(incremental_data)} new records since {last_timestamp}")
                
            return incremental_data
            
        def update_processing_state(self, processed_data: pd.DataFrame, 
                                  timestamp_column: str = 'timestamp'):
            """Update processing state after successful processing"""
            
            if len(processed_data) > 0:
                # Update last processed timestamp
                max_timestamp = processed_data[timestamp_column].max()
                self.state['last_processed_timestamp'] = max_timestamp.isoformat()
                
                # Add to processing history
                processing_record = {
                    'timestamp': datetime.now().isoformat(),
                    'records_processed': len(processed_data),
                    'last_data_timestamp': max_timestamp.isoformat(),
                    'status': 'success'
                }
                self.state['processing_history'].append(processing_record)
                
                # Keep only last 100 records
                if len(self.state['processing_history']) > 100:
                    self.state['processing_history'] = self.state['processing_history'][-100:]
                    
                # Save state
                self._save_state()
                
                logger.info(f"Updated processing state - last timestamp: {max_timestamp}")
                
        def calculate_data_checksum(self, data: pd.DataFrame) -> str:
            """Calculate checksum for data validation"""
            data_str = data.to_string()
            return hashlib.md5(data_str.encode()).hexdigest()
            
        def validate_data_integrity(self, data: pd.DataFrame, expected_checksum: str) -> bool:
            """Validate data integrity using checksum"""
            actual_checksum = self.calculate_data_checksum(data)
            return actual_checksum == expected_checksum
            
        def rollback_to_version(self, version_timestamp: str) -> bool:
            """Rollback to a specific processing version"""
            try:
                # Find the version in processing history
                target_version = None
                for record in self.state['processing_history']:
                    if record['timestamp'] == version_timestamp:
                        target_version = record
                        break
                        
                if target_version:
                    # Rollback state
                    self.state['last_processed_timestamp'] = target_version['last_data_timestamp']
                    
                    # Remove processing records after this version
                    self.state['processing_history'] = [
                        record for record in self.state['processing_history']
                        if record['timestamp'] <= version_timestamp
                    ]
                    
                    self._save_state()
                    logger.info(f"Successfully rolled back to version: {version_timestamp}")
                    return True
                else:
                    logger.error(f"Version not found: {version_timestamp}")
                    return False
                    
            except Exception as e:
                logger.error(f"Rollback failed: {e}")
                return False
    
    class ChangeDataCapture:
        """Change Data Capture implementation"""
        
        def __init__(self):
            self.change_log = []
            
        def detect_changes(self, old_data: pd.DataFrame, new_data: pd.DataFrame, 
                          key_columns: List[str]) -> Dict[str, pd.DataFrame]:
            """Detect changes between old and new data"""
            
            changes = {
                'inserted': pd.DataFrame(),
                'updated': pd.DataFrame(),
                'deleted': pd.DataFrame()
            }
            
            # Set key columns as index for comparison
            old_data_indexed = old_data.set_index(key_columns)
            new_data_indexed = new_data.set_index(key_columns)
            
            # Find inserted records
            inserted_keys = new_data_indexed.index.difference(old_data_indexed.index)
            if len(inserted_keys) > 0:
                changes['inserted'] = new_data_indexed.loc[inserted_keys].reset_index()
                
            # Find deleted records
            deleted_keys = old_data_indexed.index.difference(new_data_indexed.index)
            if len(deleted_keys) > 0:
                changes['deleted'] = old_data_indexed.loc[deleted_keys].reset_index()
                
            # Find updated records
            common_keys = old_data_indexed.index.intersection(new_data_indexed.index)
            if len(common_keys) > 0:
                old_common = old_data_indexed.loc[common_keys]
                new_common = new_data_indexed.loc[common_keys]
                
                # Compare values (excluding key columns)
                value_columns = [col for col in old_common.columns if col not in key_columns]
                if value_columns:
                    changes_mask = (old_common[value_columns] != new_common[value_columns]).any(axis=1)
                    updated_keys = common_keys[changes_mask]
                    
                    if len(updated_keys) > 0:
                        changes['updated'] = new_data_indexed.loc[updated_keys].reset_index()
                        
            # Log changes
            change_summary = {
                'timestamp': datetime.now().isoformat(),
                'inserted_count': len(changes['inserted']),
                'updated_count': len(changes['updated']),
                'deleted_count': len(changes['deleted'])
            }
            self.change_log.append(change_summary)
            
            return changes
    
    # Example usage
    processor = IncrementalProcessor()
    cdc = ChangeDataCapture()
    
    return {
        'processor': processor,
        'cdc': cdc
    }

# Exercise 3: Data Pipeline Orchestration
def exercise_3_pipeline_orchestration():
    """
    Exercise 3: Data Pipeline Orchestration
    
    Build a pipeline orchestration system that:
    1. Manages pipeline dependencies and execution order
    2. Implements retry mechanisms and error handling
    3. Provides pipeline monitoring and alerting
    4. Supports parallel execution and resource management
    5. Implements pipeline scheduling and automation
    """
    
    class PipelineOrchestrator:
        """Pipeline orchestration and management system"""
        
        def __init__(self):
            self.pipelines = {}
            self.dependencies = {}
            self.execution_queue = []
            self.running_pipelines = set()
            self.completed_pipelines = set()
            self.failed_pipelines = set()
            
        def register_pipeline(self, pipeline_id: str, pipeline_func: Callable, 
                            dependencies: List[str] = None, retry_count: int = 3):
            """Register a pipeline with dependencies"""
            
            self.pipelines[pipeline_id] = {
                'function': pipeline_func,
                'dependencies': dependencies or [],
                'retry_count': retry_count,
                'current_retries': 0,
                'status': 'pending',
                'last_run': None,
                'next_run': None
            }
            
            if dependencies:
                self.dependencies[pipeline_id] = dependencies
                
            logger.info(f"Registered pipeline: {pipeline_id}")
            
        def can_execute(self, pipeline_id: str) -> bool:
            """Check if pipeline can execute (dependencies satisfied)"""
            
            if pipeline_id not in self.pipelines:
                return False
                
            pipeline = self.pipelines[pipeline_id]
            dependencies = pipeline.get('dependencies', [])
            
            # Check if all dependencies are completed
            for dep in dependencies:
                if dep not in self.completed_pipelines:
                    return False
                    
            return True
            
        def get_executable_pipelines(self) -> List[str]:
            """Get list of pipelines ready for execution"""
            
            executable = []
            for pipeline_id in self.pipelines:
                if (pipeline_id not in self.running_pipelines and
                    pipeline_id not in self.completed_pipelines and
                    pipeline_id not in self.failed_pipelines and
                    self.can_execute(pipeline_id)):
                    executable.append(pipeline_id)
                    
            return executable
        
        def execute_pipeline(self, pipeline_id: str) -> bool:
            """Execute a single pipeline"""
            
            if pipeline_id not in self.pipelines:
                logger.error(f"Pipeline not found: {pipeline_id}")
                return False
                
            pipeline = self.pipelines[pipeline_id]
            
            try:
                # Mark as running
                self.running_pipelines.add(pipeline_id)
                pipeline['status'] = 'running'
                pipeline['last_run'] = datetime.now()
                
                logger.info(f"Executing pipeline: {pipeline_id}")
                
                # Execute pipeline function
                result = pipeline['function']()
                
                # Mark as completed
                self.running_pipelines.remove(pipeline_id)
                self.completed_pipelines.add(pipeline_id)
                pipeline['status'] = 'completed'
                
                logger.info(f"Pipeline completed successfully: {pipeline_id}")
                return True
                
            except Exception as e:
                # Handle failure
                self.running_pipelines.remove(pipeline_id)
                pipeline['status'] = 'failed'
                pipeline['current_retries'] += 1
                
                logger.error(f"Pipeline failed: {pipeline_id} - {e}")
                
                # Check if retry is possible
                if pipeline['current_retries'] < pipeline['retry_count']:
                    logger.info(f"Scheduling retry for pipeline: {pipeline_id}")
                    # Could add to retry queue here
                else:
                    self.failed_pipelines.add(pipeline_id)
                    logger.error(f"Pipeline failed permanently: {pipeline_id}")
                    
                return False
                
        def execute_all(self, max_parallel: int = 3) -> Dict[str, Any]:
            """Execute all pipelines with dependency management"""
            
            execution_results = {
                'total_pipelines': len(self.pipelines),
                'completed': 0,
                'failed': 0,
                'skipped': 0
            }
            
            while (len(self.completed_pipelines) + len(self.failed_pipelines)) < len(self.pipelines):
                
                # Get executable pipelines
                executable = self.get_executable_pipelines()
                
                if not executable and not self.running_pipelines:
                    # Deadlock or circular dependency
                    logger.error("No executable pipelines found - possible deadlock")
                    break
                    
                # Execute pipelines up to max_parallel limit
                for pipeline_id in executable[:max_parallel]:
                    if self.execute_pipeline(pipeline_id):
                        execution_results['completed'] += 1
                    else:
                        execution_results['failed'] += 1
                        
                # Small delay to prevent busy waiting
                time.sleep(0.1)
                
            execution_results['skipped'] = (
                execution_results['total_pipelines'] - 
                execution_results['completed'] - 
                execution_results['failed']
            )
            
            return execution_results
            
        def get_pipeline_status(self) -> Dict[str, Dict[str, Any]]:
            """Get status of all pipelines"""
            
            status = {}
            for pipeline_id, pipeline in self.pipelines.items():
                status[pipeline_id] = {
                    'status': pipeline['status'],
                    'dependencies': pipeline.get('dependencies', []),
                    'retry_count': pipeline['retry_count'],
                    'current_retries': pipeline['current_retries'],
                    'last_run': pipeline['last_run'],
                    'next_run': pipeline['next_run']
                }
                
            return status
    
    class PipelineScheduler:
        """Pipeline scheduling and automation"""
        
        def __init__(self, orchestrator: PipelineOrchestrator):
            self.orchestrator = orchestrator
            self.scheduled_jobs = {}
            
        def schedule_pipeline(self, pipeline_id: str, schedule: str, 
                            start_time: datetime = None):
            """Schedule a pipeline for execution"""
            
            # Simple scheduling - could be enhanced with cron-like expressions
            job_id = f"{pipeline_id}_{schedule}"
            
            self.scheduled_jobs[job_id] = {
                'pipeline_id': pipeline_id,
                'schedule': schedule,
                'start_time': start_time or datetime.now(),
                'last_run': None,
                'next_run': None
            }
            
            logger.info(f"Scheduled pipeline: {pipeline_id} with schedule: {schedule}")
            
        def check_scheduled_jobs(self) -> List[str]:
            """Check which scheduled jobs should run"""
            
            jobs_to_run = []
            current_time = datetime.now()
            
            for job_id, job in self.scheduled_jobs.items():
                if job['next_run'] is None:
                    # First run
                    job['next_run'] = job['start_time']
                    
                if current_time >= job['next_run']:
                    jobs_to_run.append(job['pipeline_id'])
                    
                    # Calculate next run time
                    if job['schedule'] == 'hourly':
                        job['next_run'] = current_time + timedelta(hours=1)
                    elif job['schedule'] == 'daily':
                        job['next_run'] = current_time + timedelta(days=1)
                    elif job['schedule'] == 'weekly':
                        job['next_run'] = current_time + timedelta(weeks=1)
                        
            return jobs_to_run
    
    # Example usage
    orchestrator = PipelineOrchestrator()
    scheduler = PipelineScheduler(orchestrator)
    
    return {
        'orchestrator': orchestrator,
        'scheduler': scheduler
    }

# Main execution function
def run_all_exercises():
    """Run all pipeline development exercises"""
    
    logger.info("Starting Data Pipeline Development Exercises...")
    
    # Exercise 1: ETL Pipeline Framework
    logger.info("\n=== Exercise 1: ETL Pipeline Framework ===")
    etl_results = exercise_1_etl_pipeline_framework()
    logger.info("ETL Pipeline Framework created successfully")
    
    # Exercise 2: Incremental Processing
    logger.info("\n=== Exercise 2: Incremental Processing ===")
    incremental_results = exercise_2_incremental_processing()
    logger.info("Incremental Processing Pipeline created successfully")
    
    # Exercise 3: Pipeline Orchestration
    logger.info("\n=== Exercise 3: Pipeline Orchestration ===")
    orchestration_results = exercise_3_pipeline_orchestration()
    logger.info("Pipeline Orchestration System created successfully")
    
    logger.info("\nAll pipeline development exercises completed!")
    
    return {
        'etl_framework': etl_results,
        'incremental_processing': incremental_results,
        'orchestration': orchestration_results
    }

if __name__ == "__main__":
    # Run all exercises
    results = run_all_exercises()
    
    # Display summary
    print("\n" + "="*50)
    print("PIPELINE DEVELOPMENT EXERCISES SUMMARY")
    print("="*50)
    
    print("\n1. ETL Pipeline Framework:")
    print("   - DataExtractor with multiple source support")
    print("   - DataTransformer with validation rules")
    print("   - DataLoader with multiple destination support")
    
    print("\n2. Incremental Processing:")
    print("   - State management and tracking")
    print("   - Change Data Capture (CDC)")
    print("   - Data versioning and rollback")
    
    print("\n3. Pipeline Orchestration:")
    print("   - Dependency management")
    print("   - Parallel execution support")
    print("   - Scheduling and automation")
    
    print(f"\nTotal components created: {len(results)}")
