from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
import main
import seed as seed_module
import mcp_server
from database import get_db

def test_public_demo_workflow(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + str(tmp_path / "demo.db"))
    sessions = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(seed_module, "engine", engine)
    monkeypatch.setattr(seed_module, "SessionLocal", sessions)
    monkeypatch.setattr(mcp_server, "SessionLocal", sessions)
    monkeypatch.setenv("MCP_SECRET", "test-mcp-only")
    def db_override():
        with sessions() as db:
            yield db
    main.app.dependency_overrides[get_db] = db_override
    try:
        seed_module.seed()
        seed_module.seed()
        with TestClient(main.app) as client:
            def call(method, path, data=None, expected=200):
                response = client.request(method, path, json=data)
                assert response.status_code == expected, (path, response.status_code)
                return response.json()
            assert call("GET", "/api/dashboard")["employees"] == 5
            assert len(call("GET", "/api/sales")) == 25
            assert len(call("GET", "/api/plans")) == 2
            assert len(call("GET", "/api/payouts")) == 2
            assert len(call("GET", "/api/activity")) >= 3
            plan = {"name": "Workflow Growth", "base_rate": "0.05", "threshold": "500000",
                    "additional_rate": "0.08", "bonus_target": "1000000", "bonus_amount": "15000",
                    "payment_required": True, "effective_date": "2026-01-01"}
            created = call("POST", "/api/plans", plan, 201)
            call("PUT", "/api/plans/" + str(created["id"]), plan)
            call("POST", "/api/plans/" + str(created["id"]) + "/activate")
            employee_data = {"name": "Workflow Employee", "email": "workflow@example.com",
                             "role": "Sales", "monthly_target": "1000000",
                             "assigned_plan_id": created["id"], "active": True}
            employee = call("POST", "/api/employees", employee_data, 201)
            employee_data["role"] = "Sales Executive"
            call("PUT", "/api/employees/" + str(employee["id"]), employee_data)
            sale = {"deal_id": "WORKFLOW-1", "employee_id": employee["id"], "customer_name": "Fictional Buyer",
                    "amount": "600000", "payment_status": "paid", "sale_date": "2026-10-01"}
            record = call("POST", "/api/sales", sale, 201)
            sale["amount"] = "700000"
            call("PUT", "/api/sales/" + str(record["id"]), sale)
            pending = {**sale, "deal_id": "WORKFLOW-2", "amount": "100000", "payment_status": "pending"}
            assert call("POST", "/api/sales/import", [pending])["imported"] == 1
            simulated = call("POST", "/api/commissions/simulate", {"plan": plan, "eligible_sales": "700000"})
            assert float(simulated["total_commission"]) == 41000
            batch = call("POST", "/api/commissions/calculate", {"month": "2026-10"})
            assert float(batch["total_amount"]) == 41000
            batch_url = "/api/payouts/" + str(batch["id"])
            call("GET", batch_url)
            assert call("POST", batch_url + "/approve")["status"] == "approved"
            exported = client.get(batch_url + "/export")
            assert exported.status_code == 200 and "41000" in exported.text
            statement = client.get("/api/statements/" + employee["statement_token"])
            assert statement.status_code == 200 and len(statement.json()["statements"]) == 1
            assert client.post("/mcp/", json={}).status_code == 401
            headers = {"Authorization": "Bearer test-mcp-only", "Accept": "application/json, text/event-stream"}
            response = client.post("/mcp/", headers=headers, json={
                "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": "create_commission_plan", "arguments": {"plan": {**plan, "name": "MCP Workflow"}}},
            })
            assert response.status_code == 200 and not response.json()["result"].get("isError", True)
            assert any(p["name"] == "MCP Workflow" for p in call("GET", "/api/plans"))
    finally:
        main.app.dependency_overrides.pop(get_db, None)
        engine.dispose()

