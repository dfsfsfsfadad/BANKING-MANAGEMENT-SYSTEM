# Banking Management System

**CASE 06 | PostgreSQL | pgAdmin 4 | SQL**

Учебная реляционная база данных банка. Без сайта, API и бэкенда.

## Показатели
| Показатель | Значение |
|---|---:|
| Таблицы | 30 |
| Синтетические записи | 12 477 |
| Внешние ключи | 39 |
| Дополнительные индексы | 43 |
| Практические SELECT-запросы | 50 |

## Структура проекта
```text
banking-management-system/
├── README.md
├── docs/
│   ├── project_brief.md
│   ├── database_documentation.md
│   ├── erd.png
│   └── final_report.pdf
├── database/
│   ├── 01_create_tables.sql
│   ├── 02_insert_data.sql
│   └── 03_constraints.sql
├── queries/
│   ├── 01_basic_queries.sql
│   ├── 02_filtering.sql
│   ├── 03_aggregation.sql
│   ├── 04_joins.sql
│   ├── 05_case_update_delete.sql
│   └── 06_business_analysis.sql
├── results/
│   ├── query_results/
│   └── analysis_summary.md
└── presentation/
    └── final_presentation.pdf
```

## Установка и запуск
1. Полностью распакуйте ZIP в обычную папку Windows (не открывайте SQL непосредственно внутри архива).
2. Откройте pgAdmin 4, подключитесь к PostgreSQL. Правой кнопкой по Databases → Create → Database. Создайте **новую пустую** базу `banking_sql_demo`. Не используйте старую рабочую базу.
3. Выберите `banking_sql_demo` → Query Tool → Open File (Ctrl+O). Откройте `database/01_create_tables.sql`, выполните весь файл F5.
4. В той же базе откройте и выполните `database/02_insert_data.sql`, затем `database/03_constraints.sql`.
5. Обновите дерево Schemas → public → Tables (правой кнопкой → Refresh). Проверьте число таблиц:
```sql
SELECT COUNT(*) AS table_count
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
```
Ожидается 30 таблиц. 50 — число задач, а не таблиц.
6. Откройте любой файл из `queries/`, выделите один SELECT и нажмите F5. Скрипты создания и заполнения выполняйте один раз в пустой базе. Практические задачи можно повторять.

## Разделы задач
| Файл | Задач |
|---|---:|
| 01_basic_queries.sql | 8 |
| 02_filtering.sql | 8 |
| 03_aggregation.sql | 8 |
| 04_joins.sql | 8 |
| 05_case_update_delete.sql | 8 |
| 06_business_analysis.sql | 10 |

Имя пятого файла соответствует образцу структуры, но по требованию все 50 практических задач являются SELECT-запросами. UPDATE и DELETE не используются. Разбор каждого запроса — в SQL-комментариях и [документации](docs/database_documentation.md).

## Материалы
- [Описание проекта](docs/project_brief.md)
- [Описание таблиц и подготовка к защите](docs/database_documentation.md)
- [Отчёт](docs/final_report.pdf)
- [Результаты](results/analysis_summary.md)
- [Презентация](presentation/final_presentation.pdf)

![ERD](docs/erd.png)

## Проверка и ограничения
Самостоятельная учебная версия с 30 таблицами BankFlow и синтетическими данными, без старого веб-приложения. SQL-скрипты подготовлены для PostgreSQL; схема, внешние ключи и 50 запросов проверены на совместимой SQLite-схеме с адаптацией ILIKE и DATE_TRUNC. CSV — предварительные результаты, не экспорт pgAdmin. PostgreSQL необходимо проверить локально. Синтетические остатки не сверены с движением средств и не являются реальными банковскими показателями.
