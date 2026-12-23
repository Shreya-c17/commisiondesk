# CommissionDesk backend

Single-business fictional demo for the Volopay assignment. This is not production-ready financial software. No internal AI inference or payment execution is implemented.

## Run locally

From backend, using the existing virtual environment:

    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m seed
    python -m uvicorn main:app --host 0.0.0.0 --port 8000

Keep the existing DATABASE_URL in .env. Add ADMIN_KEY and MCP_SECRET using separate long random values. Set CORS_ORIGINS to comma-separated frontend origins. Never commit .env. Tables are created automatically. Seed can be rerun and uses fictional December 2026 records.

Open http://localhost:8000/docs for REST routes. Send X-Admin-Key for all admin endpoints. Employee statement token links are private and return approved statements only. Rates use fractions (0.05 = 5%). Month is YYYY-MM. Employee deletion deactivates the record. Active plan edits create new drafts. Monthly calculations select the latest effective active version of the assigned plan family. Approval recalculates using current records and freezes the result.

## MCP

Streamable HTTP endpoint: http://localhost:8000/mcp/ . Send Authorization: Bearer <MCP_SECRET>. Use a remote connector supporting custom bearer authentication. Claude connectors require a publicly reachable HTTPS endpoint; localhost is for local testing. The MCP server uses the official SDK and exposes policy drafts, listing, import, summary and simulation. It has no approval or payment tool.

## Test

    python -m pytest tests -q

## Render

Create a Python web service with root directory backend, build command pip install -r requirements.txt and start command python -m uvicorn main:app --host 0.0.0.0 --port $PORT. Configure DATABASE_URL, ADMIN_KEY, MCP_SECRET and CORS_ORIGINS as secret environment settings. Health check /health. Run python -m seed once in the service shell. Use https://<service>.onrender.com/mcp/ for the remote connector.

The demo uses shared admin and MCP secrets, has no tenant isolation or OAuth authorization server, and does not execute payroll. Review and rotate credentials before sharing any deployment.


For Claude connectors without custom Authorization headers, use the secret-scoped HTTPS URL https://<service>.onrender.com/connect/<MCP_SECRET>/mcp/ . Use a URL-safe random secret and keep the full URL private. Disable access logging with --no-access-log when using this URL, and avoid logging it in reverse proxies.
