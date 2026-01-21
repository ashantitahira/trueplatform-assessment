"""Database persistence module."""
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
import pandas as pd
from typing import Optional, List
from logger import setup_logger
from config import DB_CONFIG

logger = setup_logger('database')


class DatabaseError(Exception):
    """Custom exception for database errors."""
    pass


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, config: dict = None):
        """
        Initialize database manager.
        
        Args:
            config: Database configuration dictionary
        """
        self.config = config or DB_CONFIG
        self.connection = None
    
    def connect(self) -> None:
        """Establish database connection."""
        try:
            logger.info(f"Connecting to database: {self.config['database']} on {self.config['host']}")
            self.connection = psycopg2.connect(**self.config)
            self.connection.autocommit = False
            logger.info("Database connection established")
        except psycopg2.OperationalError as e:
            error_msg = f"Failed to connect to database: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error connecting to database: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
    
    def disconnect(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def create_table_if_not_exists(self, table_name: str, df: pd.DataFrame) -> None:
        """
        Create table schema based on dataframe structure if it doesn't exist.
        
        Args:
            table_name: Name of the table to create
            df: DataFrame to infer schema from
        """
        if not self.connection:
            raise DatabaseError("No database connection established")
        
        try:
            cursor = self.connection.cursor()
            
            # Check if table exists
            check_query = sql.SQL("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = %s
                );
            """)
            cursor.execute(check_query, (table_name,))
            table_exists = cursor.fetchone()[0]
            
            if table_exists:
                logger.info(f"Table {table_name} already exists")
                return
            
            # Build CREATE TABLE statement
            columns = []
            for col in df.columns:
                col_clean = col.lower().replace(' ', '_').replace('-', '_')
                dtype = df[col].dtype
                
                # Map pandas dtypes to PostgreSQL types
                if pd.api.types.is_integer_dtype(dtype):
                    pg_type = 'INTEGER'
                elif pd.api.types.is_float_dtype(dtype):
                    pg_type = 'NUMERIC'
                elif pd.api.types.is_datetime64_any_dtype(dtype):
                    pg_type = 'TIMESTAMP'
                elif pd.api.types.is_bool_dtype(dtype):
                    pg_type = 'BOOLEAN'
                else:
                    pg_type = 'TEXT'
                
                columns.append(f'"{col_clean}" {pg_type}')
            
            # Add unique constraint on email if email column exists
            email_col = None
            for col in df.columns:
                if 'email' in col.lower():
                    email_col = col.lower().replace(' ', '_').replace('-', '_')
                    break
            
            create_query = f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id SERIAL PRIMARY KEY,
                    {', '.join(columns)},
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            
            if email_col:
                # Add unique constraint on email
                create_query += f', CONSTRAINT unique_email UNIQUE ("{email_col}")'
            
            create_query += ';'
            
            cursor.execute(create_query)
            self.connection.commit()
            logger.info(f"Created table {table_name} with {len(columns)} columns")
            
            cursor.close()
            
        except psycopg2.Error as e:
            self.connection.rollback()
            error_msg = f"Error creating table: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
        except Exception as e:
            self.connection.rollback()
            error_msg = f"Unexpected error creating table: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
    
    def insert_data(self, table_name: str, df: pd.DataFrame, 
                   handle_duplicates: str = 'skip') -> int:
        """
        Insert data into database with duplicate handling.
        
        Args:
            table_name: Name of the target table
            df: DataFrame to insert
            handle_duplicates: Strategy for duplicates ('skip', 'update', 'replace')
            
        Returns:
            Number of rows inserted
        """
        if not self.connection:
            raise DatabaseError("No database connection established")
        
        if len(df) == 0:
            logger.warning("No data to insert")
            return 0
        
        try:
            cursor = self.connection.cursor()
            
            # Clean column names for SQL
            df_clean = df.copy()
            column_mapping = {}
            for col in df.columns:
                col_clean = col.lower().replace(' ', '_').replace('-', '_')
                column_mapping[col] = col_clean
                if col != col_clean:
                    df_clean[col_clean] = df_clean[col]
                    df_clean = df_clean.drop(columns=[col])
            
            columns = list(df_clean.columns)
            columns_sql = ', '.join([f'"{col}"' for col in columns])
            
            # Prepare data for insertion
            values = []
            for _, row in df_clean.iterrows():
                row_values = []
                for col in columns:
                    val = row[col]
                    if pd.isna(val):
                        row_values.append(None)
                    else:
                        row_values.append(val)
                values.append(tuple(row_values))
            
            inserted_count = 0
            
            if handle_duplicates == 'skip':
                # Use INSERT ... ON CONFLICT DO NOTHING
                email_col = None
                for col in columns:
                    if 'email' in col:
                        email_col = col
                        break
                
                if email_col:
                    # Insert with conflict handling on email
                    insert_query = f"""
                        INSERT INTO {table_name} ({columns_sql})
                        VALUES %s
                        ON CONFLICT ("{email_col}") DO NOTHING
                    """
                else:
                    # No unique constraint, just insert
                    insert_query = f"""
                        INSERT INTO {table_name} ({columns_sql})
                        VALUES %s
                    """
                
                execute_values(cursor, insert_query, values)
                inserted_count = cursor.rowcount
                
            elif handle_duplicates == 'update':
                # Use INSERT ... ON CONFLICT DO UPDATE
                email_col = None
                for col in columns:
                    if 'email' in col:
                        email_col = col
                        break
                
                if email_col:
                    update_cols = [col for col in columns if col != email_col]
                    update_set = ', '.join([f'"{col}" = EXCLUDED."{col}"' for col in update_cols])
                    
                    insert_query = f"""
                        INSERT INTO {table_name} ({columns_sql})
                        VALUES %s
                        ON CONFLICT ("{email_col}") 
                        DO UPDATE SET {update_set}
                    """
                    execute_values(cursor, insert_query, values)
                    inserted_count = cursor.rowcount
                else:
                    logger.warning("No email column found for duplicate handling, using skip strategy")
                    insert_query = f"""
                        INSERT INTO {table_name} ({columns_sql})
                        VALUES %s
                    """
                    execute_values(cursor, insert_query, values)
                    inserted_count = cursor.rowcount
            
            else:  # replace
                # Delete existing and insert new
                email_col = None
                for col in columns:
                    if 'email' in col:
                        email_col = col
                        break
                
                if email_col:
                    # Get emails to delete
                    emails = [row[email_col] for row in values if row[columns.index(email_col)] is not None]
                    if emails:
                        delete_query = f'DELETE FROM {table_name} WHERE "{email_col}" = ANY(%s)'
                        cursor.execute(delete_query, (emails,))
                
                insert_query = f"""
                    INSERT INTO {table_name} ({columns_sql})
                    VALUES %s
                """
                execute_values(cursor, insert_query, values)
                inserted_count = cursor.rowcount
            
            self.connection.commit()
            logger.info(f"Inserted {inserted_count} rows into {table_name}")
            
            cursor.close()
            return inserted_count
            
        except psycopg2.Error as e:
            self.connection.rollback()
            error_msg = f"Error inserting data: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
        except Exception as e:
            self.connection.rollback()
            error_msg = f"Unexpected error inserting data: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

