-- Lets signed-in users read the data the Schedule page needs:
--   * every Event (events are public campus listings)
--   * their own EventAttendance rows (the user <-> event many-to-many)
--   * their own ScheduleBlocks (classes); the policy already exists, only the grant was missing

GRANT SELECT ON TABLE "public"."Event" TO "authenticated";
GRANT SELECT ON TABLE "public"."EventAttendance" TO "authenticated";
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE "public"."ScheduleBlocks" TO "authenticated";

DROP POLICY IF EXISTS "Authenticated users can view events" ON "public"."Event";
CREATE POLICY "Authenticated users can view events" ON "public"."Event"
  FOR SELECT
  TO "authenticated"
  USING (true);

DROP POLICY IF EXISTS "Users can view their own event attendance" ON "public"."EventAttendance";
CREATE POLICY "Users can view their own event attendance" ON "public"."EventAttendance"
  FOR SELECT
  TO "authenticated"
  USING ((( SELECT auth.uid() AS uid) = uid));

-- Schedule lookups are always "all blocks for this user".
CREATE INDEX IF NOT EXISTS "ScheduleBlocks_uid_idx" ON "public"."ScheduleBlocks" (uid);
