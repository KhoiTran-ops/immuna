# GitHub deployment

Native Supabase integration is the only database deployer. Do not add a second db-push workflow against the same production project.

1. Merge this branch into main. Supabase GitHub integration: repository KhoiTran-ops/immuna, Working directory `.`, Deploy to production ON, production branch `main`, Save changes. Keep existing Supabase URL/key in Vercel server environment. Vercel production branch also `main`, root repository directory.
2. The baseline creates missing application tables and adopts compatible existing tables without deleting rows. It validates required columns/types and primary keys first. This is based on db/schema.sql; the live database has NOT been inspected. Before first production deployment, compare its six public tables with the baseline and check existing migration history. If migration history already exists, reconcile it with the CLI and commit the corresponding history files before enabling deployment. Never mark an unverified migration as applied.
3. GitHub Actions tests migrations on an isolated PostgreSQL 17 service. It has no production credentials. Require Database migration checks and Supabase checks before merge where your plan supports them. Existing data preservation is tested for the baseline.
4. Put each future schema change in a new timestamped SQL file under migrations. Do not edit an applied migration or rely on editing db/schema.sql; that file remains a legacy reference. Supabase records applied migration versions automatically.
5. Vercel and Supabase deployment triggers are independent, not an atomic release. Use additive migrations first, deploy code compatible with both schemas, and remove old columns only in a later release.
6. Automatic preview branching may require a paid Supabase plan; production integration and local CI are configured independently. The repository does not enable a paid feature.

No reset, destructive migration or seed of production data is part of this setup. CLI local state and secrets must not be committed. Project configuration intentionally does not override remote Auth/API settings.
