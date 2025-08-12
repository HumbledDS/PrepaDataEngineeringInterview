"""
System Design Exercise 1: Real-Time Fraud Detection Pipeline
Real-world scenarios for senior data engineering interviews

Difficulty: ⭐ Expert
Time Limit: 45 minutes
Interview Context: System design questions are critical for senior roles
"""

# =============================================================================
# BUSINESS SCENARIO
# =============================================================================
"""
You're interviewing for a Senior Data Engineer position at a major financial 
services company. The interviewer presents you with this challenge:

"Design a real-time fraud detection system for our banking platform that processes 
10 million transactions per day. We need to detect fraudulent transactions within 
100 milliseconds and maintain 99.99% uptime. The system should be able to handle 
peak loads of 1000 transactions per second."

This is a classic system design question that tests your ability to:
- Understand requirements and constraints
- Design scalable architectures
- Consider trade-offs and alternatives
- Handle real-world complexities
"""

# =============================================================================
# REQUIREMENTS ANALYSIS
# =============================================================================
"""
Let's break down the requirements systematically:

1. FUNCTIONAL REQUIREMENTS:
   - Detect fraudulent transactions in real-time
   - Process 10M transactions/day (≈115 TPS average)
   - Handle peak loads of 1000 TPS
   - Response time < 100ms
   - 99.99% uptime (≈52 minutes downtime/year)

2. NON-FUNCTIONAL REQUIREMENTS:
   - Scalability: Handle 10x growth
   - Reliability: Fault tolerance and recovery
   - Security: Protect sensitive financial data
   - Monitoring: Real-time alerts and metrics
   - Compliance: Audit trails and regulatory requirements

3. CONSTRAINTS:
   - Financial data sensitivity
   - Regulatory compliance (PCI DSS, GDPR)
   - Cost considerations
   - Integration with existing systems
"""

# =============================================================================
# SYSTEM DESIGN APPROACH
# =============================================================================
"""
Follow this systematic approach for system design questions:

1. REQUIREMENTS GATHERING (5-10 minutes)
   - Clarify functional and non-functional requirements
   - Ask about data volume, latency, accuracy needs
   - Understand business context and constraints

2. HIGH-LEVEL ARCHITECTURE (15-20 minutes)
   - Draw the overall system architecture
   - Identify major components and their interactions
   - Consider data flow and processing patterns

3. DETAILED DESIGN (10-15 minutes)
   - Deep dive into critical components
   - Discuss data models and algorithms
   - Address scalability and performance

4. TRADE-OFFS & OPTIMIZATION (5-10 minutes)
   - Discuss alternatives and their implications
   - Address potential bottlenecks
   - Consider future improvements
"""

# =============================================================================
# HIGH-LEVEL ARCHITECTURE
# =============================================================================
"""
Here's the high-level architecture for the fraud detection system:

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Banking       │───▶│   API Gateway   │───▶│  Load Balancer  │
│   System        │    │ (Rate Limiting) │    │   (HAProxy)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Fraud          │◄───│  Transaction    │◄───│  Transaction    │
│  Detection      │    │   Processor     │    │    Service      │
│   Engine        │    │   (Kafka)       │    │   (Microservice)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  ML Model       │    │  Feature Store  │    │  Historical     │
│  Service        │    │   (Redis)       │    │    Data         │
│  (Real-time)    │    │                 │    │   (Database)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Decision       │    │  Alert          │    │  Audit &        │
│   Engine        │    │  Service        │    │  Compliance     │
│  (Rules + ML)   │    │  (Slack/Email)  │    │   (Logging)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
"""

# =============================================================================
# DETAILED COMPONENT DESIGN
# =============================================================================
"""
Let's dive deep into each component:

1. API GATEWAY & LOAD BALANCING:
   - Use AWS API Gateway or Kong for rate limiting
   - Implement circuit breakers for downstream services
   - Load balance across multiple fraud detection instances
   - Handle authentication and authorization

2. TRANSACTION PROCESSING:
   - Apache Kafka for high-throughput message queuing
   - Partition by transaction ID for ordering
   - Multiple consumer groups for different processing needs
   - Implement dead letter queues for failed transactions

3. FRAUD DETECTION ENGINE:
   - Real-time ML model serving (TensorFlow Serving, MLflow)
   - Rule-based engine for simple fraud patterns
   - Feature engineering pipeline for real-time data
   - Model A/B testing and gradual rollout

4. FEATURE STORE:
   - Redis for real-time features (customer history, device info)
   - Pre-computed features for common fraud patterns
   - Feature versioning and lineage tracking
   - Cache warming strategies for high-traffic patterns

5. DECISION ENGINE:
   - Combine ML predictions with business rules
   - Configurable risk thresholds per transaction type
   - Manual review queue for borderline cases
   - Real-time decision logging and audit trails
"""

# =============================================================================
# DATA FLOW & PROCESSING
# =============================================================================
"""
Transaction Processing Flow:

1. TRANSACTION INGESTION:
   - Banking system sends transaction to API Gateway
   - Rate limiting and validation
   - Load balancer routes to available fraud service instance

2. FEATURE EXTRACTION:
   - Extract transaction details (amount, location, time)
   - Enrich with customer data (history, risk score)
   - Add device and location intelligence
   - Calculate derived features (velocity, patterns)

3. FRAUD SCORING:
   - ML model generates fraud probability score
   - Rule engine applies business logic
   - Combine scores using ensemble methods
   - Apply risk thresholds and business rules

4. DECISION & ACTION:
   - Approve, decline, or flag for review
   - Send real-time response to banking system
   - Trigger alerts for high-risk transactions
   - Log decision for audit and compliance

5. FEEDBACK LOOP:
   - Collect transaction outcomes (fraud confirmed/denied)
   - Update ML models with new data
   - Adjust risk thresholds based on performance
   - Continuous model retraining and deployment
"""

# =============================================================================
# SCALABILITY CONSIDERATIONS
# =============================================================================
"""
How to handle 10M transactions/day and 1000 TPS peak:

1. HORIZONTAL SCALING:
   - Multiple fraud detection service instances
   - Kafka partitions for parallel processing
   - Redis cluster for distributed caching
   - Database sharding for historical data

2. PERFORMANCE OPTIMIZATION:
   - In-memory processing for real-time features
   - Async processing for non-critical operations
   - Connection pooling and resource management
   - Efficient data serialization (Protocol Buffers, Avro)

3. LOAD BALANCING:
   - Round-robin or least-connection algorithms
   - Health checks and automatic failover
   - Geographic distribution for global users
   - CDN for static content and caching

4. DATABASE OPTIMIZATION:
   - Read replicas for analytics queries
   - Partitioning by date and transaction type
   - Indexing strategies for common query patterns
   - Connection pooling and query optimization
"""

# =============================================================================
# RELIABILITY & FAULT TOLERANCE
# =============================================================================
"""
Ensuring 99.99% uptime:

1. REDUNDANCY:
   - Multiple availability zones
   - Active-active deployment across regions
   - Database replication and failover
   - Load balancer redundancy

2. CIRCUIT BREAKERS:
   - Prevent cascade failures
   - Graceful degradation for non-critical services
   - Fallback mechanisms for ML model failures
   - Timeout and retry policies

3. MONITORING & ALERTING:
   - Real-time metrics (latency, throughput, error rates)
   - Automated alerting for system issues
   - Health checks and self-healing
   - Performance dashboards and SLAs

4. DISASTER RECOVERY:
   - Automated backup and recovery
   - Cross-region data replication
   - Incident response procedures
   - Business continuity planning
"""

# =============================================================================
# SECURITY & COMPLIANCE
# =============================================================================
"""
Financial data security requirements:

1. DATA PROTECTION:
   - Encryption at rest and in transit (AES-256, TLS 1.3)
   - Tokenization of sensitive data (PAN, SSN)
   - Access control and authentication (OAuth 2.0, JWT)
   - Data masking for non-production environments

2. COMPLIANCE:
   - PCI DSS compliance for payment data
   - GDPR compliance for EU customers
   - SOX compliance for financial reporting
   - Regular security audits and penetration testing

3. AUDIT TRAILS:
   - Complete transaction logging
   - Decision rationale and model scores
   - User access and modification logs
   - Immutable audit logs for compliance

4. THREAT DETECTION:
   - Anomaly detection for system access
   - Rate limiting and DDoS protection
   - Intrusion detection and prevention
   - Regular security updates and patches
"""

# =============================================================================
# MONITORING & OBSERVABILITY
# =============================================================================
"""
System monitoring and observability:

1. METRICS:
   - Transaction volume and latency
   - Fraud detection accuracy and precision
   - System resource utilization
   - Business KPIs (fraud rate, false positives)

2. LOGGING:
   - Structured logging (JSON format)
   - Centralized log aggregation (ELK stack)
   - Log retention and archival policies
   - Correlation IDs for transaction tracing

3. TRACING:
   - Distributed tracing (Jaeger, Zipkin)
   - Transaction flow visualization
   - Performance bottleneck identification
   - Dependency mapping and monitoring

4. ALERTING:
   - Real-time alerts for system issues
   - Escalation procedures for critical incidents
   - On-call rotation and response times
   - Post-incident analysis and learning
"""

# =============================================================================
# COST OPTIMIZATION
# =============================================================================
"""
Managing costs for large-scale fraud detection:

1. INFRASTRUCTURE COSTS:
   - Use spot instances for non-critical workloads
   - Auto-scaling based on demand
   - Reserved instances for predictable workloads
   - Multi-region cost optimization

2. DATA STORAGE COSTS:
   - Data lifecycle management and archival
   - Compression and efficient storage formats
   - Cold storage for historical data
   - Data retention policies and cleanup

3. COMPUTING COSTS:
   - Efficient ML model serving
   - Batch processing for non-real-time workloads
   - Resource optimization and right-sizing
   - Cost monitoring and alerting

4. OPERATIONAL COSTS:
   - Automated deployment and scaling
   - Self-healing systems and reduced manual intervention
   - Efficient monitoring and alerting
   - Knowledge sharing and documentation
"""

# =============================================================================
# INTERVIEW TIPS & BEST PRACTICES
# =============================================================================
"""
How to excel in system design interviews:

1. REQUIREMENTS CLARIFICATION:
   - Ask clarifying questions about scale, latency, accuracy
   - Understand business context and constraints
   - Identify trade-offs and priorities
   - Consider edge cases and failure scenarios

2. ARCHITECTURE DESIGN:
   - Start with high-level components
   - Draw clear diagrams and explain data flow
   - Consider scalability and performance implications
   - Address security and compliance requirements

3. TECHNICAL DEPTH:
   - Discuss specific technologies and their trade-offs
   - Consider alternative approaches and their implications
   - Address potential bottlenecks and solutions
   - Discuss monitoring and operational aspects

4. COMMUNICATION:
   - Explain your thinking process clearly
   - Use analogies and examples for complex concepts
   - Listen to feedback and adjust your approach
   - Show enthusiasm and problem-solving skills

5. COMMON MISTAKES TO AVOID:
   - Jumping into implementation details too early
   - Ignoring non-functional requirements
   - Not considering failure scenarios
   - Over-engineering simple solutions
"""

# =============================================================================
# SAMPLE INTERVIEW RESPONSE
# =============================================================================
"""
Here's how you might structure your response:

"Let me start by understanding the requirements. We need to process 10M transactions 
per day with 100ms response time and 99.99% uptime. That's about 115 TPS average 
with peaks of 1000 TPS.

For this scale, I'd recommend a microservices architecture with:
1. API Gateway for rate limiting and authentication
2. Kafka for high-throughput message queuing
3. Multiple fraud detection service instances for horizontal scaling
4. Redis for real-time feature caching
5. ML model serving for real-time predictions
6. Decision engine combining ML scores with business rules

The key challenges are:
- Latency: We need in-memory processing and efficient data structures
- Scalability: Horizontal scaling with proper load balancing
- Reliability: Circuit breakers, health checks, and automatic failover
- Security: Encryption, tokenization, and compliance with PCI DSS

Let me draw the architecture and then we can dive deeper into specific components..."
"""

# =============================================================================
# FOLLOW-UP QUESTIONS TO EXPECT
# =============================================================================
"""
Be prepared for these follow-up questions:

1. SCALABILITY:
   - "What if we need to handle 100M transactions per day?"
   - "How would you handle data skew in Kafka partitions?"
   - "What about geographic distribution for global users?"

2. RELIABILITY:
   - "What happens if the ML model service goes down?"
   - "How do you handle partial system failures?"
   - "What's your disaster recovery strategy?"

3. PERFORMANCE:
   - "How do you optimize the ML model inference?"
   - "What about database query performance?"
   - "How do you handle cache misses?"

4. OPERATIONS:
   - "How do you deploy and update the system?"
   - "What monitoring and alerting do you have?"
   - "How do you handle incidents and outages?"

5. BUSINESS:
   - "What's the cost of false positives vs. false negatives?"
   - "How do you measure fraud detection effectiveness?"
   - "What about regulatory compliance and audit requirements?"
"""

# =============================================================================
# ADDITIONAL PRACTICE SCENARIOS
# =============================================================================
"""
Practice these related system design questions:

1. REAL-TIME RECOMMENDATION SYSTEM:
   - Design for 1M users, 100K products
   - Handle user behavior in real-time
   - Generate personalized recommendations

2. DATA WAREHOUSE MIGRATION:
   - Migrate 500TB from on-premise to cloud
   - Minimize downtime and data loss
   - Handle 200+ ETL jobs

3. MULTI-TENANT ANALYTICS PLATFORM:
   - Support 1000+ customers
   - Different data schemas per customer
   - Secure data isolation

4. REAL-TIME INVENTORY SYSTEM:
   - Track inventory across 1000+ stores
   - Handle 10K+ concurrent users
   - Real-time updates and notifications

5. LOG ANALYTICS PLATFORM:
   - Process 1TB of logs per day
   - Real-time search and analytics
   - Support complex queries and aggregations
"""

if __name__ == "__main__":
    print("System Design Exercise 1: Real-Time Fraud Detection")
    print("=" * 60)
    print("\nThis file contains system design exercises for senior interviews.")
    print("Practice these scenarios and understand architecture concepts.")
    print("\nFocus on systematic thinking and clear communication!")
