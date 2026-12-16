\set ON_ERROR_STOP on

SELECT format('CREATE DATABASE %I', 'cryptocwdatabase')
WHERE NOT EXISTS (
    SELECT 1 FROM pg_database WHERE datname = 'cryptocwdatabase'
)\gexec

\connect cryptocwdatabase

