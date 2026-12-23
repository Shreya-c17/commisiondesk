# CommissionDesk frontend

Run from frontend: npm install (if dependencies are missing), then npm run dev. The API defaults to http://localhost:8000. Copy .env.example to .env.local to override it. Start the existing backend separately and enter the ADMIN_KEY from its private environment when prompted. Never put the admin key or MCP secret in Vite environment variables.

Run npm run build to produce dist. Deploy to Vercel with frontend as root directory, Vite preset, npm run build and dist output. Set VITE_API_BASE_URL to the public HTTPS backend URL. Add your exact Vercel origin to the backend CORS_ORIGINS, alongside local development origins, and redeploy the backend. vercel.json enables SPA route refreshes.

Employee statement links are private bearer-style links. Share only with their intended recipient. The app displays approved statements only. Payout approval records an approved commission liability and does not transfer money.

The demo uses fictional data and shared admin authorization. Claude is connected independently using the private MCP URL from the backend deployment administrator. No AI inference API is called by the frontend.
