COMPLIANCE_POLICIES = [
    {
        "id": "AML_001",
        "title": "Anti-Money Laundering — High Value Transaction Thresholds",
        "content": (
            "Transactions exceeding $10,000 must be reported to FinCEN via a Currency Transaction Report (CTR). "
            "Transactions exceeding $50,000 require enhanced due diligence and senior compliance officer sign-off. "
            "Multiple transactions by the same account within 24 hours that collectively exceed $10,000 must be treated "
            "as a single reportable transaction (aggregation rule). Accounts with more than 3 high-value transactions "
            "in a rolling 30-day window must be flagged for AML review."
        ),
    },
    {
        "id": "FRAUD_002",
        "title": "Transaction Velocity and Fraud Prevention Rules",
        "content": (
            "Any account executing more than 10 transactions within a single hour must be automatically blocked "
            "and referred to the fraud investigation team. Accounts with more than 5 unique merchants contacted "
            "within 30 minutes are flagged as potential account takeover. Card-not-present transactions above $500 "
            "from a new device or IP address require step-up authentication. Repeated failed authentication attempts "
            "(more than 3 within 15 minutes) must trigger a temporary account lock."
        ),
    },
    {
        "id": "KYC_003",
        "title": "Know Your Customer — Geographic Risk Policy",
        "content": (
            "Transactions originating from or destined to OFAC-sanctioned countries (Iran, North Korea, Syria, Cuba, "
            "Russia — select entities) must be automatically blocked. Transactions involving high-risk jurisdictions "
            "(as defined by FATF grey and black lists) require manual compliance review before processing. "
            "New accounts opened with addresses in high-risk geographies require enhanced identity verification "
            "including government-issued ID and proof of address within 30 days. Geographic anomalies — a customer "
            "transacting from a country different from their registered address — must be flagged."
        ),
    },
    {
        "id": "RISK_004",
        "title": "Account Behavior and Risk Scoring Policy",
        "content": (
            "Accounts dormant for more than 12 months that suddenly initiate transactions above $1,000 must be "
            "flagged for review before processing. Accounts with an internal risk score above 0.75 are subject to "
            "enhanced monitoring: all transactions above $500 require compliance review. New accounts (less than "
            "30 days old) are limited to transactions of $5,000 or less. Accounts with risk scores between 0.5 "
            "and 0.75 are monitored accounts — transactions above $2,500 are flagged. Risk scores are recalculated "
            "daily based on transaction history, geographic exposure, and counterparty risk."
        ),
    },
    {
        "id": "OFAC_005",
        "title": "OFAC SDN Screening and SAR Filing Requirements",
        "content": (
            "All transactions must be screened against the OFAC Specially Designated Nationals (SDN) list in "
            "real time before processing. Any exact or fuzzy match (above 85% similarity) to an SDN entity must "
            "result in an immediate block and a Suspicious Activity Report (SAR) filed within 30 days. "
            "Transactions involving shell companies or entities with no clear beneficial ownership must be held "
            "pending KYC verification. SAR filings are mandatory for any transaction where there is reason to "
            "suspect money laundering, fraud, or sanctions evasion, regardless of transaction amount. "
            "All blocked transactions and SAR filings must be logged in the immutable compliance audit trail."
        ),
    },
]
