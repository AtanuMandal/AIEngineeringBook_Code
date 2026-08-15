from __future__ import annotations


def route_providers(policy: dict) -> list[str]:
    providers = policy.get("search", {}).get("providers", ["web_stub"])
    if not isinstance(providers, list) or not providers:
        return ["web_stub"]
    return [str(p) for p in providers]
