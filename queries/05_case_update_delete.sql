-- CASE: Несие күйін түсіндіру
SELECT loan_id,due_date,status,CASE WHEN status='CLOSED' THEN 'Closed' WHEN due_date<'2026-11-18' THEN 'Past due date' ELSE 'Within term' END AS due_category FROM loans ORDER BY loan_id;
-- UPDATE: қауіпсіз мысал (SAVEPOINT арқылы өзгеріс кері қайтарылады)
BEGIN;
SAVEPOINT demo_update;
UPDATE cards SET status='BLOCKED' WHERE card_id=1;
SELECT card_id,status FROM cards WHERE card_id=1;
ROLLBACK TO demo_update;
RELEASE demo_update;
COMMIT;
-- DELETE: тек демонстрациялық уақытша кесте
CREATE TEMP TABLE IF NOT EXISTS demo_cleanup (id INTEGER PRIMARY KEY,note TEXT);
INSERT INTO demo_cleanup(note) VALUES ('temporary row');
DELETE FROM demo_cleanup WHERE note='temporary row';
SELECT COUNT(*) AS remaining_demo_rows FROM demo_cleanup;
