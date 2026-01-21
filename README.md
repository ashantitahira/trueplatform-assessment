# ETL Migration Tool - CSV to PostgreSQL

A production-ready data migration tool that demonstrates CSV ingestion, data transformation, and database persistence. This tool is designed to handle employee data migration with comprehensive quality checks, transformations, and error handling.

## Overview

This ETL (Extract, Transform, Load) tool provides a complete pipeline for:
- **Extract**: Reading CSV files with quality validation
- **Transform**: Normalizing and cleaning data (emails, dates, departments, numeric values)
- **Load**: Persisting transformed data to PostgreSQL with duplicate handling

### ETL Process Flow

```mermaid
flowchart TD
    A[CSV File Input] --> B[CSV Ingestion<br/>Quality Checks]
    B --> C{Valid?}
    C -->|No| D[Error Handling<br/>Log & Exit]
    C -->|Yes| E[Data Transformation]
    E --> F[Email Normalization]
    E --> G[Date Parsing]
    E --> H[Department Standardization]
    E --> I[Numeric Validation]
    E --> J[Missing Value Handling]
    F --> K[Transformed DataFrame]
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L[Database Connection]
    L --> M[Schema Creation]
    M --> N[Data Persistence<br/>Duplicate Handling]
    N --> O[PostgreSQL Database]
    N --> P[Success/Error Logging]
    
    style A fill:#ffffff,color:#000000
    style B fill:#ffffff,color:#000000
    style C fill:#ffffff,color:#000000
    style D fill:#ffffff,color:#000000
    style E fill:#ffffff,color:#000000
    style F fill:#ffffff,color:#000000
    style G fill:#ffffff,color:#000000
    style H fill:#ffffff,color:#000000
    style I fill:#ffffff,color:#000000
    style J fill:#ffffff,color:#000000
    style K fill:#ffffff,color:#000000
    style L fill:#ffffff,color:#000000
    style M fill:#ffffff,color:#000000
    style N fill:#ffffff,color:#000000
    style O fill:#ffffff,color:#000000
    style P fill:#ffffff,color:#000000
```

## Features

- **CSV Ingestion** with comprehensive quality checks
- **Data Transformations**: Email normalization, date parsing, missing value handling, department standardization, numeric validation
- **PostgreSQL Integration** with automatic schema creation
- **Duplicate Handling** with multiple strategies (skip, update, replace)
- **Error Handling** and comprehensive logging
- **Scalable Architecture** designed for multi-client scenarios

## Prerequisites

Before running this tool, ensure you have:

1. **Python 3.8+** installed
2. **PostgreSQL** installed and running locally
3. **pip** (Python package manager)

### PostgreSQL Setup

If you don't have PostgreSQL installed:

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Windows:**
Download and install from [PostgreSQL official website](https://www.postgresql.org/download/windows/)

After installation, create a database:
```bash
createdb employee_db
```

Or using psql:
```bash
psql postgres
CREATE DATABASE employee_db;
\q
```

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd trueplatform-assessment
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your PostgreSQL credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=employee_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   LOG_LEVEL=INFO
   LOG_FILE=etl_migration.log
   ```

## How to Run

### 1. Generate Sample Data (Optional)

If you want to generate a sample CSV file:
```bash
python3 generate_sample_data.py
```

This creates `sample_employees.csv` with 50 employee records containing various data quality issues for testing.

### 2. Run the ETL Tool

**Basic usage:**
```bash
python3 main.py sample_employees.csv
```

**With custom table name:**
```bash
python3 main.py sample_employees.csv --table employees
```

**With duplicate handling strategy:**
```bash
python3 main.py sample_employees.csv --duplicates skip    # Skip duplicates (default)
python3 main.py sample_employees.csv --duplicates update  # Update existing records
python3 main.py sample_employees.csv --duplicates replace # Replace existing records
```

### 3. Verify Results

Check the database:
```bash
psql employee_db
SELECT COUNT(*) FROM employees;
SELECT * FROM employees LIMIT 10;
\q
```

## Project Structure

```
trueplatform-assessment/
├── main.py                 # Main entry point and ETL orchestration
├── csv_ingestion.py        # CSV loading with quality checks
├── transformations.py      # Data transformation functions
├── database.py            # PostgreSQL connection and operations
├── config.py              # Configuration management
├── logger.py              # Logging setup
├── generate_sample_data.py # Sample CSV generator
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── README.md              # This file
└── sample_employees.csv   # Sample input data (generated)
```

## Architecture Decisions

### Code Structure

The tool follows a modular architecture with clear separation of concerns:

1. **`main.py`**: Orchestrates the ETL pipeline, handles command-line arguments, and coordinates between modules
2. **`csv_ingestion.py`**: Handles file I/O, validates file existence and readability, and performs initial quality checks
3. **`transformations.py`**: Contains all data transformation logic with individual functions for each transformation type
4. **`database.py`**: Manages database connections, schema creation, and data persistence with context manager pattern
5. **`config.py`**: Centralizes configuration using environment variables
6. **`logger.py`**: Provides consistent logging across all modules

### Design Choices

#### 1. **Pandas for Data Processing**
- **Why**: Pandas provides efficient DataFrame operations, built-in CSV parsing, and excellent handling of missing values
- **Alternative considered**: Native Python csv module - rejected due to lack of vectorized operations and more verbose code

#### 2. **psycopg2 for PostgreSQL**
- **Why**: Industry-standard PostgreSQL adapter with excellent performance and feature support
- **Alternative considered**: SQLAlchemy - rejected for this POC as it adds unnecessary abstraction for simple operations

#### 3. **Context Manager Pattern for Database**
- **Why**: Ensures proper connection cleanup even on errors, following Python best practices
- **Benefit**: Prevents connection leaks and simplifies error handling

#### 4. **Custom Exception Classes**
- **Why**: Provides clear error categorization (CSVIngestionError, TransformationError, DatabaseError)
- **Benefit**: Enables precise error handling and better debugging

#### 5. **Environment Variables for Configuration**
- **Why**: Separates configuration from code, supports different environments (dev, staging, prod)
- **Benefit**: Security (no hardcoded credentials) and flexibility

#### 6. **Comprehensive Logging**
- **Why**: Essential for debugging and monitoring in production
- **Implementation**: Dual output (console + file) with configurable log levels

### Transformation Strategy

Transformations are applied in a specific order:

```mermaid
flowchart LR
    A[Raw CSV Data] --> B[1. Email Normalization<br/>Lowercase, Trim, Validate]
    B --> C[2. Date Parsing<br/>Multiple Format Support]
    C --> D[3. Department Standardization<br/>Case Normalization, Variations]
    D --> E[4. Numeric Validation<br/>Clean & Validate Salary]
    E --> F[5. Missing Value Handling<br/>Fill with Defaults]
    F --> G[Transformed Data]
    
    style A fill:#ffffff,color:#000000
    style B fill:#ffffff,color:#000000
    style C fill:#ffffff,color:#000000
    style D fill:#ffffff,color:#000000
    style E fill:#ffffff,color:#000000
    style F fill:#ffffff,color:#000000
    style G fill:#ffffff,color:#000000
```

**Transformation Order:**
1. **Email Normalization**: Early normalization ensures consistent email format for duplicate detection
2. **Date Parsing**: Converts various date formats to datetime objects
3. **Department Standardization**: Normalizes department names for consistency
4. **Numeric Validation**: Validates and cleans salary/numeric fields
5. **Missing Value Handling**: Fills missing values with appropriate defaults

This order ensures that downstream transformations work with clean, normalized data.

### Duplicate Handling Strategies

```mermaid
flowchart TD
    A[New Record with Email] --> B{Email Exists?}
    B -->|No| C[Insert New Record]
    B -->|Yes| D{Strategy?}
    D -->|Skip| E[ON CONFLICT DO NOTHING<br/>Preserve Existing Data]
    D -->|Update| F[ON CONFLICT DO UPDATE<br/>Update Existing Record]
    D -->|Replace| G[Delete Existing Record]
    G --> H[Insert New Record]
    C --> I[Success]
    E --> I
    F --> I
    H --> I
    
    style A fill:#ffffff,color:#000000
    style B fill:#ffffff,color:#000000
    style C fill:#ffffff,color:#000000
    style D fill:#ffffff,color:#000000
    style E fill:#ffffff,color:#000000
    style F fill:#ffffff,color:#000000
    style G fill:#ffffff,color:#000000
    style H fill:#ffffff,color:#000000
    style I fill:#ffffff,color:#000000
```

**Strategies:**
1. **Skip**: Uses PostgreSQL `ON CONFLICT DO NOTHING` - fastest, preserves existing data
2. **Update**: Uses `ON CONFLICT DO UPDATE` - updates existing records with new data
3. **Replace**: Deletes existing records then inserts - most destructive but ensures clean state

## Scalability Architecture

### Current Limitations

The current implementation is designed for single-client, single-file processing. For 10,000 clients, several architectural changes would be necessary.

### Scaling to 10,000 Clients

#### 1. **Multi-Tenancy Architecture**

**Database Level:**
- Implement tenant isolation using schema-per-tenant or row-level security
- Add `tenant_id` column to all tables with proper indexing
- Use database connection pooling (pgBouncer) to manage connections efficiently

**Application Level:**
- Implement tenant context middleware
- Route requests to appropriate database schemas/connections
- Implement tenant-specific configuration management

#### 2. **Distributed Processing**

**Message Queue System:**
- **Apache Kafka** or **RabbitMQ** for job queuing
- Each CSV upload creates a job message
- Multiple worker processes consume jobs from the queue
- Enables horizontal scaling of processing capacity

**Workflow:**

```mermaid
flowchart LR
    A[Client Upload] --> B[API Gateway]
    B --> C[Message Queue]
    C --> D[Worker Pool]
    D --> E[Database]
    
    style A fill:#ffffff,color:#000000
    style B fill:#ffffff,color:#000000
    style C fill:#ffffff,color:#000000
    style D fill:#ffffff,color:#000000
    style E fill:#ffffff,color:#000000
```

#### 3. **Worker Architecture**

**Containerization:**
- **Docker** containers for workers
- **Kubernetes** for orchestration and auto-scaling
- Workers scale based on queue depth

**Worker Pool:**
- Stateless workers that can process any tenant's data
- Implement retry logic with exponential backoff
- Dead letter queue for failed jobs

#### 4. **Database Scaling**

**Read Replicas:**
- Primary database for writes
- Multiple read replicas for reporting/analytics
- Reduces load on primary database

**Partitioning:**
- Partition large tables by tenant_id or date
- Improves query performance and maintenance

**Connection Pooling:**
- Use **pgBouncer** or **PgPool-II** for connection pooling
- Reduces connection overhead

#### 5. **Storage Architecture**

**Object Storage:**
- Store CSV files in **AWS S3**, **Azure Blob Storage**, or **Google Cloud Storage**
- Enables parallel processing of large files
- Reduces local storage requirements

**File Processing:**
- Stream large files instead of loading entirely into memory
- Use **pandas chunking** for large CSV files:
  ```python
  for chunk in pd.read_csv(file, chunksize=10000):
      process_chunk(chunk)
  ```

#### 6. **API Gateway & Authentication**

**API Gateway:**
- **Kong**, **AWS API Gateway**, or **Azure API Management**
- Rate limiting per tenant
- Request routing and load balancing

**Authentication:**
- **OAuth 2.0** or **JWT** tokens
- Tenant identification from token claims
- API key management per tenant

#### 7. **Monitoring & Observability**

**Metrics:**
- **Prometheus** for metrics collection
- Track: processing time, success/failure rates, queue depth, database connections

**Logging:**
- **ELK Stack** (Elasticsearch, Logstash, Kibana) or **Datadog**
- Centralized logging with tenant context
- Log aggregation and search

**Alerting:**
- **Grafana** dashboards
- Alert on processing failures, queue buildup, database connection issues

#### 8. **Data Quality & Validation**

**Schema Registry:**
- **Confluent Schema Registry** or **AWS Glue Schema Registry**
- Validate CSV structure before processing
- Version control for data schemas

**Data Quality Framework:**
- **Great Expectations** or **Apache Griffin**
- Automated data quality checks
- Quality metrics per tenant

#### 9. **Caching Layer**

**Redis:**
- Cache frequently accessed tenant configurations
- Cache transformation rules
- Reduce database load

#### 10. **Batch Processing Optimization**

**Parallel Processing:**
- Use **Apache Spark** or **Dask** for large-scale data processing
- Process multiple files in parallel
- Distributed transformations

**Incremental Processing:**
- Track last processed timestamp per tenant
- Process only new/changed data
- Reduces processing time

### Recommended Technology Stack for 10,000 Clients

```mermaid
graph TB
    A[API Gateway<br/>Kong<br/>Rate Limiting, Authentication] --> B[Message Queue<br/>Apache Kafka<br/>Job Queue, Event Streaming]
    B --> C[Worker Pool<br/>Kubernetes + Docker<br/>ETL Workers - Auto-scaling]
    C --> D[PostgreSQL Cluster<br/>Primary + Replicas<br/>pgBouncer, Row-Level Security]
    C --> E[Object Storage<br/>S3/Azure Blob/GCS<br/>CSV File Storage]
    C --> F[Monitoring<br/>Prometheus + Grafana + ELK<br/>Metrics, Logging, Alerting]
    
    style A fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
    style B fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
    style C fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
    style D fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
    style E fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
    style F fill:#ffffff,color:#000000,stroke:#000000,stroke-width:1px
```

### Implementation Phases

**Phase 1: Multi-Tenancy (Weeks 1-2)**
- Add tenant_id to database schema
- Implement tenant context in application
- Add tenant isolation

**Phase 2: Queue System (Weeks 3-4)**
- Set up Kafka/RabbitMQ
- Convert to async job processing
- Implement worker pool

**Phase 3: Scaling Infrastructure (Weeks 5-6)**
- Containerize application
- Set up Kubernetes cluster
- Implement auto-scaling

**Phase 4: Database Optimization (Weeks 7-8)**
- Set up read replicas
- Implement connection pooling
- Add partitioning

**Phase 5: Monitoring & Observability (Weeks 9-10)**
- Set up Prometheus/Grafana
- Implement centralized logging
- Add alerting

### Cost Considerations

For 10,000 clients processing ~100 files/day each:
- **Compute**: ~50-100 worker instances (auto-scaling)
- **Database**: Managed PostgreSQL (AWS RDS, Azure Database) with read replicas
- **Storage**: Object storage for CSV files (~$0.023/GB/month)
- **Message Queue**: Managed Kafka service or self-hosted
- **Estimated Monthly Cost**: $5,000 - $15,000 depending on cloud provider and data volume

## Error Handling

The tool implements comprehensive error handling:

- **CSV Ingestion Errors**: File not found, unreadable, empty, parsing errors
- **Transformation Errors**: Invalid data formats, missing required fields
- **Database Errors**: Connection failures, constraint violations, transaction errors

All errors are logged with context and the process fails gracefully with appropriate exit codes.

## Logging

Logs are written to both:
- **Console**: INFO level and above
- **File**: `etl_migration.log` (DEBUG level and above)

Log format: `TIMESTAMP - MODULE - LEVEL - MESSAGE`

## Testing

To test the tool:

1. **Generate sample data:**
   ```bash
   python3 generate_sample_data.py
   ```

2. **Run ETL:**
   ```bash
   python3 main.py sample_employees.csv
   ```

3. **Verify in database:**
   ```bash
   psql employee_db -c "SELECT COUNT(*) FROM employees;"
   ```

4. **Test duplicate handling:**
   ```bash
   python3 main.py sample_employees.csv --duplicates skip
   python3 main.py sample_employees.csv --duplicates update
   ```

## Troubleshooting

### Database Connection Issues

**Error**: `Failed to connect to database`
- Verify PostgreSQL is running: `pg_isready`
- Check credentials in `.env` file
- Ensure database exists: `psql -l`

### CSV Parsing Errors

**Error**: `Error parsing CSV file`
- Verify CSV file is valid (check for unclosed quotes, encoding issues)
- Ensure file is UTF-8 encoded
- Check file permissions

### Transformation Warnings

Warnings about invalid emails, dates, or numeric values are expected for test data. The tool handles these gracefully by setting invalid values to NULL.

## Future Enhancements

Potential improvements for production use:

- [ ] Support for multiple CSV formats (TSV, Excel)
- [ ] Incremental processing (track last processed timestamp)
- [ ] Data validation rules configuration file
- [ ] REST API for programmatic access
- [ ] Web UI for monitoring and management
- [ ] Support for streaming data sources
- [ ] Data lineage tracking
- [ ] Automated testing suite
