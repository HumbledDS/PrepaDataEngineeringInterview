"""
SQL Exercise 2: Data Quality & Deduplication
Real-world scenarios for data engineering interviews

Difficulty: 🟡 Intermediate
Time Limit: 20 minutes
Interview Context: Data quality is critical for data engineering roles
"""

# =============================================================================
# BUSINESS SCENARIO
# =============================================================================
"""
You're working as a data engineer at a financial services company. The data 
quality team has identified several issues:
- Duplicate customer records with slight variations
- Inconsistent data formats across systems
- Missing critical information in customer profiles
- Data validation failures in production pipelines

Your task is to clean and deduplicate the customer data while maintaining 
data integrity and audit trails.
"""

# =============================================================================
# SAMPLE DATA SETUP
# =============================================================================
"""
-- Customer data with quality issues
CREATE TABLE customers_raw (
    customer_id INT,
    customer_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    created_date TIMESTAMP,
    source_system VARCHAR(50),
    last_updated TIMESTAMP
);

-- Sample data with duplicates and inconsistencies
INSERT INTO customers_raw VALUES
(1, 'John Doe', 'john.doe@email.com', '+1-555-0123', '123 Main St', '2024-01-15', 'CRM', '2024-01-15'),
(2, 'John Doe', 'john.doe@email.com', '+1-555-0123', '123 Main St', '2024-01-15', 'WEB', '2024-01-16'),
(3, 'Jane Smith', 'jane.smith@email.com', '+1-555-0456', '456 Oak Ave', '2024-01-20', 'CRM', '2024-01-20'),
(4, 'Jane Smith', 'jane.smith@email.com', '+1-555-0456', '456 Oak Ave', '2024-01-20', 'API', '2024-01-21'),
(5, 'Bob Johnson', 'bob.johnson@email.com', '+1-555-0789', '789 Pine Rd', '2024-01-25', 'CRM', '2024-01-25'),
(6, 'Bob Johnson', 'bob.johnson@email.com', '+1-555-0789', '789 Pine Rd', '2024-01-25', 'WEB', '2024-01-26'),
(7, 'Alice Brown', 'alice.brown@email.com', '+1-555-0321', '321 Elm St', '2024-01-30', 'CRM', '2024-01-30'),
(8, 'Alice Brown', 'alice.brown@email.com', '+1-555-0321', '321 Elm St', '2024-01-30', 'API', '2024-01-31');
"""

# =============================================================================
# EXERCISE 1: BASIC DEDUPLICATION
# =============================================================================
"""
Question: Remove duplicate customer records based on email address.

Requirements:
- Keep only one record per unique email
- Choose the record with the most recent last_updated timestamp
- Show the deduplicated results

Expected Output:
- Customer ID, name, email, phone, address, created_date, source_system, last_updated
- One record per unique email (the most recent one)

Hint: Use ROW_NUMBER() with PARTITION BY email and ORDER BY last_updated DESC.
"""

EXERCISE_1_SOLUTION = """
WITH customer_ranks AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY last_updated DESC
        ) as rn
    FROM customers_raw
    WHERE email IS NOT NULL 
    AND email LIKE '%@%'
)
SELECT 
    customer_id, 
    customer_name, 
    email, 
    phone, 
    address, 
    created_date, 
    source_system, 
    last_updated
FROM customer_ranks 
WHERE rn = 1
ORDER BY email;
"""

# =============================================================================
# EXERCISE 2: ADVANCED DEDUPLICATION WITH FUZZY MATCHING
# =============================================================================
"""
Question: Identify potential duplicate customers based on name similarity and phone number.

Requirements:
- Use fuzzy matching on customer names (consider typos and variations)
- Match on phone numbers (with and without formatting)
- Create a report of potential duplicates for manual review

Expected Output:
- Group ID, customer names, emails, phone numbers, similarity score
- Grouped by potential duplicates

Hint: You'll need to use string functions and create groups based on similarity.
"""

EXERCISE_2_SOLUTION = """
WITH normalized_customers AS (
    SELECT 
        customer_id,
        customer_name,
        LOWER(TRIM(customer_name)) as normalized_name,
        REGEXP_REPLACE(phone, '[^0-9]', '', 'g') as clean_phone,
        email,
        address
    FROM customers_raw
    WHERE customer_name IS NOT NULL
),
potential_duplicates AS (
    SELECT 
        c1.customer_id as id1,
        c1.customer_name as name1,
        c1.email as email1,
        c1.clean_phone as phone1,
        c2.customer_id as id2,
        c2.customer_name as name2,
        c2.email as email2,
        c2.clean_phone as phone2,
        CASE 
            WHEN c1.clean_phone = c2.clean_phone THEN 1
            ELSE 0
        END as phone_match,
        CASE 
            WHEN c1.normalized_name = c2.normalized_name THEN 1
            WHEN c1.normalized_name LIKE '%' || c2.normalized_name || '%' THEN 0.8
            WHEN c2.normalized_name LIKE '%' || c1.normalized_name || '%' THEN 0.8
            ELSE 0
        END as name_similarity
    FROM normalized_customers c1
    JOIN normalized_customers c2 ON c1.customer_id < c2.customer_id
    WHERE (c1.clean_phone = c2.clean_phone OR c1.normalized_name = c2.normalized_name)
)
SELECT 
    CONCAT(id1, '-', id2) as duplicate_group,
    name1,
    email1,
    phone1,
    name2,
    email2,
    phone2,
    phone_match,
    name_similarity,
    (phone_match + name_similarity) / 2 as overall_similarity
FROM potential_duplicates
WHERE (phone_match + name_similarity) / 2 >= 0.5
ORDER BY overall_similarity DESC;
"""

# =============================================================================
# EXERCISE 3: DATA VALIDATION AND CLEANING
# =============================================================================
"""
Question: Create a comprehensive data quality report and clean the customer data.

Requirements:
- Validate email format and domain
- Check for missing required fields
- Standardize phone number format
- Create a data quality score per record
- Generate summary statistics

Expected Output:
- Data quality metrics summary
- List of records requiring manual review
- Cleaned customer data

Hint: Use CASE statements for validation and scoring.
"""

EXERCISE_3_SOLUTION = """
-- Data Quality Validation
WITH data_quality AS (
    SELECT 
        customer_id,
        customer_name,
        email,
        phone,
        address,
        created_date,
        source_system,
        last_updated,
        -- Email validation
        CASE 
            WHEN email IS NULL THEN 0
            WHEN email ~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$' THEN 1
            ELSE 0.5
        END as email_valid,
        -- Phone validation
        CASE 
            WHEN phone IS NULL THEN 0
            WHEN REGEXP_REPLACE(phone, '[^0-9]', '', 'g') ~ '^[0-9]{10,15}$' THEN 1
            ELSE 0.5
        END as phone_valid,
        -- Name validation
        CASE 
            WHEN customer_name IS NULL OR LENGTH(TRIM(customer_name)) < 2 THEN 0
            WHEN customer_name ~ '^[A-Za-z\s\'-]+$' THEN 1
            ELSE 0.8
        END as name_valid,
        -- Completeness check
        CASE 
            WHEN customer_name IS NOT NULL AND email IS NOT NULL AND phone IS NOT NULL THEN 1
            WHEN customer_name IS NOT NULL AND (email IS NOT NULL OR phone IS NOT NULL) THEN 0.7
            ELSE 0.3
        END as completeness_score
    FROM customers_raw
),
quality_scores AS (
    SELECT 
        *,
        (email_valid + phone_valid + name_valid + completeness_score) / 4 as overall_quality_score
    FROM data_quality
)
-- Data Quality Report
SELECT 
    'DATA QUALITY SUMMARY' as report_type,
    COUNT(*) as total_records,
    ROUND(AVG(overall_quality_score) * 100, 2) as avg_quality_score,
    COUNT(CASE WHEN overall_quality_score >= 0.8 THEN 1 END) as high_quality_records,
    COUNT(CASE WHEN overall_quality_score < 0.5 THEN 1 END) as low_quality_records,
    COUNT(CASE WHEN email_valid = 0 THEN 1 END) as invalid_emails,
    COUNT(CASE WHEN phone_valid = 0 THEN 1 END) as invalid_phones,
    COUNT(CASE WHEN name_valid = 0 THEN 1 END) as invalid_names
FROM quality_scores

UNION ALL

-- Records requiring manual review
SELECT 
    'RECORDS FOR REVIEW' as report_type,
    customer_id,
    overall_quality_score,
    CASE 
        WHEN email_valid = 0 THEN 'Invalid email'
        WHEN phone_valid = 0 THEN 'Invalid phone'
        WHEN name_valid = 0 THEN 'Invalid name'
        WHEN overall_quality_score < 0.5 THEN 'Low overall quality'
        ELSE 'OK'
    END as issue_type,
    email_valid,
    phone_valid,
    name_valid,
    completeness_score
FROM quality_scores
WHERE overall_quality_score < 0.8
ORDER BY overall_quality_score ASC;
"""

# =============================================================================
# EXERCISE 4: MERGE STRATEGY FOR DEDUPLICATED DATA
# =============================================================================
"""
Question: Implement a merge strategy to consolidate duplicate customer records.

Requirements:
- Create a master customer table with the best data from duplicates
- Implement a merge strategy that preserves all unique information
- Create an audit trail of merged records
- Handle conflicts (e.g., different phone numbers for same customer)

Expected Output:
- Master customer table with consolidated records
- Merge audit log
- Conflict resolution report

Hint: Use window functions and aggregation to consolidate information.
"""

EXERCISE_4_SOLUTION = """
-- Step 1: Create master customer table with best data
WITH deduplicated_customers AS (
    SELECT 
        LOWER(TRIM(email)) as master_email,
        FIRST_VALUE(customer_name) OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY 
                CASE WHEN customer_name IS NOT NULL THEN 1 ELSE 0 END DESC,
                LENGTH(TRIM(customer_name)) DESC,
                last_updated DESC
        ) as best_name,
        FIRST_VALUE(phone) OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY 
                CASE WHEN phone IS NOT NULL THEN 1 ELSE 0 END DESC,
                LENGTH(REGEXP_REPLACE(phone, '[^0-9]', '', 'g')) DESC,
                last_updated DESC
        ) as best_phone,
        FIRST_VALUE(address) OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY 
                CASE WHEN address IS NOT NULL THEN 1 ELSE 0 END DESC,
                LENGTH(address) DESC,
                last_updated DESC
        ) as best_address,
        MIN(created_date) as earliest_created,
        MAX(last_updated) as latest_updated,
        STRING_AGG(DISTINCT source_system, ', ') as all_sources,
        COUNT(*) as duplicate_count
    FROM customers_raw
    WHERE email IS NOT NULL AND email LIKE '%@%'
    GROUP BY LOWER(TRIM(email))
)
-- Master customer table
SELECT 
    ROW_NUMBER() OVER (ORDER BY master_email) as master_customer_id,
    master_email as email,
    best_name as customer_name,
    best_phone as phone,
    best_address as address,
    earliest_created as created_date,
    latest_updated as last_updated,
    all_sources,
    duplicate_count,
    CASE 
        WHEN duplicate_count > 1 THEN 'MERGED'
        ELSE 'SINGLE'
    END as record_status
FROM deduplicated_customers
ORDER BY master_email;

-- Step 2: Create merge audit log
WITH merge_audit AS (
    SELECT 
        LOWER(TRIM(email)) as master_email,
        customer_id,
        customer_name,
        phone,
        address,
        source_system,
        created_date,
        last_updated,
        ROW_NUMBER() OVER (
            PARTITION BY LOWER(TRIM(email)) 
            ORDER BY last_updated DESC
        ) as record_rank
    FROM customers_raw
    WHERE email IS NOT NULL AND email LIKE '%@%'
)
SELECT 
    'MERGE_AUDIT' as log_type,
    master_email,
    customer_id,
    CASE 
        WHEN record_rank = 1 THEN 'KEPT'
        ELSE 'MERGED'
    END as action_taken,
    customer_name,
    phone,
    address,
    source_system,
    created_date,
    last_updated,
    CURRENT_TIMESTAMP as merge_timestamp
FROM merge_audit
ORDER BY master_email, record_rank;
"""

# =============================================================================
# INTERVIEW TIPS
# =============================================================================
"""
Common Follow-up Questions:

1. "How would you handle this at scale with millions of records?"
   - Use batch processing and incremental updates
   - Implement parallel processing with Spark or similar
   - Use database-specific features (e.g., PostgreSQL's UNLOGGED tables)

2. "What about real-time deduplication?"
   - Implement streaming deduplication with Kafka
   - Use probabilistic data structures (Bloom filters)
   - Cache recent records in Redis

3. "How do you ensure data quality in production?"
   - Implement data quality checks in ETL pipelines
   - Use tools like Great Expectations or dbt tests
   - Set up monitoring and alerting for quality issues

Key Concepts to Master:
- Window Functions: ROW_NUMBER(), RANK(), DENSE_RANK()
- String Functions: REGEXP_REPLACE, LOWER, TRIM
- Data Validation: Pattern matching, format checking
- Audit Trails: Tracking changes and merges

Performance Considerations:
- Index on email and phone columns for deduplication
- Use CTEs for complex logic
- Consider materialized views for frequent queries
- Test with realistic data volumes
"""

# =============================================================================
# ADDITIONAL PRACTICE
# =============================================================================
"""
Variations to Try:
1. Handle international phone number formats
2. Implement fuzzy name matching with edit distance
3. Create data quality dashboards
4. Handle address standardization and geocoding

Real-World Applications:
- Customer data consolidation
- Master data management
- Data migration projects
- Compliance and audit requirements

Next Steps:
- Practice with real customer datasets
- Implement data quality monitoring
- Learn about data governance tools
- Build automated deduplication pipelines
"""

if __name__ == "__main__":
    print("SQL Exercise 2: Data Quality & Deduplication")
    print("=" * 55)
    print("\nThis file contains SQL exercises for data quality scenarios.")
    print("Practice these queries and understand data cleaning concepts.")
    print("\nSolutions are provided as reference - try to solve them first!")
