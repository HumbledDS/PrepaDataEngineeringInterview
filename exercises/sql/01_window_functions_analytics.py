"""
SQL Exercise 1: Window Functions & Analytics
Real-world scenarios for data engineering interviews

Difficulty: 🟡 Intermediate
Time Limit: 15 minutes
Interview Context: Common in data engineer interviews to test analytical SQL skills
"""

# =============================================================================
# BUSINESS SCENARIO
# =============================================================================
"""
You're working for an e-commerce company (similar to TrouveTout) that needs to 
analyze customer behavior patterns. The data team wants to understand:
- Customers who spend above their monthly average
- Customer ranking by total spend within their region  
- Month-over-month growth for each customer segment
"""

# =============================================================================
# SAMPLE DATA SETUP
# =============================================================================
"""
-- Create sample tables for practice
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    region VARCHAR(50),
    customer_tier VARCHAR(20),
    signup_date DATE
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    order_date DATE,
    order_amount DECIMAL(10,2),
    order_status VARCHAR(20),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id INT PRIMARY KEY,
    order_id INT,
    product_id INT,
    quantity INT,
    unit_price DECIMAL(10,2),
    category VARCHAR(50),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
"""

# =============================================================================
# EXERCISE 1: ABOVE AVERAGE SPENDERS
# =============================================================================
"""
Question: Find customers with orders above their monthly average spending.

Requirements:
- Use window functions to calculate monthly averages
- Show customer name, order date, amount, and monthly average
- Filter for orders above the monthly average

Expected Output:
- Customer name, order date, order amount, monthly average
- Only orders where amount > monthly average

Hint: Think about partitioning by customer and month, then comparing 
individual orders to the average.
"""

EXERCISE_1_SOLUTION = """
WITH monthly_avg AS (
    SELECT 
        customer_id,
        DATE_TRUNC('month', order_date) as month,
        AVG(order_amount) OVER (
            PARTITION BY customer_id, DATE_TRUNC('month', order_date)
        ) as avg_monthly_amount
    FROM orders
)
SELECT DISTINCT
    c.customer_name,
    o.order_date,
    o.order_amount,
    ma.avg_monthly_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN monthly_avg ma ON o.customer_id = ma.customer_id 
    AND DATE_TRUNC('month', o.order_date) = ma.month
WHERE o.order_amount > ma.avg_monthly_amount
ORDER BY c.customer_name, o.order_date;
"""

# =============================================================================
# EXERCISE 2: REGIONAL CUSTOMER RANKINGS
# =============================================================================
"""
Question: Rank customers by total spend within their region.

Requirements:
- Use ROW_NUMBER() to rank customers within each region
- Show customer name, region, total spend, and regional rank
- Handle ties appropriately

Expected Output:
- Customer name, region, total spend, regional rank
- Ranks reset for each region

Hint: You'll need to aggregate customer spending first, then rank within partitions.
"""

EXERCISE_2_SOLUTION = """
WITH customer_totals AS (
    SELECT 
        c.customer_id,
        c.customer_name,
        c.region,
        SUM(o.order_amount) as total_spend
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT 
    customer_name,
    region,
    total_spend,
    ROW_NUMBER() OVER (
        PARTITION BY region 
        ORDER BY total_spend DESC
    ) as regional_rank
FROM customer_totals
ORDER BY region, regional_rank;
"""

# =============================================================================
# EXERCISE 3: MONTH-OVER-MONTH GROWTH
# =============================================================================
"""
Question: Calculate month-over-month growth for each customer segment.

Requirements:
- Use LAG() function to compare current month to previous month
- Calculate percentage growth
- Handle cases where there's no previous month data

Expected Output:
- Month, customer tier, total revenue, previous month revenue, growth %
- Growth percentage (positive or negative)

Hint: You'll need to aggregate by month and tier first, then use LAG to compare months.
"""

EXERCISE_3_SOLUTION = """
WITH monthly_revenue AS (
    SELECT 
        DATE_TRUNC('month', o.order_date) as month,
        c.customer_tier,
        SUM(o.order_amount) as total_revenue
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY DATE_TRUNC('month', o.order_date), c.customer_tier
),
revenue_with_lag AS (
    SELECT 
        month,
        customer_tier,
        total_revenue,
        LAG(total_revenue) OVER (
            PARTITION BY customer_tier 
            ORDER BY month
        ) as prev_month_revenue
    FROM monthly_revenue
)
SELECT 
    month,
    customer_tier,
    total_revenue,
    prev_month_revenue,
    CASE 
        WHEN prev_month_revenue IS NULL THEN NULL
        WHEN prev_month_revenue = 0 THEN NULL
        ELSE ROUND(
            ((total_revenue - prev_month_revenue) / prev_month_revenue) * 100, 2
        )
    END as growth_percentage
FROM revenue_with_lag
ORDER BY customer_tier, month;
"""

# =============================================================================
# INTERVIEW TIPS
# =============================================================================
"""
Common Follow-up Questions:

1. "How would you optimize this query for performance?"
   - Add proper indexes on join columns
   - Consider materialized views for complex aggregations
   - Use partitioning for large tables

2. "What if the data volume increases 10x?"
   - Consider incremental processing
   - Use summary tables for common aggregations
   - Implement data archiving strategies

3. "How would you test this query?"
   - Unit tests with known data
   - Performance testing with realistic data volumes
   - Data quality checks for edge cases

Key Concepts to Master:
- Window Functions: OVER, PARTITION BY, ORDER BY
- Common Table Expressions (CTEs): WITH clause for readability
- Aggregation Functions: SUM, AVG, COUNT with GROUP BY
- Date Functions: DATE_TRUNC, date arithmetic

Performance Considerations:
- Avoid SELECT * in production queries
- Use appropriate data types for dates and numbers
- Consider query execution plans
- Test with realistic data volumes
"""

# =============================================================================
# ADDITIONAL PRACTICE
# =============================================================================
"""
Variations to Try:
1. Change the time window from monthly to weekly or quarterly
2. Add more dimensions like product category or order status
3. Calculate running totals instead of just monthly averages
4. Handle edge cases like customers with no orders

Real-World Applications:
- Customer segmentation analysis
- Sales performance tracking
- Churn prediction features
- Revenue forecasting models

Next Steps:
- Practice with your own datasets
- Time yourself on similar problems
- Explain your solutions to others
- Build a portfolio of SQL solutions
"""

if __name__ == "__main__":
    print("SQL Exercise 1: Window Functions & Analytics")
    print("=" * 50)
    print("\nThis file contains SQL exercises for interview preparation.")
    print("Practice these queries and understand the concepts deeply.")
    print("\nSolutions are provided as reference - try to solve them first!")
