

DO $$
BEGIN
    -- username = 'username', password = 'pass123'
    INSERT INTO public.users (id, username, password_hash, status)
    VALUES (
        '3badb464-72f1-4820-adde-671f1760b87c',
        'username', 
        '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
        'default'
        )


    INSERT INTO public.roles (username, role)
    VALUES (
        'username', 
        'admin'
        );

    INSERT INTO public.roles (username, role)
    VALUES (
        'username', 
        'project_leader'
        );



    INSERT INTO public.roles (username, role)
    VALUES (
        'username', 
        'researcher'
        );



END
$$