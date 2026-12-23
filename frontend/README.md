# CommissionDesk frontend

CommissionDesk is a live, editable fictional sales compensation workspace. It is a single shared public demo: all visitors can view and edit the same synthetic records. Production authentication, authorization and multi-tenant isolation are future improvements.

## Explore the demo

- **Live application URL:** <LIVE_APPLICATION_URL>
- **Remote Claude MCP connector URL:** Provided privately by the project owner.

Open the application and select Explore CommissionDesk. No website sign-in is required.

### Suggested walkthrough

1. Open Overview to inspect the actual seeded sales and commission data.
2. Open Sales Team and create or edit an employee. Assign an existing commission plan.
3. Open Commission Plans and select Create plan. Enter a name, effective date, base rate, optional progressive threshold and incremental rate, optional bonus, and payment eligibility. Save the draft.
4. Select Edit & simulate, modify a policy and enter hypothetical eligible sales. Run simulation to compare outcomes using the backend. Save and activate the draft. Editing an active plan creates a new draft version.
5. Open Sales Records to add or edit a deal, update its payment status, or import CSV records.
6. Open Commissions & Payouts to review November 2026 approved payouts, calculate December 2026 commissions (or the October draft if December is already approved), review the employee breakdown, approve a draft, and download the CSV. Approval freezes the record; no funds are transferred.
7. Open employee statements from the payout review or employee details.
8. Open Integrations for Claude connector instructions.

### Claude connector

In Claude, open Connectors, add a custom connector and enter the privately supplied remote MCP URL. Connect and test available tools. Refresh CommissionDesk after creating or editing records using Claude. MCP authorization uses the separate backend MCP_SECRET. No internal inference API is used.

Example prompts:

- Create a draft commission plan with 5% on the first INR 500000, 8% on incremental sales above that threshold, and a bonus of INR 15000 at INR 1000000. Only fully paid sales qualify. Use create_commission_plan.
- List commission plans and update a selected draft to use a 10% incremental rate using update_commission_plan.
- Structure fictional monthly sales into valid employee-linked records and import confirmed records using import_sales_records.
- Use get_commission_summary to summarize sales and payouts.
- Use simulate_commission to compare 8% and 10% incremental rates on INR 700000 eligible sales.

## Local development and deployment

Run from frontend: npm install if dependencies are missing, then npm run dev. The API defaults to http://localhost:8000. Copy .env.example to .env.local to override the API origin. Start the existing backend separately.

Run npm run build to produce dist. Deploy to Vercel with frontend as root directory, Vite preset, npm run build and dist output. Set VITE_API_BASE_URL to the public HTTPS backend URL. Add the exact Vercel origin to backend CORS_ORIGINS alongside local development origins, then redeploy the backend. vercel.json enables SPA route refreshes.

Never put DATABASE_URL or MCP_SECRET in Vite variables, source code, public documentation or GitHub. The public demo must contain fictional data only. Employee statement links are token-scoped, but the shared REST API allows all visitors to access demo employee records.


