# BankFlow v4.0 - Database ER Diagram

```mermaid
erDiagram
    account_types
    accounts
    atm_operations
    atms
    audit_logs
    branches
    card_limits
    cards
    clients
    currencies
    customer_notifications
    deposit_types
    deposits
    employees
    exchange_rate_history
    fees
    loan_applications
    loan_installments
    loan_payments
    loans
    login_history
    payments
    staff_users
    standing_orders
    support_ticket_messages
    support_tickets
    transaction_types
    transactions
    transfer_beneficiaries
    transfers
    account_types ||--o{ accounts : "account_type_id"
    branches ||--o{ accounts : "branch_id"
    clients ||--o{ accounts : "client_id"
    currencies ||--o{ accounts : "currency_id"
    accounts ||--o{ atm_operations : "account_id"
    atms ||--o{ atm_operations : "atm_id"
    branches ||--o{ atms : "branch_id"
    cards ||--o{ card_limits : "card_id"
    accounts ||--o{ cards : "account_id"
    branches ||--o{ clients : "branch_id"
    clients ||--o{ customer_notifications : "client_id"
    accounts ||--o{ deposits : "account_id"
    clients ||--o{ deposits : "client_id"
    deposit_types ||--o{ deposits : "deposit_type_id"
    branches ||--o{ employees : "branch_id"
    currencies ||--o{ exchange_rate_history : "base_currency_id"
    currencies ||--o{ exchange_rate_history : "quote_currency_id"
    accounts ||--o{ fees : "account_id"
    branches ||--o{ loan_applications : "branch_id"
    clients ||--o{ loan_applications : "client_id"
    currencies ||--o{ loan_applications : "currency_id"
    employees ||--o{ loan_applications : "reviewed_by"
    loans ||--o{ loan_installments : "loan_id"
    loans ||--o{ loan_payments : "loan_id"
    branches ||--o{ loans : "branch_id"
    clients ||--o{ loans : "client_id"
    currencies ||--o{ loans : "currency_id"
    accounts ||--o{ payments : "account_id"
    transfer_beneficiaries ||--o{ standing_orders : "beneficiary_id"
    accounts ||--o{ standing_orders : "from_account_id"
    support_tickets ||--o{ support_ticket_messages : "ticket_id"
    employees ||--o{ support_tickets : "assigned_employee_id"
    clients ||--o{ support_tickets : "client_id"
    accounts ||--o{ transactions : "account_id"
    transaction_types ||--o{ transactions : "transaction_type_id"
    clients ||--o{ transfer_beneficiaries : "client_id"
    currencies ||--o{ transfers : "currency_id"
    accounts ||--o{ transfers : "from_account_id"
    accounts ||--o{ transfers : "to_account_id"
```