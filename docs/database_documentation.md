# Деректер қорының құжаттамасы

## Кестелер және жазбалар саны

| Кесте | Жазба саны | Мақсаты |
|---|---:|---|
| `branches` | 4 | Филиалдар |
| `currencies` | 3 | Валюталар |
| `account_types` | 3 | Шот түрлері |
| `transaction_types` | 5 | Транзакция түрлері |
| `deposit_types` | 3 | Депозит өнімдері |
| `clients` | 40 | Клиенттер |
| `accounts` | 80 | Шоттар мен баланстар |
| `cards` | 70 | Карталар (тек токен, соңғы 4 сан) |
| `transactions` | 320 | Операциялар журналы |
| `transfers` | 90 | P2P аударымдары |
| `loans` | 25 | Несиелер |
| `loan_payments` | 60 | Несие төлемдері |
| `deposits` | 30 | Депозиттер |
| `fees` | 60 | Комиссиялар |
| `payments` | 100 | Сауда/қызмет төлемдері |

## Кестелердің өрістері және кілттері

### `branches`
- `branch_id` — INTEGER **PK**
- `name` — TEXT NOT NULL
- `city` — TEXT NOT NULL
- `address` — TEXT NOT NULL

### `currencies`
- `currency_id` — INTEGER **PK**
- `code` — TEXT NOT NULL
- `name` — TEXT NOT NULL
- `symbol` — TEXT NOT NULL

### `account_types`
- `account_type_id` — INTEGER **PK**
- `name` — TEXT NOT NULL
- `min_balance` — NUMERIC NOT NULL

### `transaction_types`
- `transaction_type_id` — INTEGER **PK**
- `name` — TEXT NOT NULL
- `direction` — TEXT NOT NULL

### `deposit_types`
- `deposit_type_id` — INTEGER **PK**
- `name` — TEXT NOT NULL
- `annual_rate` — NUMERIC NOT NULL
- `min_months` — INTEGER NOT NULL

### `clients`
- `client_id` — INTEGER **PK**
- `full_name` — TEXT NOT NULL
- `iin` — TEXT NOT NULL
- `phone` — TEXT
- `email` — TEXT
- `registered_at` — TEXT NOT NULL
- `branch_id` — INTEGER NOT NULL
- FK: `branch_id` → `branches.branch_id`

### `accounts`
- `account_id` — INTEGER **PK**
- `client_id` — INTEGER NOT NULL
- `branch_id` — INTEGER NOT NULL
- `account_type_id` — INTEGER NOT NULL
- `currency_id` — INTEGER NOT NULL
- `iban` — TEXT NOT NULL
- `balance` — NUMERIC NOT NULL
- `opened_at` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `currency_id` → `currencies.currency_id`
- FK: `account_type_id` → `account_types.account_type_id`
- FK: `branch_id` → `branches.branch_id`
- FK: `client_id` → `clients.client_id`

### `cards`
- `card_id` — INTEGER **PK**
- `account_id` — INTEGER NOT NULL
- `card_token` — TEXT NOT NULL
- `last4` — TEXT NOT NULL
- `card_type` — TEXT NOT NULL
- `issued_at` — TEXT NOT NULL
- `expires_at` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `account_id` → `accounts.account_id`

### `transactions`
- `transaction_id` — INTEGER **PK**
- `account_id` — INTEGER NOT NULL
- `transaction_type_id` — INTEGER NOT NULL
- `amount` — NUMERIC NOT NULL
- `occurred_at` — TEXT NOT NULL
- `description` — TEXT NOT NULL
- `reference` — TEXT NOT NULL
- FK: `transaction_type_id` → `transaction_types.transaction_type_id`
- FK: `account_id` → `accounts.account_id`

### `transfers`
- `transfer_id` — INTEGER **PK**
- `from_account_id` — INTEGER NOT NULL
- `to_account_id` — INTEGER NOT NULL
- `amount` — NUMERIC NOT NULL
- `currency_id` — INTEGER NOT NULL
- `created_at` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `currency_id` → `currencies.currency_id`
- FK: `to_account_id` → `accounts.account_id`
- FK: `from_account_id` → `accounts.account_id`

### `loans`
- `loan_id` — INTEGER **PK**
- `client_id` — INTEGER NOT NULL
- `branch_id` — INTEGER NOT NULL
- `currency_id` — INTEGER NOT NULL
- `principal` — NUMERIC NOT NULL
- `annual_rate` — NUMERIC NOT NULL
- `start_date` — TEXT NOT NULL
- `due_date` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `currency_id` → `currencies.currency_id`
- FK: `branch_id` → `branches.branch_id`
- FK: `client_id` → `clients.client_id`

### `loan_payments`
- `loan_payment_id` — INTEGER **PK**
- `loan_id` — INTEGER NOT NULL
- `amount` — NUMERIC NOT NULL
- `paid_at` — TEXT NOT NULL
- `payment_method` — TEXT NOT NULL
- FK: `loan_id` → `loans.loan_id`

### `deposits`
- `deposit_id` — INTEGER **PK**
- `client_id` — INTEGER NOT NULL
- `account_id` — INTEGER NOT NULL
- `deposit_type_id` — INTEGER NOT NULL
- `principal` — NUMERIC NOT NULL
- `opened_at` — TEXT NOT NULL
- `maturity_date` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `deposit_type_id` → `deposit_types.deposit_type_id`
- FK: `account_id` → `accounts.account_id`
- FK: `client_id` → `clients.client_id`

### `fees`
- `fee_id` — INTEGER **PK**
- `account_id` — INTEGER NOT NULL
- `fee_name` — TEXT NOT NULL
- `amount` — NUMERIC NOT NULL
- `charged_at` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `account_id` → `accounts.account_id`

### `payments`
- `payment_id` — INTEGER **PK**
- `account_id` — INTEGER NOT NULL
- `payee` — TEXT NOT NULL
- `category` — TEXT NOT NULL
- `amount` — NUMERIC NOT NULL
- `paid_at` — TEXT NOT NULL
- `status` — TEXT NOT NULL
- FK: `account_id` → `accounts.account_id`

## Деректер тұтастығы

- PK, FK, UNIQUE, CHECK шектеулері 01 файлда анықталған.
- 03 файлда индекстер, валютаның сәйкестігін және депозит иесін тексеретін триггерлер бар.
- SQLite foreign_keys әр байланыс үшін қосылуы керек.
- Ақша мәндері SQLite NUMERIC түрінде; нақты банк есебі үшін minor units (тиын/цент) немесе дәл decimal есептеуі қажет.
- `transactions` — операциялар журналы; баланс өзгерісінің автоматты ledger механизмі енгізілмеген.
- `transfers` үшін валюта сәйкестігі тексеріледі, бірақ қаржыны атомарлық есептен шығару/қосу іске асырылмаған.
- `loans.status` — тест деректеріндегі күй; кешігу аналитикасы күнмен бөлек есептеледі.

## Орындау тәртібі

`01_create_tables.sql` → `02_insert_data.sql` → `03_constraints.sql` → `queries/*.sql`.

## ERD

![ERD](erd.png)
