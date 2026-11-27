DO $$
DECLARE
    r RECORD;
    max_id BIGINT;
BEGIN
    FOR r IN
        SELECT table_name, column_name
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND is_identity = 'YES'
    LOOP
        EXECUTE format(
            'SELECT MAX(%I) FROM public.%I',
            r.column_name,
            r.table_name
        ) INTO max_id;

        PERFORM setval(
            pg_get_serial_sequence(
                format('public.%I', r.table_name),
                r.column_name
            ),
            COALESCE(max_id, 1),
            max_id IS NOT NULL
        );
    END LOOP;
END $$;
