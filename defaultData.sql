

DO $$
DECLARE 
    ultimate_user_id UUID;
    researcher_user_id UUID;
    project_leader_user_id UUID;
    admin_user_id UUID;
BEGIN


    -- username = 'username', password = 'pass123'
    INSERT INTO public.users (username, password_hash, status)
    VALUES (
        'username', 
        '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
        'default'
        )
    RETURNING id INTO ultimate_user_id;

    INSERT INTO public.users (username, password_hash, status)
    VALUES ('researcher', 
        '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
        'default')
    RETURNING id INTO researcher_user_id;

    INSERT INTO public.users (username, password_hash, status)
    VALUES ('project_leader', 
        '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
        'default')
    RETURNING id INTO project_leader_user_id;

    INSERT INTO public.users (username, password_hash, status)
    VALUES ('admin', 
        '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
        'default')
    RETURNING id INTO admin_user_id;





    INSERT INTO public.roles (user_id, role)
    VALUES 
        (ultimate_user_id, 'admin'),
        (ultimate_user_id, 'project_leader'),
        (ultimate_user_id, 'researcher'),

        (admin_user_id, 'admin'),
        (project_leader_user_id, 'project_leader'),
        (researcher_user_id, 'researcher');

END
$$