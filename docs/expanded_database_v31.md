# Расширенная база данных BankFlow v3.1

Проект использует **одну PostgreSQL-базу `banking_db`** с логически связанными таблицами. Это правильнее, чем создавать несколько отдельных баз для счетов, клиентов и платежей: внешние ключи гарантируют целостность данных.

## Установка на существующий проект

В pgAdmin откройте базу `banking_db` и через Query Tool выполните **целыми файлами**:

1. `database/postgresql/07_expanded_schema.sql` — создаёт 12 новых таблиц и индексы.
2. `database/postgresql/08_expanded_demo_data.sql` — добавляет вымышленные тестовые записи.

**Не запускайте повторно файлы 01-06 на уже заполненной БД.** Существующие записи в 07/08 не удаляются. У файлов 07/08 есть собственные транзакции (BEGIN/COMMIT) — не разбивайте их по символу точки с запятой в самодельном SQL-загрузчике.

## Новые таблицы

| Таблица | Назначение |
|---|---|
| employees | Сотрудники и филиалы |
| atms | Банкоматы и их состояние |
| atm_operations | История операций банкоматов (учебная) |
| transfer_beneficiaries | Сохранённые получатели |
| standing_orders | Регулярные платежные поручения |
| loan_applications | Заявки на кредит |
| loan_installments | Плановые платежи по кредитам |
| card_limits | Лимиты карт |
| customer_notifications | Уведомления клиентов |
| support_tickets | Обращения в поддержку |
| support_ticket_messages | Сообщения внутри обращений |
| exchange_rate_history | История учебных курсов обмена |

Таблицы ссылаются на существующие `clients`, `accounts`, `branches`, `cards`, `currencies` и `loans` через FOREIGN KEY. Используются UNIQUE/CHECK, индексы и NUMERIC для денежных значений.

### Проверка в pgAdmin

```sql
SELECT count(*) AS tables_total
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type='BASE TABLE';

SELECT 'employees' AS entity, count(*) FROM employees
UNION ALL SELECT 'atms', count(*) FROM atms
UNION ALL SELECT 'loan_applications', count(*) FROM loan_applications
UNION ALL SELECT 'customer_notifications', count(*) FROM customer_notifications
UNION ALL SELECT 'support_tickets', count(*) FROM support_tickets;
```

До дополнения было 18 таблиц; после установки 07 ожидается **30 таблиц** (если другие расширения не добавлялись). Количество тестовых строк зависит от существующих записей.

### Важные ограничения

- Данные для демонстрации вымышленные. Курсы валют из тестовых файлов **не являются рыночными**.
- Новые сущности доступны через SQL/pgAdmin. Отдельных веб-страниц и CRUD API для них эта миграция пока не создаёт.
- Это учебная модель, не настоящая банковская АБС: регулярные платежи не списывают деньги автоматически; `loan_installments` — примерный график, а не обязательство для реальных кредитов.
- Для выполнения банковских транзакций в реальном мире необходимы корректный двусторонний бухгалтерский ledger, согласованные списания, блокировки, аудит, шифрование и безопасные проверки доступа.
