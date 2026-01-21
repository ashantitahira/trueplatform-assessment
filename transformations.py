"""Data transformation module."""
import pandas as pd
import re
from datetime import datetime
from typing import Optional, Any
from logger import setup_logger

logger = setup_logger('transformations')


class TransformationError(Exception):
    """Custom exception for transformation errors."""
    pass


def normalize_email(email: str) -> Optional[str]:
    """
    Normalize email addresses to lowercase and trim whitespace.
    
    Args:
        email: Email string (can be None or NaN)
        
    Returns:
        Normalized email or None if invalid
    """
    if pd.isna(email) or email is None:
        return None
    
    email_str = str(email).strip().lower()
    
    # Basic email validation
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(email_pattern, email_str):
        return email_str
    
    logger.warning(f"Invalid email format: {email}")
    return None


def parse_date(date_str: Any, formats: list = None) -> Optional[datetime]:
    """
    Parse date strings with multiple format attempts.
    
    Args:
        date_str: Date string to parse
        formats: List of date formats to try
        
    Returns:
        Parsed datetime object or None if parsing fails
    """
    if pd.isna(date_str) or date_str is None:
        return None
    
    if formats is None:
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%Y-%m-%d %H:%M:%S',
            '%m-%d-%Y',
            '%d-%m-%Y',
            '%B %d, %Y',
            '%b %d, %Y'
        ]
    
    date_str_clean = str(date_str).strip()
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str_clean, fmt)
        except ValueError:
            continue
    
    logger.warning(f"Could not parse date: {date_str}")
    return None


def standardize_department(dept: str) -> Optional[str]:
    """
    Standardize department names (case-insensitive, trim, handle variations).
    
    Args:
        dept: Department string
        
    Returns:
        Standardized department name or None
    """
    if pd.isna(dept) or dept is None:
        return None
    
    dept_str = str(dept).strip()
    if not dept_str:
        return None
    
    # Convert to title case for consistency
    dept_str = dept_str.title()
    
    # Handle common variations
    department_mapping = {
        'It': 'IT',
        'Hr': 'HR',
        'Research And Development': 'R&D',
        'Research & Development': 'R&D',
        'R And D': 'R&D',
        'R & D': 'R&D'
    }
    
    return department_mapping.get(dept_str, dept_str)


def validate_numeric(value: Any, min_val: float = None, max_val: float = None) -> Optional[float]:
    """
    Validate and convert numeric values.
    
    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        
    Returns:
        Validated numeric value or None
    """
    if pd.isna(value) or value is None:
        return None
    
    try:
        # Remove any currency symbols, commas, etc.
        if isinstance(value, str):
            value = value.replace('$', '').replace(',', '').strip()
        
        num_value = float(value)
        
        # Check bounds if provided
        if min_val is not None and num_value < min_val:
            logger.warning(f"Numeric value {num_value} below minimum {min_val}")
            return None
        
        if max_val is not None and num_value > max_val:
            logger.warning(f"Numeric value {num_value} above maximum {max_val}")
            return None
        
        return num_value
    
    except (ValueError, TypeError):
        logger.warning(f"Could not convert to numeric: {value}")
        return None


def handle_missing_values(df: pd.DataFrame, strategy: str = 'fill') -> pd.DataFrame:
    """
    Handle missing values in the dataframe.
    
    Args:
        df: DataFrame to process
        strategy: Strategy to use ('fill', 'drop', 'skip')
        
    Returns:
        DataFrame with missing values handled
    """
    if strategy == 'drop':
        initial_rows = len(df)
        df = df.dropna()
        dropped = initial_rows - len(df)
        if dropped > 0:
            logger.info(f"Dropped {dropped} rows with missing values")
    
    elif strategy == 'fill':
        # Fill numeric columns with 0
        numeric_cols = df.select_dtypes(include=['number']).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        
        # Fill string columns with 'Unknown'
        string_cols = df.select_dtypes(include=['object']).columns
        df[string_cols] = df[string_cols].fillna('Unknown')
        
        logger.info("Filled missing values with defaults")
    
    # 'skip' strategy means do nothing
    
    return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all transformations to the dataframe.
    
    Args:
        df: Raw dataframe from CSV
        
    Returns:
        Transformed dataframe
    """
    logger.info("Starting data transformation")
    initial_rows = len(df)
    
    # Create a copy to avoid modifying original
    df_transformed = df.copy()
    
    # Apply transformations based on column names (case-insensitive)
    column_map = {col.lower(): col for col in df_transformed.columns}
    
    # Email normalization
    email_cols = [col for col in df_transformed.columns 
                  if 'email' in col.lower()]
    for col in email_cols:
        logger.info(f"Normalizing emails in column: {col}")
        df_transformed[col] = df_transformed[col].apply(normalize_email)
    
    # Date parsing
    date_cols = [col for col in df_transformed.columns 
                 if any(keyword in col.lower() for keyword in ['date', 'hire', 'start', 'birth', 'dob'])]
    for col in date_cols:
        logger.info(f"Parsing dates in column: {col}")
        df_transformed[col] = df_transformed[col].apply(parse_date)
    
    # Department standardization
    dept_cols = [col for col in df_transformed.columns 
                 if 'department' in col.lower() or 'dept' in col.lower()]
    for col in dept_cols:
        logger.info(f"Standardizing departments in column: {col}")
        df_transformed[col] = df_transformed[col].apply(standardize_department)
    
    # Numeric validation (salary, salary_amount, etc.)
    numeric_cols = [col for col in df_transformed.columns 
                    if any(keyword in col.lower() for keyword in ['salary', 'wage', 'pay', 'amount'])]
    for col in numeric_cols:
        logger.info(f"Validating numeric values in column: {col}")
        min_val = 0  # Salaries should be non-negative
        df_transformed[col] = df_transformed[col].apply(
            lambda x: validate_numeric(x, min_val=min_val)
        )
    
    # Handle missing values
    df_transformed = handle_missing_values(df_transformed, strategy='fill')
    
    # Remove rows where critical fields are still missing after transformation
    # (e.g., if email normalization failed for all rows)
    critical_cols = email_cols if email_cols else []
    if critical_cols:
        before_drop = len(df_transformed)
        df_transformed = df_transformed.dropna(subset=critical_cols)
        after_drop = len(df_transformed)
        if before_drop != after_drop:
            logger.warning(f"Dropped {before_drop - after_drop} rows with missing critical fields")
    
    final_rows = len(df_transformed)
    logger.info(f"Transformation complete: {initial_rows} -> {final_rows} rows")
    
    return df_transformed

