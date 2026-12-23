import os
import secrets
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse
from database import SessionLocal
from models import CommissionPlan, Employee
from schemas import PlanInput, SaleInput, Simulation
from services.business import create_plan, update_plan, rows, import_sales, summary
from services.commission_engine import calculate

mcp = FastMCP("CommissionDesk", stateless_http=True, json_response=True,
              streamable_http_path="/", transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))

@mcp.tool()
def create_commission_plan(plan: PlanInput) -> dict:
    """Create a persistent commission policy draft. Rates are decimal fractions."""
    with SessionLocal() as db:
        return create_plan(db, plan, "mcp")

@mcp.tool()
def list_commission_plans() -> list[dict]:
    with SessionLocal() as db:
        return rows(db, CommissionPlan)

@mcp.tool()
def update_commission_plan(plan_id: int, plan: PlanInput) -> dict:
    """Edit a draft or create a new draft version of an active plan."""
    with SessionLocal() as db:
        return update_plan(db, plan_id, plan, "mcp")

@mcp.tool()
def list_employees() -> list[dict]:
    with SessionLocal() as db:
        return [{k: v for k, v in row.items() if k != "email"} for row in rows(db, Employee)]

@mcp.tool()
def import_sales_records(records: list[SaleInput]) -> dict:
    with SessionLocal() as db:
        return import_sales(db, records, "mcp")

@mcp.tool()
def get_commission_summary() -> dict:
    with SessionLocal() as db:
        return summary(db)

@mcp.tool()
def simulate_commission(simulation: Simulation) -> dict:
    return calculate(simulation.eligible_sales, simulation.plan)

class SecretMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            key = os.getenv("MCP_SECRET", "")
            headers = dict(scope["headers"])
            supplied = headers.get(b"authorization", b"").decode()
            if not key or not secrets.compare_digest(supplied, "Bearer " + key):
                await JSONResponse({"detail": "MCP credential required"}, status_code=401)(scope, receive, send)
                return
        await self.app(scope, receive, send)

mcp_app = mcp.streamable_http_app()

