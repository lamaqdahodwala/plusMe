-- Event ingestion is server-side through the service role, which bypasses RLS.
-- Keep RLS enabled for client access and rely on the existing read policy.
ALTER TABLE "public"."Event" ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Authenticated users can create events" ON "public"."Event";
REVOKE INSERT ON TABLE "public"."Event" FROM "authenticated";
