# SmartPatient AI — public interactive demo deployment

This deployment is an **educational demonstration using synthetic patient data only**. It is not a medical device and must not be used for diagnosis, triage, or treatment decisions.

## Architecture

- Frontend: Vercel, project root `Frontend/`, Vite build output `dist/`.
- API: Render web service, repository root as the service root directory.
- Database: Render PostgreSQL (persistent). Do not use the default SQLite file for a public deployment.
- Model: the existing trained bundle at `notebooks/smartpatient_app_bundle.joblib`. The model and 12-hour horizon are unchanged.

## 1. Deploy the API on Render

Create a **PostgreSQL** database in Render first. Then create a **Web Service** connected to this repository and branch.

Use these settings:

| Setting | Value |
|---|---|
| Branch | `deploy/public-demo` (or `main` after merging the PR) |
| Root Directory | leave blank (repository root) |
| Runtime | Python |
| Build Command | `pip install -r backend/requirements.txt` |
| Start Command | `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/api/health` |

Set these environment variables on the Render web service:

```env
MODEL_BUNDLE_PATH=notebooks/smartpatient_app_bundle.joblib
CONFUSION_PATH=notebooks/smartpatient_confusion_matrix.csv
DATABASE_URL=<Render PostgreSQL internal database URL>
CORS_ORIGINS=http://localhost:5173
```

After Vercel creates the frontend URL, update `CORS_ORIGINS` to the exact production frontend origin (for example `https://your-project.vercel.app`). Keep localhost only if you still need local development. Do not include a trailing slash. Render will redeploy after environment changes.

The API uses the repository root as its working directory so that the model bundle and confusion matrix paths above resolve. PostgreSQL URLs in either `postgres://` or `postgresql://` form are normalized to psycopg 3.

## 2. Deploy the frontend on Vercel

Import the same repository and select:

| Setting | Value |
|---|---|
| Branch | `deploy/public-demo` (or `main` after merging the PR) |
| Root Directory | `Frontend` |
| Framework Preset | Vite |
| Build Command | `npm run build` |
| Output Directory | `dist` |

Add this environment variable before deploying:

```env
VITE_API_BASE=https://<your-render-api>.onrender.com
```

Use the actual Render service URL, without a trailing slash. Redeploy the frontend if you change it later.

## 3. Verify

1. Open `https://<your-render-api>.onrender.com/api/health` and confirm the health response.
2. Open the API's `/docs` endpoint and confirm the patients, dashboard, demo and prediction routes are present.
3. Open the Vercel frontend. On an empty database, select **Generate synthetic demo data**.
4. Confirm the dashboard shows fictional `Demo Patient` records.
5. Open a demo patient, add an observation, confirm the score/history refreshes, then delete a demo patient.
6. Confirm the dashboard updates for all visitors (the database is shared).

## Public demo behavior and safeguards

- The demo generator creates fictional names, beds, demographics and synthetic vital/lab trajectories. It does not read the original hospital dataset.
- Public visitors can create patients, add observations and delete records in the shared database. Anyone can therefore change what other visitors see.
- A maximum of 200 shared patients, 50 generated patients per request and 100 observations per patient are enforced. The public seed/reset route rejects `reset=true`; it cannot wipe the shared database.
- There is no visitor login or per-user ownership in this demo. Do not enter real patient names, identifiers, contact details, or clinical records.
- Keep a PostgreSQL backup before changing or clearing demo data. Anyone with public access can delete records.
- Add API rate limiting, moderation, authentication and audit logging before treating this as anything beyond a class/demo project.
- Risk scores are model outputs and not calibrated probabilities. They are not clinical advice.

## Important repository hygiene

A local SQLite database had been committed to the repository. It is removed from this deployment branch and ignored going forward, but deleting a file does **not** erase it from earlier public Git history. If that database ever contained real or identifiable patient information, treat it as exposed: restrict access as appropriate, assess notification obligations, and purge the file from repository history before sharing the repository further. The demo itself must contain synthetic records only.
