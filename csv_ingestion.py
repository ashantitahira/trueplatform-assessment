"""CSV ingestion module with quality checks."""
import pandas as pd
import os
from typing import Tuple, Optional
from logger import setup_logger

logger = setup_logger('csv_ingestion')


class CSVIngestionError(Exception):
    """Custom exception for CSV ingestion errors."""
    pass


def load_csv(file_path: str) -> Tuple[pd.DataFrame, dict]:
    """
    Load CSV file with quality checks.
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        Tuple of (DataFrame, quality_metrics)
        
    Raises:
        CSVIngestionError: If file cannot be loaded or fails quality checks
    """
    logger.info(f"Starting CSV ingestion from: {file_path}")
    
    # Quality check: File existence
    if not os.path.exists(file_path):
        error_msg = f"CSV file not found: {file_path}"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    
    # Quality check: File is readable
    if not os.access(file_path, os.R_OK):
        error_msg = f"CSV file is not readable: {file_path}"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    
    # Quality check: File size
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        error_msg = f"CSV file is empty: {file_path}"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    
    logger.info(f"File size: {file_size} bytes")
    
    try:
        # Load CSV with error handling
        df = pd.read_csv(file_path, encoding='utf-8')
        logger.info(f"Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns")
        
    except pd.errors.EmptyDataError:
        error_msg = "CSV file contains no data"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    except pd.errors.ParserError as e:
        error_msg = f"Error parsing CSV file: {str(e)}"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error loading CSV: {str(e)}"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    
    # Quality checks on loaded data
    quality_metrics = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'empty_rows': df.isnull().all(axis=1).sum(),
        'duplicate_rows': df.duplicated().sum(),
        'columns_with_missing_data': df.isnull().any().sum(),
        'file_size_bytes': file_size
    }
    
    logger.info(f"Quality metrics: {quality_metrics}")
    
    # Quality check: Ensure we have data
    if quality_metrics['total_rows'] == 0:
        error_msg = "CSV file contains no rows"
        logger.error(error_msg)
        raise CSVIngestionError(error_msg)
    
    # Quality check: Warn about empty rows
    if quality_metrics['empty_rows'] > 0:
        logger.warning(f"Found {quality_metrics['empty_rows']} completely empty rows")
    
    # Quality check: Warn about duplicates
    if quality_metrics['duplicate_rows'] > 0:
        logger.warning(f"Found {quality_metrics['duplicate_rows']} duplicate rows")
    
    logger.info("CSV ingestion completed successfully")
    return df, quality_metrics

