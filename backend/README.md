# CommissionDesk backend

Single-business fictional public demo workspace. REST endpoints allow all visitors to view and edit the shared demo data. Production authentication, role-based authorization and multi-tenant isolation are future improvements. No internal AI inference or payment execution is implemented.

## Run locally

From backend, using the existing virtual environment:

    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m seed
    python -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-access-log

Keep the existing DATABASE_URL in .env. Configure MCP_SECRET privately with a long random value and set CORS_ORIGINS to comma-separated frontend origins. Never commit .env. ADMIN_KEY is no longer used by this public REST demo. Tables are created automatically.

The seed migrates legacy fictional records to meaningful Indian B2B sales data in place, preserves identifiers and employee-plan relationships, and initializes November 2026 and December 2026 payout examples. If December is already approved, a separate October 2026 draft is created for review. Seed can be rerun without duplicating records or overwriting approved payouts. The demo uses only synthetic data.

Open http://localhost:8000/docs for REST routes. Rates use fractions (0.05 = 5%). Month is YYYY-MM. Employee deletion deactivates the record. Active plan edits create new drafts. Monthly calculations select the latest effective active version of the assigned plan family. Approval recalculates using current records and freezes the result. Employee statement routes remain token-scoped, although employee tokens are visible through the shared demo REST API.

## MCP

Streamable HTTP endpoint: http://localhost:8000/mcp/ . Send Authorization: Bearer <MCP_SECRET>. Claude connectors require a publicly reachable HTTPS endpoint. The MCP server uses the official SDK and exposes policy drafts, listing, import, summary and simulation. It has no approval or payment tool.

For Claude connectors without custom Authorization headers, use the secret-scoped HTTPS URL https://<service>.onrender.com/connect/<MCP_SECRET>/mcp/ . Use a URL-safe random secret and share the full URL privately. Disable access logging with --no-access-log when using this URL, and avoid logging it in reverse proxies.

## Test

    python -m pytest tests -q

## Render deployment

Create a Python web service with root directory backend, build command pip install -r requirements.txt and start command python -m uvicorn main:app --host 0.0.0.0 --port $PORT --no-access-log. Configure DATABASE_URL and MCP_SECRET as secret environment settings, and CORS_ORIGINS as the exact allowed frontend origins. Health check /health. Run python -m seed once in the service shell. Share the authorized remote MCP URL privately.

Deploy only a fictional demo database with this public REST API. All visitors can modify records, including payout approvals. Before deploying production data, implement website authentication, role-based authorization and tenant isolation.

See ../frontend/README.md for the live application URL placeholder, reviewer walkthrough and Claude prompts.


