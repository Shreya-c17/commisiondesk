# CommissionDesk

**AI-enabled sales compensation management for growing businesses.**

CommissionDesk is a deployed, database-backed application that centralizes sales incentive policies, sales transactions, commission calculations, finance approvals and employee commission statements. It integrates with Claude through a real remote Model Context Protocol (MCP) server, allowing users to create policies and interact with business data using natural language.


## Live demo and submission links

| Resource | Link |
| --- | --- |
| Live application | [CommissionDesk](https://commisiondesk-seven.vercel.app/) |
| Backend API documentation | [Swagger UI](https://commisiondesk-api.onrender.com/docs) |
| Backend health check | [Health endpoint](https://commisiondesk-api.onrender.com/health) |
| Remote MCP endpoint | `https://commisiondesk-api.onrender.com/mcp/` |
| Source code | [GitHub repository](https://github.com/Shreya-c17/commisiondesk) |


**Reviewer access:** Open the live application and select **Explore CommissionDesk**. No website access key is required. The application uses a persistent, shared demo database containing synthetic business records. All visitors can view and edit this workspace, so please use fictional data only.

The remote MCP endpoint requires a separately supplied credential. See [Claude MCP setup](#claude-mcp-setup). Credentials are deliberately not published here.

> The free-tier backend may take a short time to start after inactivity. Open the health endpoint, wait until it reports a connected database, then retry the application if necessary.

## Contents

- [Problem and target customers](#problem-and-target-customers)
- [Product positioning and Volopay fit](#product-positioning-and-volopay-fit)
- [End-to-end workflow](#end-to-end-workflow)
- [MVP features](#mvp-features)
- [Commission calculation logic](#commission-calculation-logic)
- [Claude MCP setup](#claude-mcp-setup)
- [Technical architecture](#technical-architecture)
- [Database and REST API](#database-and-rest-api)
- [Local setup and deployment](#local-setup-and-deployment)
- [Testing and verification](#testing-and-verification)
- [Competitive landscape and economics](#competitive-landscape-and-economics)
- [Roadmap and current limitations](#roadmap-and-current-limitations)

## Problem and target customers

Growing businesses often manage sales compensation using spreadsheets, CRM exports, accounting records and manually maintained incentive policies. As sales teams grow, finance and sales operations must reconcile these sources, calculate variable compensation, investigate discrepancies and prepare monthly payouts.

Key problems:

- Manual spreadsheet calculations become difficult to maintain as rates, thresholds and bonuses change.
- Recorded sales and actual customer collections may differ.
- Unclear commission calculations can lead to employee questions and disputes.
- Policy changes require version control to avoid rewriting previously approved earnings.
- Information is fragmented between sales, finance and downstream payroll systems.
- Repetitive policy configuration and sales-data formatting consume operational time.

CommissionDesk's initial customer hypothesis is a B2B SaaS company, software services business or agency with approximately **5–50 commissioned sales employees**, relatively straightforward incentive policies and a spreadsheet-dependent finance workflow.

| Persona | Need | Product capability |
| --- | --- | --- |
| Finance administrator (primary user) | Accurate, reviewable compensation calculations | Eligibility rules, monthly batches, approvals, exports |
| Sales manager | Incentive policy management and team visibility | Reusable plans, employee assignment, policy simulation |
| Sales operations | Reduce repetitive data preparation | CSV import and Claude-assisted structuring |
| Sales employee | Understand approved earnings | Individual commission statements |
| Founder / CFO | Visibility into variable compensation obligations | Revenue and payout dashboard |

CommissionDesk focuses on variable sales compensation, not base salary, general payroll or employee expense reimbursements.

## Product positioning and Volopay fit

CommissionDesk is an independent sales compensation product with a **proposed strategic fit within Volopay's financial operations ecosystem**.

Volopay currently offers [spend management and financial operations tools](https://www.volopay.com/in/pricing/) including corporate cards, expense reimbursements, accounts payable, vendor payouts and accounting integrations. CommissionDesk addresses an adjacent workflow: determining the variable compensation owed to sales employees and preparing it for authorized downstream processing.

Potential commercial opportunities:

- Cross-sell an additional module to relevant existing finance customers.
- Increase the value of a financial operations platform through compensation visibility.
- Generate additional subscription revenue and potentially improve retention.
- Reuse existing customer relationships and distribution channels, subject to commercial validation.

**No actual Volopay integration, affiliation, payment execution or partnership is implemented.** A future integration must be evaluated against available interfaces, payroll requirements, compliance, permissions and supported payment capabilities. Sales commissions are compensation, not vendor invoices or reimbursements.

## End-to-end workflow

```mermaid
flowchart TD
    A[Define incentive policy] --> B[Review and activate policy]
    B --> C[Assign policy to sales employee]
    C --> D[Add or import sales records]
    D --> E[Determine eligibility from payment status]
    E --> F[Calculate monthly commissions]
    F --> G[Review employee breakdowns]
    G --> H[Approve and freeze payout batch]
    H --> I[Employee commission statements]
    H --> J[CSV export]
    J -. Future integration .-> K[Payroll or supported payment processing]
    L[Claude via remote MCP] --> A
    L --> D
    L --> M[Read data and simulate policies]
```

### Example: monthly commission cycle

A fictional software company assigns Priya an enterprise incentive plan:

- 5% on the first INR 500,000 of eligible sales.
- 8% on incremental sales above INR 500,000.
- INR 15,000 bonus when eligible sales reach INR 1,000,000.
- Only fully paid sales qualify.

Priya records three transactions in December:

| Deal | Recorded amount | Payment status | Eligible amount |
| --- | ---: | --- | ---: |
| Meridian Technologies | ₹3,00,000 | Paid | ₹3,00,000 |
| Apex Systems | ₹4,00,000 | Paid | ₹4,00,000 |
| Horizon Solutions | ₹2,00,000 | Pending | ₹0 |
| **Total** | **₹9,00,000** | | **₹7,00,000** |

The engine calculates ₹25,000 base commission plus ₹16,000 incremental commission, for a total of ₹41,000. Finance reviews the employee's breakdown in a monthly payout batch, approves the batch, and can export the approved compensation data. The employee can view the resulting statement.

This example is illustrative and is independent of the reviewer workspace's changing demo records. No money is transferred by CommissionDesk.

## MVP features

| Screen / module | Implemented functionality |
| --- | --- |
| Welcome | Direct entry to the public demo workspace |
| Overview | Recorded sales, collected revenue, calculated commissions, pending approvals, employee performance and activity |
| Sales Team | Add, edit and deactivate employees; assign plans; inspect employee details and statement links |
| Commission Plans | Fixed-rate and progressive-tier policies, bonuses, eligibility, effective dates, draft activation, versioning and simulation |
| Sales Records | Add/edit deals, search and filter records, update payment status, bulk CSV import and Claude import guidance |
| Commissions & Payouts | Monthly calculations, employee-level breakdowns, approval workflow, locked approved batches and CSV export |
| Employee Statements | Token-linked access to approved commission statements with printable breakdowns |
| Integrations | Claude setup instructions, example prompts and MCP tool descriptions; future payout integration information |

### Data ingestion

Three entry paths are implemented:

1. Manual sales entry for individual records and corrections.
2. Bulk import of properly formatted CSV files.
3. Claude-assisted conversion of supplied sales information into structured records through MCP.

Required CSV headers:

```csv
deal_id,employee_id,customer_name,amount,payment_status,sale_date
DEMO-101,1,Meridian Technologies,300000,paid,2026-12-10
DEMO-102,1,Apex Systems,400000,paid,2026-12-15
DEMO-103,1,Horizon Solutions,200000,pending,2026-12-20
```

Use existing employee IDs, unique deal IDs, ISO dates and valid payment statuses (`paid`, `pending`, `cancelled`). Imports validate employee references and reject duplicate deal IDs; the database transaction prevents partial persistence of a failed batch.

Automatic CRM synchronization and authenticated sales employee submissions are future features, not part of the current MVP.

## Commission calculation logic

The financial engine is implemented in Python using decimal arithmetic. Claude interprets requests but does not perform authoritative financial arithmetic.

For eligible sales S, base rate r1, optional threshold T, incremental rate r2, bonus target B and bonus amount A:

- Fixed policy (no threshold): commission = S × r1, plus any applicable bonus.
- Progressive policy: base = min(S, T) × r1.
- Incremental = max(0, S − T) × r2.
- Bonus = A if the bonus target is configured and reached; otherwise zero.
- Total = base + incremental + bonus, with monetary components rounded to two decimal places.

| Eligible sales | Base | Incremental | Bonus | Total |
| ---: | ---: | ---: | ---: | ---: |
| ₹4,00,000 | ₹20,000 | ₹0 | ₹0 | ₹20,000 |
| ₹5,00,000 | ₹25,000 | ₹0 | ₹0 | ₹25,000 |
| ₹7,00,000 | ₹25,000 | ₹16,000 | ₹0 | ₹41,000 |
| ₹10,00,000 | ₹25,000 | ₹40,000 | ₹15,000 | ₹80,000 |
| ₹12,00,000 | ₹25,000 | ₹56,000 | ₹15,000 | ₹96,000 |

Example policy: 5% base, ₹5 lakh threshold, 8% incremental, ₹15,000 bonus at ₹10 lakh.

### Business controls

- Cancelled sales are excluded, and pending sales qualify only when the plan allows them.
- Draft policies are not used as active rules. Edits to an active policy create a new draft version.
- Monthly calculations use the latest applicable active version of an employee's assigned plan family.
- Inactive employees and employees with no assigned plan are skipped during new calculations.
- Simulations do not create payout obligations or change policy records.
- Approval recalculates the batch using current records and freezes the resulting statement snapshots.
- Approved batches are not recalculated through the normal workflow, preserving historical results.
- Employees are deactivated rather than permanently deleted.

## Claude MCP setup

CommissionDesk exposes a genuine remote MCP server through the official Python MCP SDK using Streamable HTTP.

**Server URL:** `https://commisiondesk-api.onrender.com/mcp/`

1. Open [Claude](https://claude.ai/) and navigate to its connectors/plugin management area.
2. Add a custom web connector and enter the server URL.
3. Set the sign-in method to **API key**, with **Authorization: Bearer** as the header format.
4. Enter the deployment's MCP credential supplied privately by the project owner. Do not use any database password.
5. Add the connector and open a new chat with it enabled.
6. Run a read-only test first, then confirm any requested tool permissions.
7. Refresh the CommissionDesk website after successful write operations.

If the client cannot send a custom authorization header, the backend also supports a secret-scoped connector URL supplied privately by the deployment administrator. Prefer bearer authentication. Secret-scoped URLs can expose credentials through logs or shared links; never publish one in this README, a video, screenshots or source code.

### Available MCP tools

| Tool | Type | Purpose |
| --- | --- | --- |
| `list_commission_plans` | Read | Retrieve existing stored policies |
| `list_employees` | Read | Retrieve employee information and policy assignments |
| `get_commission_summary` | Read | Retrieve aggregated sales and payout information |
| `simulate_commission` | Compute | Evaluate hypothetical eligible sales and policy rules |
| `create_commission_plan` | Write | Save a new commission policy as a draft |
| `update_commission_plan` | Write | Edit a draft or create a draft version of an active plan |
| `import_sales_records` | Write | Persist structured, employee-linked sales records |

There are no MCP tools for approving payouts or transferring funds.

### Demo prompts

**Read actual business data**

> Using the CommissionDesk connector, list existing commission plans and sales employees. Use actual tool results, not invented records.

**Create a persistent draft**

> Using CommissionDesk, create a draft commission plan called New Business Accelerator, effective January 1, 2027. Use 6% on the first INR 500,000, 10% on incremental sales above that amount, and an INR 20,000 bonus at INR 1,200,000. Only fully paid sales qualify. Save the draft and return its ID.

Use a unique plan name when repeating the demo, then refresh the Commission Plans page.

**Simulate commission**

> Use the CommissionDesk simulation tool to calculate commission on INR 700,000 of eligible sales with a 5% base rate, INR 500,000 threshold, 8% incremental rate and INR 15,000 bonus at INR 1,000,000. Explain the returned breakdown.

Expected total: **INR 41,000**.

**Compare policy changes**

> Simulate the same INR 700,000 eligible sales with a 10% incremental rate. Compare the result with the 8% rate. Do not modify any stored plan.

Expected: INR 45,000 versus INR 41,000, a difference of INR 4,000.

### Why MCP instead of an embedded chatbot?

The user interacts with Claude through their own account. Claude interprets natural language, chooses an available tool and submits structured inputs. CommissionDesk validates inputs, executes business rules and returns actual results.

Both REST requests and MCP tool calls use shared backend services and the same persistent database. Claude is not given direct unrestricted database access. **CommissionDesk makes no internal LLM inference API calls.** Hosting, database operations and support still have costs; users remain subject to their Claude plan's limits.

## Technical architecture

```mermaid
flowchart TD
    U[Finance user] --> W[React and Vite frontend on Vercel]
    U --> C[External Claude account]
    W -->|HTTPS REST API| R[FastAPI REST routes]
    C -->|Authenticated MCP over HTTPS| M[Remote MCP server]
    subgraph Render [Python backend on Render]
        R --> S[Shared business services]
        M --> S
        S --> E[Decimal based commission engine]
        S --> O[SQLAlchemy data access]
    end
    O --> P[(Supabase PostgreSQL)]
```

| Layer | Technology |
| --- | --- |
| Frontend | React, JavaScript, CSS, Vite |
| Navigation and visualizations | React Router, Recharts, Lucide icons |
| HTTP requests | Axios |
| Backend | Python, FastAPI, Uvicorn |
| Validation and ORM | Pydantic, SQLAlchemy |
| Database | Supabase-hosted PostgreSQL, psycopg |
| AI connectivity | Official MCP SDK, external Claude client |
| Deployment | Vercel (frontend), Render (backend) |
| Source control | Git and GitHub |
| Testing | pytest and frontend lint/build checks |

### Repository structure

```text
commisiondesk/
├── README.md
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── mcp_server.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── routers/api.py
│   ├── services/
│   │   ├── business.py
│   │   └── commission_engine.py
│   ├── tests/
│   └── README.md
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── App.css
    │   └── api.js
    ├── package.json
    ├── vite.config.js
    ├── vercel.json
    └── README.md
```

## Database and REST API

### Data model

| Table | Responsibility |
| --- | --- |
| `employees` | Identity, role, monthly target, assigned plan, status and statement token |
| `commission_plans` | Policy rates, thresholds, bonuses, eligibility, version, effective date, status |
| `sales_records` | Unique deal ID, employee association, customer, amount, date and payment status |
| `payout_batches` | Unique monthly period, total amount, approval status and timestamp |
| `commission_statements` | Employee-level earnings and policy/deal calculation snapshot |
| `activity_logs` | Action, source (REST/MCP), description and timestamp |

```mermaid
erDiagram
    COMMISSION_PLANS o|--o{ EMPLOYEES : assigned_to
    EMPLOYEES ||--o{ SALES_RECORDS : owns
    EMPLOYEES ||--o{ COMMISSION_STATEMENTS : receives
    PAYOUT_BATCHES ||--o{ COMMISSION_STATEMENTS : contains
    ACTIVITY_LOGS {
        int id
        string action
        string source
        string description
        datetime timestamp
    }
```

Activity logs are independent operational records. Commission statements store the applied policy and sales snapshot as JSON for historical reporting.

### API reference

Interactive documentation: [API docs](https://commisiondesk-api.onrender.com/docs).

| Method | Endpoint | Function |
| --- | --- | --- |
| GET | /health | Application and database health |
| GET | /api/dashboard | Aggregated financial metrics |
| GET, POST | /api/employees | List or create employees |
| GET, PUT, DELETE | /api/employees/{id} | Read, edit or deactivate an employee |
| GET, POST | /api/plans | List or create policies |
| PUT | /api/plans/{id} | Update or create draft version |
| POST | /api/plans/{id}/activate | Activate policy |
| GET, POST | /api/sales | List or create sales records |
| PUT | /api/sales/{id} | Update a sales record |
| POST | /api/sales/import | Bulk sales import |
| POST | /api/commissions/simulate | Hypothetical commission calculation |
| POST | /api/commissions/calculate | Calculate monthly batch |
| GET | /api/payouts | List batches |
| GET | /api/payouts/{id} | Review batch and statements |
| POST | /api/payouts/{id}/approve | Approve and freeze batch |
| GET | /api/payouts/{id}/export | Download approved CSV |
| GET | /api/statements/{token} | Approved employee statements |
| GET | /api/activity | Recent activity |
| MCP | /mcp/ | Authenticated Streamable HTTP tools |

Rates in API requests use decimal fractions (`0.05` means 5%). Monthly periods use `YYYY-MM`.

## Local setup and deployment

### Prerequisites

- Git, Python and Node.js/npm.
- A dedicated PostgreSQL database (Supabase is used in the deployed demo).
- A Claude account with custom connector access for remote MCP verification.

Clone the repository:

```bash
git clone https://github.com/Shreya-c17/commisiondesk.git
cd commisiondesk
```

### Backend

From the repository root, in Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

For macOS/Linux, activate using `source .venv/bin/activate` and copy the example with `cp .env.example .env`. If the virtual environment already exists, activate it instead of recreating it.

Configure `backend/.env` with your own demo database URL and securely generated MCP credential:

```dotenv
DATABASE_URL=postgresql+psycopg://user:password@host:5432/database
MCP_SECRET=replace-with-a-long-random-url-safe-secret
CORS_ORIGINS=http://localhost:5173
```

Never commit this file. Use a disposable demo database, not production or payroll data.

Initialize the synthetic dataset and run the backend:

```bash
python -m seed
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-access-log
```

Open [http://localhost:8000/health](http://localhost:8000/health) and [http://localhost:8000/docs](http://localhost:8000/docs).

### Frontend

Open another terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

The local API defaults to `http://localhost:8000`. To override it, create `frontend/.env.local`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

Open [http://localhost:5173](http://localhost:5173).

### Deployment configuration

| Setting | Render backend | Vercel frontend |
| --- | --- | --- |
| Root directory | backend | frontend |
| Environment / framework | Python | Vite |
| Build command | pip install -r requirements.txt | npm run build |
| Start command | python -m uvicorn main:app --host 0.0.0.0 --port $PORT --no-access-log | Static deployment |
| Output directory | N/A | dist |
| Health check | /health | N/A |

Configure Render's `DATABASE_URL` and `MCP_SECRET` in its private environment settings. Set `CORS_ORIGINS` to the intended frontend origins, such as:

```text
http://localhost:5173,https://commisiondesk-seven.vercel.app
```

In Vercel, set:

```dotenv
VITE_API_BASE_URL=https://commisiondesk-api.onrender.com
```

Do not put database credentials or MCP secrets in Vite environment variables, which are exposed to the client. See [backend documentation](backend/README.md) and [frontend documentation](frontend/README.md) for additional setup notes.

## Testing and verification

### Backend checks

```bash
cd backend
python -m pytest tests -q
```

Run from the activated virtual environment. Existing tests cover the commission engine, business workflows and public-demo behavior. Use a test/demo database when running integration tests.

### Frontend checks

```bash
cd frontend
npm run lint
npm run build
```

### Demonstrated end-to-end behavior

- Backend connected to persistent Supabase PostgreSQL.
- Public frontend and backend deployed on Vercel and Render.
- Live workspace navigation and data retrieval.
- Policy simulation with known arithmetic outcomes.
- Remote Claude MCP connector successfully added.
- Claude retrieved existing employee and plan records.
- Claude created a policy draft that appeared in the live application on refresh.

The above describes demonstrated MVP behavior, not exhaustive production acceptance or security testing.

### Suggested reviewer walkthrough

1. Open Overview and inspect stored sales and payout data.
2. Inspect an employee and their assigned incentive policy.
3. Open Commission Plans and run the 8% versus 10% incremental simulation for INR 700,000.
4. Use the already configured Claude connector to create a uniquely named draft plan; refresh the website to verify persistence.
5. Open Sales Records and inspect paid and pending deals.
6. Review an existing monthly payout batch (choose an unapproved month for a new calculation).
7. View an approved employee statement or download an approved CSV.
8. Explore the Integrations screen.

Because this is a shared demo, records and batch states can change between review sessions. Avoid using a real compensation record or approving an unintended batch.

## Competitive landscape and economics

Commission management is an established product category. CommissionDesk is not positioned as the first commission automation product or the first product with MCP.

| Alternative | Strength | Proposed CommissionDesk opportunity |
| --- | --- | --- |
| Excel / Google Sheets | Familiar, flexible, low switching barrier | Centralized structured records and repeatable approval workflow |
| [QuotaPath](https://www.quotapath.com/) | Mature compensation automation, CRM integrations and Claude MCP plan building | Smaller-team and finance-first focus; proposed lower entry cost |
| [CaptivateIQ](https://www.captivateiq.com/) | Advanced compensation modeling and enterprise integrations | Simpler workflows for less complex compensation structures |
| [Salesforce Spiff](https://www.salesforce.com/in/sales/incentive-compensation-management/pricing/) | Incentive compensation alongside the Salesforce ecosystem | Potential positioning alongside Volopay's financial operations ecosystem |

QuotaPath already offers [Claude MCP-based plan creation](https://www.quotapath.com/blog/mcp-plan-builder/). MCP is an execution approach here, not a unique competitive moat.

The differentiation hypotheses are accessible workspace pricing, a simple transition from spreadsheets, finance-oriented eligibility and approval workflows, and a potential distribution advantage through financial operations partnerships. None has been validated against paying customers yet.

### Proposed subscription model

| Plan | Illustrative monthly workspace price |
| --- | ---: |
| Starter | ₹999 |
| Growth | ₹2,499 |
| Scale | ₹4,999 |

Pricing and packaging are hypotheses, not current billing features. Customer research is required to determine willingness to pay, team limits, support costs and profitability.

At 100 paying workspaces and an assumed average revenue of ₹2,499 per month:

- Illustrative MRR: ₹2,49,900.
- Illustrative annualized recurring revenue: ₹29,98,800.

This is a scenario, not a revenue forecast or profit estimate. Internal LLM inference charges are absent by design, but compute, storage, support, acquisition and compliance remain operating costs.

### First 100 customers

1. Recruit approximately 10 design partners through targeted founder and finance-leader outreach.
2. Validate commission-processing time, error frequency, dispute volume and willingness to pay.
3. Offer guided spreadsheet migration and test conversion of pilots into subscriptions.
4. Expand through referrals, sales operations communities, targeted outbound and bookkeeping/accounting partners.
5. Explore Volopay distribution only if customer overlap, integration feasibility and commercial interest are validated.

### Product success metrics

- Primary: percentage of commission cycles completed accurately and on time, with accuracy established by reviewed/reconciled calculations.
- Time spent processing monthly commissions.
- Calculation discrepancies and employee disputes.
- Activation: workspaces completing their first commission cycle.
- Retention and paid conversion.
- MCP tool success rate and correction rate for AI-created records.
- Gross margin and customer acquisition cost once commercialized.

## Roadmap and current limitations

### P0 — Production readiness

- Authentication, role-based authorization and organization isolation.
- Authenticated employee portal, sales submission and manager verification.
- Tenant-scoped MCP credentials, access controls, rate limits and stronger audit trails.
- Approval segregation and re-confirmation if amounts change during approval.
- Secret management, secure statement access, monitoring and recovery.

### P1 — Workflow automation

- Automated HubSpot, Salesforce and/or Zoho CRM synchronization.
- Accounting integrations for authoritative collection status.
- Partial payments, late collections, adjustment and carry-forward rules.
- Import mapping, previews, correction workflows and conflict detection.

### P2 — Compensation depth

- Multiple tiers, quota attainment, team and split commissions.
- Recurring commissions, refunds, clawbacks, reversals and disputes.
- Effective-date intervals, mid-period changes and historical employee assignments.
- Multi-currency, forecasting and more robust reporting.

### P3 — Financial ecosystem expansion

- Supported payroll, accounting and payment handoffs with reconciliation.
- Evaluate Volopay-compatible workflows and commercial partnerships.
- Expand AI-assisted analysis and anomaly detection while maintaining human control over material financial changes.

**One-year vision:** validate the initial SMB segment with design partners, implement production security and core integrations, and pursue repeatable monthly usage and paid conversion.

**Three-year vision:** a broader compensation operations platform offering sophisticated policies, automated sales and collection reconciliation, payroll interoperability and potential finance-platform distribution. These are strategic goals, not commitments or forecasts.

### Current limitations — important for reviewers

- The website intentionally uses a publicly editable single-business synthetic demo. There is no production authentication or tenant isolation; the REST API exposes employee records and statement tokens to demo visitors.
- MCP uses a shared deployment credential, not per-user authorization. Do not add real employee or customer data.
- Payment status is manually supplied and whole-deal based; payment receipt dates, partial collections, refunds and post-approval adjustments are not modeled.
- Policy selection uses the latest applicable active version by the end of the month; detailed interval-based proration and historical assignment snapshots for unapproved cycles are not implemented.
- Approval recalculates using current data before locking the batch; stronger concurrency and review-confirmation controls are needed for production.
- Approved payout records are calculation snapshots, not confirmations of executed payments.
- Claude import can require human clarification and review; there is no autonomous verification of the truth of submitted sales data.
- No direct CRM, payroll, payment or Volopay integration is implemented.
- A free-tier deployment can experience cold starts and availability limits.
- No real customer data, validated willingness-to-pay study or commercial traction is claimed.

---

**Author:** Shreya C 


