"""Script to generate sample employee CSV data."""
import pandas as pd
import random
from datetime import datetime, timedelta

def generate_sample_employees(num_employees: int = 50) -> pd.DataFrame:
    """Generate sample employee data."""
    
    first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 
                   'Robert', 'Jessica', 'William', 'Ashley', 'James', 'Amanda',
                   'Christopher', 'Melissa', 'Daniel', 'Nicole', 'Matthew', 'Michelle']
    
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia',
                  'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez',
                  'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson']
    
    departments = ['Engineering', 'Sales', 'Marketing', 'HR', 'Finance', 
                   'IT', 'Operations', 'R&D', 'Customer Support']
    
    domains = ['company.com', 'example.org', 'business.net']
    
    employees = []
    
    for i in range(num_employees):
        first = random.choice(first_names)
        last = random.choice(last_names)
        email = f"{first.lower()}.{last.lower()}@{random.choice(domains)}"
        
        # Add some data quality issues for testing
        if i % 10 == 0:
            email = email.upper()  # Some emails in uppercase
        if i % 15 == 0:
            email = f"  {email}  "  # Some with whitespace
        
        hire_date = datetime.now() - timedelta(days=random.randint(30, 3650))
        hire_date_str = random.choice([
            hire_date.strftime('%Y-%m-%d'),
            hire_date.strftime('%m/%d/%Y'),
            hire_date.strftime('%d-%m-%Y'),
        ])
        
        department = random.choice(departments)
        if i % 12 == 0:
            department = department.upper()  # Some departments in uppercase
        if i % 8 == 0:
            department = f"  {department}  "  # Some with whitespace
        
        salary = random.randint(40000, 150000)
        if i % 20 == 0:
            salary = f"${salary:,}"  # Some with currency formatting
        if i % 25 == 0:
            salary = None  # Some missing values
        
        employee = {
            'first_name': first,
            'last_name': last,
            'email': email,
            'hire_date': hire_date_str,
            'department': department,
            'salary': salary,
            'employee_id': f"EMP{1000 + i}"
        }
        
        # Add some completely missing rows
        if i % 30 == 0:
            employee['email'] = None
        
        employees.append(employee)
    
    df = pd.DataFrame(employees)
    return df


if __name__ == '__main__':
    print("Generating sample employee data...")
    df = generate_sample_employees(50)
    output_file = 'sample_employees.csv'
    df.to_csv(output_file, index=False)
    print(f"Generated {len(df)} employee records in {output_file}")

