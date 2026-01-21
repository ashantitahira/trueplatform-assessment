"""Main entry point for the ETL migration tool."""
import sys
import argparse
from logger import setup_logger
from csv_ingestion import load_csv, CSVIngestionError
from transformations import transform_data, TransformationError
from database import DatabaseManager, DatabaseError

logger = setup_logger('main')


def run_etl(csv_file: str, table_name: str = 'employees', 
           handle_duplicates: str = 'skip') -> bool:
    """
    Run the complete ETL process.
    
    Args:
        csv_file: Path to input CSV file
        table_name: Name of target database table
        handle_duplicates: Strategy for handling duplicates ('skip', 'update', 'replace')
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Step 1: CSV Ingestion
        logger.info("=" * 60)
        logger.info("ETL Migration Tool - Starting Process")
        logger.info("=" * 60)
        
        df, quality_metrics = load_csv(csv_file)
        logger.info(f"Loaded {quality_metrics['total_rows']} rows from CSV")
        
        # Step 2: Data Transformation
        logger.info("-" * 60)
        logger.info("Starting Data Transformation")
        logger.info("-" * 60)
        
        df_transformed = transform_data(df)
        logger.info(f"Transformed {len(df_transformed)} rows")
        
        # Step 3: Database Persistence
        logger.info("-" * 60)
        logger.info("Starting Database Persistence")
        logger.info("-" * 60)
        
        with DatabaseManager() as db:
            db.create_table_if_not_exists(table_name, df_transformed)
            inserted_count = db.insert_data(table_name, df_transformed, handle_duplicates)
            logger.info(f"Successfully inserted {inserted_count} rows into {table_name}")
        
        logger.info("=" * 60)
        logger.info("ETL Process Completed Successfully")
        logger.info("=" * 60)
        
        return True
        
    except CSVIngestionError as e:
        logger.error(f"CSV Ingestion Error: {str(e)}")
        return False
    except TransformationError as e:
        logger.error(f"Transformation Error: {str(e)}")
        return False
    except DatabaseError as e:
        logger.error(f"Database Error: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return False


def main():
    """Main function with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description='ETL Migration Tool - CSV to PostgreSQL'
    )
    parser.add_argument(
        'csv_file',
        type=str,
        help='Path to the input CSV file'
    )
    parser.add_argument(
        '--table',
        type=str,
        default='employees',
        help='Name of the target database table (default: employees)'
    )
    parser.add_argument(
        '--duplicates',
        type=str,
        choices=['skip', 'update', 'replace'],
        default='skip',
        help='Strategy for handling duplicate records (default: skip)'
    )
    
    args = parser.parse_args()
    
    success = run_etl(args.csv_file, args.table, args.duplicates)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

