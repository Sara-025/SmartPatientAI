# Public demo deployment

This repository now includes a single-container deployment: Vite builds the React app, and FastAPI serves both the API and the built frontend. The public demo seeder creates fictional patient trajectories in the configured database; it no longer reads the research CSV.

## Deploy on Render

1. Sign in to [Render](https://dashboard.render.com/).
2. Choose **New → Blueprint**.
3. Connect the GitHub repository `Sara-025/SmartPatientAI` and select the `main` branch.
4. Render detects `render.yaml`. Review the two resources:
   - `smartpatient-ai-demo`: Docker web service.
   - `smartpatient-demo-db`: PostgreSQL database.
5. Apply the Blueprint and wait for the first deployment to finish.
6. Open the web service's public `onrender.com` URL. The dashboard is served from the same origin as the API.

The deployment uses the Render-provided `DATABASE_URL`; do not copy your local SQLite database or add real patient records. The Docker image intentionally excludes the research CSV, local database, notebook files, and local dependency folders.

## Free-tier limitations

Render's free web service can sleep after 15 minutes without traffic and may take about a minute to wake. Free Render Postgres currently expires 30 days after creation. That means the shared demo records are persisted between normal app restarts during that period, but the database must be upgraded or migrated before expiry to retain them longer. See [Render's deployment guide](https://render.com/docs/your-first-deploy) and [free instance limitations](https://render.com/docs/free).

## Demo safety

- Seeded records are synthetic and generated at runtime.
- Visitors can add demo patients, add observations, and delete demo patients. These changes affect the shared demo database.
- Do not enter names, identifiers, measurements, or any other information about real people.
- The model is an academic decision-support prototype, not a medical device. Never use its output for clinical decisions.

## Local Docker smoke test

From the repository root:

```bash
docker build -t smartpatient-ai-demo .
docker run --rm -p 8000:8000 -e DATABASE_URL=sqlite:////tmp/smartpatient-demo.db smartpatient-ai-demo
```

Then open `http://localhost:8000` and check `http://localhost:8000/api/health`.
