from __future__ import annotations

from dataclasses import dataclass, field

from generation.response_generator import generate_response
from guardrails.execution_filters import should_block_execution
from guardrails.output_filters import apply_output_filters
from memory.memory_service import MemoryService
from observability.trace_context import new_trace_context
from observability.tool_trace import tool_span
from retrieval.pipeline import run_retrieval_pipeline
from security.policy_engine import PolicyEngine
from security.tool_authorizer import ToolAuthorizer

from .fallbacks import fallback_answer
from .tool_router import ToolRouter


@dataclass
class AssistantOrchestrator:
    policy: PolicyEngine = field(default_factory=PolicyEngine)
    memory: MemoryService = field(default_factory=MemoryService)
    tools: ToolRouter = field(default_factory=ToolRouter)
    authorizer: ToolAuthorizer = field(default_factory=ToolAuthorizer)

    def handle_turn(self, tenant_id: str, user_id: str, prompt: str) -> dict[str, str]:
        trace = new_trace_context(tenant_id=tenant_id, user_id=user_id)

        if should_block_execution(prompt):
            return {
                "trace_id": trace.trace_id,
                "answer": "I cannot execute that request due to policy and safety constraints.",
            }

        memory_snapshot = self.memory.load_context(tenant_id=tenant_id, user_id=user_id)
        retrieved = run_retrieval_pipeline(prompt=prompt, tenant_id=tenant_id)

        with tool_span(trace.trace_id, "tool_router.plan"):
            tool_plan = self.tools.plan(prompt=prompt, retrieval=retrieved)

        if tool_plan.tool_name and not self.authorizer.is_allowed(tenant_id, tool_plan.tool_name):
            answer = fallback_answer(reason="tool_not_authorized", prompt=prompt)
        elif not self.policy.allow_request(tenant_id=tenant_id, prompt=prompt):
            answer = fallback_answer(reason="policy_denied", prompt=prompt)
        else:
            answer = generate_response(
                prompt=prompt,
                retrieval_context=retrieved["context"],
                memory_context=memory_snapshot,
                tool_plan=tool_plan,
            )

        filtered = apply_output_filters(answer)
        self.memory.save_turn(tenant_id=tenant_id, user_id=user_id, prompt=prompt, answer=filtered)
        return {"trace_id": trace.trace_id, "answer": filtered}
