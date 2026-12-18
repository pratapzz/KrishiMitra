CREATE SCHEMA krishi_private;
REVOKE ALL ON SCHEMA krishi_private FROM PUBLIC, anon, authenticated;
CREATE TABLE krishi_private.farmers (id text PRIMARY KEY, salt bytea NOT NULL, digest bytea NOT NULL, farm bytea);
CREATE TABLE krishi_private.usage (day date, owner text, feature text, used integer NOT NULL, PRIMARY KEY(day,owner,feature));
REVOKE ALL ON ALL TABLES IN SCHEMA krishi_private FROM PUBLIC, anon, authenticated;
ALTER TABLE krishi_private.farmers ENABLE ROW LEVEL SECURITY;
ALTER TABLE krishi_private.usage ENABLE ROW LEVEL SECURITY;
