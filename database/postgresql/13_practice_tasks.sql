-- BankFlow v4.0
-- PostgreSQL: 10 practical tasks
-- Difficulty: 1-10

-- ==========================================
-- TASK 1. SELECT
-- ==========================================
-- Show all bank branches.
-- Table: branches
-- Display branch_id, name, city, address.


-- ==========================================
-- TASK 2. WHERE, ORDER BY
-- ==========================================
-- Find active accounts with balance > 100000.
-- Table: accounts
-- Sort by balance descending.


-- ==========================================
-- TASK 3. GROUP BY, COUNT, SUM
-- ==========================================
-- Calculate transaction count and total amount
-- for each account.
-- Table: transactions


-- ==========================================
-- TASK 4. INNER JOIN
-- ==========================================
-- Display client name, account IBAN,
-- balance and branch name.
-- Tables: clients, accounts, branches


-- ==========================================
-- TASK 5. CASE, GROUP BY, HAVING
-- ==========================================
-- Classify payments:
-- Small: amount < 10000
-- Medium: amount < 50000
-- Large: amount >= 50000
-- Calculate count and sum for each category.
-- Table: payments


-- ==========================================
-- TASK 6. SUBQUERY
-- ==========================================
-- Find accounts with balance above
-- the average account balance.
-- Display client name and balance.
-- Tables: accounts, clients


-- ==========================================
-- TASK 7. CTE, WINDOW FUNCTIONS
-- ==========================================
-- Rank ATMs by number of operations.
-- Use COUNT, DENSE_RANK and WITH.
-- Tables: atms, atm_operations


-- ==========================================
-- TASK 8. CREATE VIEW
-- ==========================================
-- Create v_practice_client_summary.
-- Display client name, account count
-- and total balance.
-- Include clients without accounts.
-- Group balances by currency.
-- Tables: clients, accounts, currencies


-- ==========================================
-- TASK 9. CREATE FUNCTION
-- ==========================================
-- Create practice_client_account_count.
-- Parameter: client ID.
-- Return the number of accounts
-- belonging to the selected client.
-- Table: accounts


-- ==========================================
-- TASK 10. CREATE TRIGGER
-- ==========================================
-- Create a trigger function that prevents
-- changing the balance of a closed account.
-- Use OLD, NEW, IF and RAISE EXCEPTION.
-- Table: accounts
-- Event: BEFORE UPDATE OF balance
-- Test on a separate database.


