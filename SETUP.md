# Quick Setup Guide

## Environment Configuration

Create a `.env` file in the project root with the following content:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=employee_db
DB_USER=postgres
DB_PASSWORD=postgres

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=etl_migration.log
```

**Note**: Update `DB_PASSWORD` with your actual PostgreSQL password.

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create the database:
   ```bash
   createdb employee_db
   ```

3. Generate sample data:
   ```bash
   python3 generate_sample_data.py
   ```

4. Run the ETL tool:
   ```bash
   python3 main.py sample_employees.csv
   ```

For detailed instructions, see [README.md](README.md).

