-- Restore full backend access for the service role used by server-side code.
-- The original remote-schema dump revoked table privileges from service_role,
-- so grant it CRUD on every existing and future table in the public schema.
GRANT USAGE ON SCHEMA "public" TO "service_role";

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA "public" TO "service_role";
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA "public" TO "service_role";

ALTER DEFAULT PRIVILEGES FOR ROLE "postgres" IN SCHEMA "public"
  GRANT ALL PRIVILEGES ON TABLES TO "service_role";

ALTER DEFAULT PRIVILEGES FOR ROLE "postgres" IN SCHEMA "public"
  GRANT ALL PRIVILEGES ON SEQUENCES TO "service_role";
