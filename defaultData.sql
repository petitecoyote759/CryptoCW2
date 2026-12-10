

DO $$
BEGIN
    IF to_regclass('public.users') IS NOT NULL THEN
        INSERT INTO public.users (username, password_hash, status, entry_hash)
        VALUES (
            'username', 
            '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
            'default',
            ''
            )
            ON CONFLICT (name) DO NOTHING;
    END IF;



    IF to_regclass('public.roles') IS NOT NULL THEN
        INSERT INTO public.roles (username, role, entry_hash)
        VALUES (
            'username', 
            'project_leader'
            ''
            );
    END IF;



    IF to_regclass('public.roles') IS NOT NULL THEN
        INSERT INTO public.roles (username, role, entry_hash)
        VALUES (
            'username', 
            'researcher'
            ''
            );
    END IF;





    IF to_regclass('public.projects') IS NOT NULL THEN
        INSERT INTO public.projecs (id, name, entry_hash)
        VALUES (
            '35d37b30-4dbf-4343-8551-15f89172cd2a', 
            'testing'
            ''
            )
            ON CONFLICT (name) DO NOTHING;
    END IF;


END
$$