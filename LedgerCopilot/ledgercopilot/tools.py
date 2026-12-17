from __future__ import annotations

import json


TOOL_SPECS = [
    {"type": "function", "function": {"name": "get_demo_transactions", "description": "Read synthetic demo transaction summaries. This tool never accesses a real account.", "parameters": {"type": "object", "properties": {"topic": {"type": "string", "description": "A short transaction topic, such as duplicate charge or transfer"}}, "required": ["topic"]}}},
    {"type": "function", "function": {"name": "search_support_policy", "description": "Search approved demo support policy passages and return source IDs.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
]


def dispatch(name: str, arguments: str, policy_index) -> dict:
    try:
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return {"error": "Tool arguments were not valid JSON."}
    if name == "get_demo_transactions":
        topic = str(args.get("topic", "")).lower()
        rows = [
            {"date": "2026-11-28", "merchant": "Cedar Market", "amount": "AED 84.50", "status": "settled", "type": "card purchase"},
            {"date": "2026-11-28", "merchant": "Cedar Market", "amount": "AED 84.50", "status": "pending authorization", "type": "card authorization"},
            {"date": "2026-12-01", "merchant": "Harbour Books", "amount": "AED 52.00", "status": "settled", "type": "card purchase"},
        ]
        filtered = rows if any(term in topic for term in ("duplicate", "cedar", "charge")) else [row for row in rows if any(token in (row["merchant"] + row["type"]).lower() for token in topic.split())]
        return {"source": "synthetic_demo_transactions", "transactions": filtered}
    if name == "search_support_policy":
        query = str(args.get("query", ""))[:500]
        hits = policy_index.search(query, 3)
        return {"passages": [{"source_id": p.id, "title": p.title, "text": p.text, "score": round(score, 3)} for p, score in hits]}
    return {"error": "Tool is not allowlisted."}
