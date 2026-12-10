-- Signed-in users may ingest events with their own session.
GRANT INSERT ON TABLE "public"."Event" TO "authenticated";

DROP POLICY IF EXISTS "Authenticated users can create events" ON "public"."Event";
CREATE POLICY "Authenticated users can create events" ON "public"."Event"
  FOR INSERT
  TO "authenticated"
  WITH CHECK (true);
