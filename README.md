# Immuna

Immuna evaluates agent tool calls against a user mandate and records the resulting decisions. This release contains the defensive FastAPI service and a Streamlit dashboard for existing reports and merchant risk.

## Deploy

Apply [the database schema](db/schema.sql) in the target Supabase project. Import [the Blueprint](render.yaml) into the intended Render workspace. Keep the following values in Render's environment settings.

| Variable | Service | Purpose |
| --- | --- | --- |
| `SUPABASE_URL` | Both | Supabase project URL |
| `SUPABASE_KEY` | Both | Server-side Supabase service role key |
| `DEMO_ACCOUNTS` | Dashboard | Comma-separated usernames and passwords separated by a colon |
| `IMMUNA_API_KEYS` | API | Comma-separated keys accepted in the `X-Immuna-Key` header |

Check the API at `/v1/health` and the dashboard at `/_stcore/health`. The report displays data already recorded in Supabase. A new project starts with an empty report.
