"""
SQL Exercise 3: Cohort Analysis & Complex Aggregations
Real-world scenarios for data engineering interviews

Difficulty: 🔴 Advanced
Time Limit: 30 minutes
Interview Context: Cohort analysis is critical for business analytics and customer behavior
"""

# =============================================================================
# BUSINESS SCENARIO
# =============================================================================
"""
You're working as a data engineer at a subscription-based SaaS company. The business 
team needs to understand customer retention patterns and lifetime value to make 
strategic decisions about:
- Customer acquisition costs and ROI
- Product feature development priorities
- Customer success and support strategies
- Pricing and packaging decisions

Your task is to build comprehensive cohort analysis queries that provide insights 
into customer behavior over time.
"""

# =============================================================================
# SAMPLE DATA SETUP
# =============================================================================
"""
-- Customer subscription data
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    email VARCHAR(100),
    signup_date DATE,
    subscription_plan VARCHAR(50),
    acquisition_channel VARCHAR(50),
    country VARCHAR(50)
);

-- Subscription events and renewals
CREATE TABLE subscriptions (
    subscription_id INT PRIMARY KEY,
    customer_id INT,
    start_date DATE,
    end_date DATE,
    plan_name VARCHAR(50),
    monthly_amount DECIMAL(10,2),
    status VARCHAR(20), -- 'active', 'cancelled', 'expired'
    cancellation_reason VARCHAR(100),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Customer usage and engagement data
CREATE TABLE customer_usage (
    usage_id INT PRIMARY KEY,
    customer_id INT,
    usage_date DATE,
    feature_name VARCHAR(50),
    usage_count INT,
    session_duration_minutes INT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Sample data
INSERT INTO customers VALUES
(1, 'John Doe', 'john@email.com', '2024-01-01', 'Pro', 'Google Ads', 'USA'),
(2, 'Jane Smith', 'jane@email.com', '2024-01-15', 'Basic', 'Organic Search', 'Canada'),
(3, 'Bob Johnson', 'bob@email.com', '2024-02-01', 'Pro', 'Facebook Ads', 'UK'),
(4, 'Alice Brown', 'alice@email.com', '2024-02-15', 'Enterprise', 'Referral', 'USA'),
(5, 'Charlie Wilson', 'charlie@email.com', '2024-03-01', 'Basic', 'Google Ads', 'Australia');

INSERT INTO subscriptions VALUES
(1, 1, '2024-01-01', '2024-12-31', 'Pro', 29.99, 'active', NULL),
(2, 2, '2024-01-15', '2024-04-15', 'Basic', 9.99, 'cancelled', 'Too expensive'),
(3, 3, '2024-02-01', '2024-12-31', 'Pro', 29.99, 'active', NULL),
(4, 4, '2024-02-15', '2024-12-31', 'Enterprise', 99.99, 'active', NULL),
(5, 5, '2024-03-01', '2024-06-01', 'Basic', 9.99, 'cancelled', 'Not using enough');
"""

# =============================================================================
# EXERCISE 1: BASIC COHORT RETENTION ANALYSIS
# =============================================================================
"""
Question: Calculate customer cohort retention rates by month.

Requirements:
- Group customers by their signup month (cohort)
- Calculate retention for months 1, 2, 3, 6, and 12
- Show retention as percentage of original cohort size
- Handle customers who may have cancelled and reactivated

Expected Output:
- Cohort month, months since signup, active customers, retention rate
- Retention rates as percentages

Hint: Use window functions to track customer activity over time.
"""

EXERCISE_1_SOLUTION = """
WITH first_signup AS (
    SELECT 
        customer_id,
        MIN(signup_date) as first_signup_date
    FROM customers
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT 
        f.customer_id,
        f.first_signup_date,
        DATE_TRUNC('month', s.start_date) as activity_month,
        DATE_DIFF('month', f.first_signup_date, s.start_date) as months_since_signup
    FROM first_signup f
    JOIN subscriptions s ON f.customer_id = s.customer_id
    WHERE s.status = 'active'
),
cohort_retention AS (
    SELECT 
        DATE_TRUNC('month', first_signup_date) as cohort_month,
        months_since_signup,
        COUNT(DISTINCT customer_id) as active_customers,
        COUNT(DISTINCT customer_id) * 100.0 / 
            FIRST_VALUE(COUNT(DISTINCT customer_id)) OVER (
                PARTITION BY DATE_TRUNC('month', first_signup_date) 
                ORDER BY months_since_signup
            ) as retention_rate
    FROM monthly_activity
    GROUP BY cohort_month, months_since_signup
)
SELECT 
    cohort_month,
    months_since_signup,
    active_customers,
    ROUND(retention_rate, 2) as retention_rate_percent
FROM cohort_retention
WHERE months_since_signup IN (0, 1, 2, 3, 6, 12)
ORDER BY cohort_month, months_since_signup;
"""

# =============================================================================
# EXERCISE 2: ADVANCED COHORT ANALYSIS WITH FEATURES
# =============================================================================
"""
Question: Analyze customer retention by subscription plan and acquisition channel.

Requirements:
- Break down retention by subscription plan type
- Include acquisition channel analysis
- Calculate average revenue per cohort
- Show churn patterns and reasons

Expected Output:
- Cohort month, plan type, channel, retention rates, avg revenue, churn reasons
- Multi-dimensional cohort analysis

Hint: You'll need to join multiple tables and use conditional aggregation.
"""

EXERCISE_2_SOLUTION = """
WITH customer_cohorts AS (
    SELECT 
        c.customer_id,
        c.signup_date,
        c.subscription_plan,
        c.acquisition_channel,
        DATE_TRUNC('month', c.signup_date) as cohort_month,
        s.monthly_amount,
        s.status,
        s.cancellation_reason,
        DATE_DIFF('month', c.signup_date, s.end_date) as months_active
    FROM customers c
    LEFT JOIN subscriptions s ON c.customer_id = s.customer_id
),
cohort_metrics AS (
    SELECT 
        cohort_month,
        subscription_plan,
        acquisition_channel,
        COUNT(DISTINCT customer_id) as cohort_size,
        COUNT(CASE WHEN months_active >= 1 THEN customer_id END) as month_1_retained,
        COUNT(CASE WHEN months_active >= 3 THEN customer_id END) as month_3_retained,
        COUNT(CASE WHEN months_active >= 6 THEN customer_id END) as month_6_retained,
        COUNT(CASE WHEN months_active >= 12 THEN customer_id END) as month_12_retained,
        AVG(monthly_amount) as avg_monthly_amount,
        COUNT(CASE WHEN status = 'cancelled' THEN customer_id END) as churned_customers,
        STRING_AGG(DISTINCT cancellation_reason, '; ') as churn_reasons
    FROM customer_cohorts
    GROUP BY cohort_month, subscription_plan, acquisition_channel
)
SELECT 
    cohort_month,
    subscription_plan,
    acquisition_channel,
    cohort_size,
    month_1_retained,
    ROUND((month_1_retained * 100.0 / cohort_size), 2) as month_1_retention,
    month_3_retained,
    ROUND((month_3_retained * 100.0 / cohort_size), 2) as month_3_retention,
    month_6_retained,
    ROUND((month_6_retained * 100.0 / cohort_size), 2) as month_6_retention,
    month_12_retained,
    ROUND((month_12_retained * 100.0 / cohort_size), 2) as month_12_retention,
    ROUND(avg_monthly_amount, 2) as avg_monthly_amount,
    churned_customers,
    churn_reasons
FROM cohort_metrics
ORDER BY cohort_month DESC, subscription_plan, acquisition_channel;
"""

# =============================================================================
# EXERCISE 3: CUSTOMER LIFETIME VALUE (CLV) ANALYSIS
# =============================================================================
"""
Question: Calculate customer lifetime value and predict future revenue.

Requirements:
- Calculate historical CLV for each customer
- Predict future CLV based on usage patterns
- Segment customers by CLV tiers
- Identify high-value customer characteristics

Expected Output:
- Customer details, historical CLV, predicted CLV, CLV tier, characteristics
- Customer segmentation analysis

Hint: Use window functions and conditional logic for predictions.
"""

EXERCISE_3_SOLUTION = """
WITH customer_revenue AS (
    SELECT 
        c.customer_id,
        c.customer_name,
        c.subscription_plan,
        c.acquisition_channel,
        c.signup_date,
        COUNT(DISTINCT s.subscription_id) as total_subscriptions,
        SUM(s.monthly_amount * 
            CASE 
                WHEN s.status = 'active' THEN 
                    GREATEST(DATE_DIFF('month', s.start_date, CURRENT_DATE), 1)
                ELSE 
                    DATE_DIFF('month', s.start_date, s.end_date)
            END
        ) as historical_revenue,
        AVG(s.monthly_amount) as avg_monthly_amount,
        MAX(s.end_date) as last_subscription_date
    FROM customers c
    LEFT JOIN subscriptions s ON c.customer_id = s.customer_id
    GROUP BY c.customer_id, c.customer_name, c.subscription_plan, c.acquisition_channel, c.signup_date
),
usage_patterns AS (
    SELECT 
        customer_id,
        COUNT(DISTINCT usage_date) as active_days,
        AVG(usage_count) as avg_daily_usage,
        AVG(session_duration_minutes) as avg_session_duration
    FROM customer_usage
    GROUP BY customer_id
),
clv_analysis AS (
    SELECT 
        cr.*,
        COALESCE(up.active_days, 0) as active_days,
        COALESCE(up.avg_daily_usage, 0) as avg_daily_usage,
        COALESCE(up.avg_session_duration, 0) as avg_session_duration,
        -- Predict future CLV based on usage patterns
        CASE 
            WHEN up.avg_daily_usage > 10 AND up.avg_session_duration > 30 THEN
                cr.avg_monthly_amount * 24  -- High engagement: 2 years
            WHEN up.avg_daily_usage > 5 AND up.avg_session_duration > 15 THEN
                cr.avg_monthly_amount * 18  -- Medium engagement: 1.5 years
            WHEN up.avg_daily_usage > 0 THEN
                cr.avg_monthly_amount * 12  -- Low engagement: 1 year
            ELSE
                cr.avg_monthly_amount * 6   -- No usage: 6 months
        END as predicted_clv,
        -- CLV Tier classification
        CASE 
            WHEN cr.historical_revenue > 1000 THEN 'Premium'
            WHEN cr.historical_revenue > 500 THEN 'High Value'
            WHEN cr.historical_revenue > 100 THEN 'Medium Value'
            ELSE 'Low Value'
        END as clv_tier
    FROM customer_revenue cr
    LEFT JOIN usage_patterns up ON cr.customer_id = up.customer_id
)
SELECT 
    customer_id,
    customer_name,
    subscription_plan,
    acquisition_channel,
    signup_date,
    total_subscriptions,
    ROUND(historical_revenue, 2) as historical_clv,
    ROUND(predicted_clv, 2) as predicted_clv,
    clv_tier,
    active_days,
    avg_daily_usage,
    ROUND(avg_session_duration, 2) as avg_session_duration,
    -- Customer characteristics for analysis
    CASE 
        WHEN subscription_plan IN ('Pro', 'Enterprise') THEN 'Premium Plan'
        ELSE 'Basic Plan'
    END as plan_category,
    CASE 
        WHEN acquisition_channel IN ('Google Ads', 'Facebook Ads') THEN 'Paid Acquisition'
        WHEN acquisition_channel = 'Referral' THEN 'Referral'
        ELSE 'Organic'
    END as acquisition_category
FROM clv_analysis
ORDER BY historical_revenue DESC, predicted_clv DESC;
"""

# =============================================================================
# EXERCISE 4: ADVANCED COHORT SEGMENTATION
# =============================================================================
"""
Question: Create dynamic customer segments based on behavior patterns.

Requirements:
- Segment customers by usage frequency and engagement
- Identify at-risk customers for churn
- Create customer journey stages
- Calculate segment-specific metrics

Expected Output:
- Customer segments, journey stages, risk scores, recommendations
- Behavioral segmentation analysis

Hint: Use multiple CTEs and complex conditional logic for segmentation.
"""

EXERCISE_4_SOLUTION = """
WITH customer_behavior AS (
    SELECT 
        c.customer_id,
        c.customer_name,
        c.subscription_plan,
        c.signup_date,
        -- Usage metrics
        COUNT(DISTINCT cu.usage_date) as total_usage_days,
        COUNT(cu.usage_id) as total_usage_events,
        AVG(cu.usage_count) as avg_usage_per_day,
        AVG(cu.session_duration_minutes) as avg_session_duration,
        -- Subscription metrics
        COUNT(DISTINCT s.subscription_id) as subscription_count,
        MAX(s.end_date) as last_subscription_date,
        -- Recency, Frequency, Monetary (RFM) analysis
        DATE_DIFF('day', MAX(cu.usage_date), CURRENT_DATE) as days_since_last_usage,
        DATE_DIFF('day', c.signup_date, CURRENT_DATE) as customer_age_days
    FROM customers c
    LEFT JOIN customer_usage cu ON c.customer_id = cu.customer_id
    LEFT JOIN subscriptions s ON c.customer_id = s.customer_id
    GROUP BY c.customer_id, c.customer_name, c.subscription_plan, c.signup_date
),
behavioral_segments AS (
    SELECT 
        *,
        -- Usage-based segmentation
        CASE 
            WHEN total_usage_days >= 20 AND avg_usage_per_day >= 10 THEN 'Power User'
            WHEN total_usage_days >= 10 AND avg_usage_per_day >= 5 THEN 'Regular User'
            WHEN total_usage_days >= 5 AND avg_usage_per_day >= 2 THEN 'Occasional User'
            WHEN total_usage_days >= 1 THEN 'Light User'
            ELSE 'Inactive User'
        END as usage_segment,
        -- Engagement-based segmentation
        CASE 
            WHEN avg_session_duration >= 45 THEN 'Highly Engaged'
            WHEN avg_session_duration >= 20 THEN 'Moderately Engaged'
            WHEN avg_session_duration >= 5 THEN 'Low Engagement'
            ELSE 'No Engagement'
        END as engagement_segment,
        -- Risk assessment
        CASE 
            WHEN days_since_last_usage > 30 AND subscription_plan = 'Basic' THEN 'High Risk'
            WHEN days_since_last_usage > 15 AND avg_usage_per_day < 2 THEN 'Medium Risk'
            WHEN days_since_last_usage > 7 AND total_usage_events < 10 THEN 'Low Risk'
            ELSE 'No Risk'
        END as churn_risk
    FROM customer_behavior
),
customer_journey AS (
    SELECT 
        *,
        -- Customer journey stage
        CASE 
            WHEN customer_age_days <= 7 THEN 'Onboarding'
            WHEN customer_age_days <= 30 THEN 'Activation'
            WHEN customer_age_days <= 90 THEN 'Retention'
            WHEN customer_age_days <= 365 THEN 'Growth'
            ELSE 'Maturity'
        END as journey_stage,
        -- Next best action
        CASE 
            WHEN churn_risk = 'High Risk' THEN 'Immediate intervention needed'
            WHEN churn_risk = 'Medium Risk' THEN 'Engagement campaign'
            WHEN usage_segment = 'Inactive User' THEN 'Reactivation campaign'
            WHEN engagement_segment = 'No Engagement' THEN 'Feature education'
            WHEN subscription_plan = 'Basic' AND usage_segment = 'Power User' THEN 'Upgrade opportunity'
            ELSE 'Continue current strategy'
        END as recommended_action
    FROM behavioral_segments
)
SELECT 
    customer_id,
    customer_name,
    subscription_plan,
    usage_segment,
    engagement_segment,
    churn_risk,
    journey_stage,
    recommended_action,
    -- Segment metrics
    total_usage_days,
    total_usage_events,
    ROUND(avg_usage_per_day, 2) as avg_usage_per_day,
    ROUND(avg_session_duration, 2) as avg_session_duration,
    customer_age_days,
    days_since_last_usage,
    -- Segment summary
    CASE 
        WHEN usage_segment = 'Power User' AND engagement_segment = 'Highly Engaged' THEN 'Champion'
        WHEN usage_segment IN ('Power User', 'Regular User') AND churn_risk = 'No Risk' THEN 'Loyal'
        WHEN churn_risk = 'High Risk' THEN 'At Risk'
        WHEN usage_segment = 'Inactive User' THEN 'Dormant'
        ELSE 'Standard'
    END as customer_category
FROM customer_journey
ORDER BY 
    CASE churn_risk 
        WHEN 'High Risk' THEN 1 
        WHEN 'Medium Risk' THEN 2 
        WHEN 'Low Risk' THEN 3 
        ELSE 4 
    END,
    total_usage_events DESC;
"""

# =============================================================================
# INTERVIEW TIPS
# =============================================================================
"""
Common Follow-up Questions:

1. "How would you optimize these queries for large datasets?"
   - Use proper indexing on date and ID columns
   - Implement partitioning by date
   - Consider materialized views for complex aggregations
   - Use approximate functions for large-scale analytics

2. "What about real-time cohort analysis?"
   - Implement streaming analytics with Kafka/Flink
   - Use time-series databases for real-time metrics
   - Implement incremental processing
   - Cache frequently accessed cohort data

3. "How do you handle seasonality in cohort analysis?"
   - Adjust for seasonal patterns in retention
   - Use year-over-year comparisons
   - Implement seasonal decomposition
   - Consider business cycles and events

Key Concepts to Master:
- Window Functions: LAG, LEAD, ROW_NUMBER, RANK
- Date Functions: DATE_TRUNC, DATE_DIFF, date arithmetic
- Conditional Aggregation: CASE statements with aggregations
- Complex CTEs and subqueries
- Cohort analysis methodologies

Performance Considerations:
- Index on date columns for time-based queries
- Use appropriate date functions for your database
- Consider partitioning large tables by date
- Use materialized views for complex cohort calculations
"""

# =============================================================================
# ADDITIONAL PRACTICE
# =============================================================================
"""
Variations to Try:
1. Analyze retention by feature usage patterns
2. Create customer lifetime value predictions with ML
3. Implement A/B testing analysis for cohort comparisons
4. Build real-time cohort dashboards

Real-World Applications:
- Subscription business analytics
- Customer success metrics
- Product development prioritization
- Marketing campaign effectiveness
- Customer churn prediction

Next Steps:
- Practice with real subscription data
- Implement cohort analysis dashboards
- Learn about advanced analytics tools
- Build predictive models for customer behavior
"""

if __name__ == "__main__":
    print("SQL Exercise 3: Cohort Analysis & Complex Aggregations")
    print("=" * 60)
    print("\nThis file contains SQL exercises for cohort analysis scenarios.")
    print("Practice these queries and understand customer analytics concepts.")
    print("\nSolutions are provided as reference - try to solve them first!")
