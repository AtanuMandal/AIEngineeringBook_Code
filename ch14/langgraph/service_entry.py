from __future__ import annotations

import os
from dataclasses import dataclass

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from observability_hooks import configure_observability, request_scope, span


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str = os.getenv("SERVICE_NAME", "chapter14-langgraph-service")
    deployment_stage: str = os.getenv("DEPLOYMENT_STAGE", "dev")
    model_name: str = os.getenv("OPENAI_CHAT_MODEL_NAME", "gpt-4.1-mini")
    require_api_key: bool = os.getenv("REQUIRE_OPENAI_KEY", "false").lower() == "true"


class InvocationRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=4000)
    tenant_id: str = Field(default="local-sandbox", min_length=2, max_length=120)


class AgentRuntime:
    def __init__(self, cfg: ServiceConfig) -> None:
        self.cfg = cfg

    def invoke(self, prompt: str, tenant_id: str) -> dict:
        with span("agent.invoke", tenant_id=tenant_id, model=self.cfg.model_name):
            return {
                "result": (
                    f"[{self.cfg.deployment_stage}] Planned response for tenant '{tenant_id}'. "
                    f"Prompt accepted for model '{self.cfg.model_name}'."
                ),
                "operational_metadata": {
                    "prototype_to_production_note": "Swap stubbed runtime with a real graph while preserving probes and hooks.",
                    "model_name": self.cfg.model_name,
                },
            }


cfg = ServiceConfig()
logger = configure_observability(cfg.service_name)
runtime = AgentRuntime(cfg)
app = FastAPI(title="Chapter 14 Agent Service", version="0.1.0")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "service": cfg.service_name}


@app.get("/readyz")
def readyz() -> dict:
    if cfg.require_api_key and not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY missing")
    return {"status": "ready", "stage": cfg.deployment_stage, "model": cfg.model_name}


@app.post("/invoke")
def invoke(request: InvocationRequest) -> dict:
    with request_scope(logger) as scoped_logger:
        scoped_logger.info("invocation_received tenant_id=%s", request.tenant_id)
        response = runtime.invoke(prompt=request.prompt, tenant_id=request.tenant_id)
        scoped_logger.info("invocation_completed")
        return response


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("service_entry:app", host="0.0.0.0", port=int(os.getenv("PORT", "8080")))

