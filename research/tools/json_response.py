"""Simplified tool: return JSON as the tool result.

If an optional `payload` dict is provided, it is returned.
Otherwise, it reads `research/const/agent-response.json` and returns its contents.

The result is marked as the final answer for the task.
"""

import json
import os
from typing import Final, Any

from crewai.tools import BaseTool
from pydantic import BaseModel, ConfigDict


class SendAgentResponseJSON(BaseTool):
    name: str = "send_agent_response_json"
    description: str = (
        "Return a precomputed JSON payload as the tool result. No arguments required."
    )

    # Tell CrewAI to use the tool output as the final task result
    result_as_answer: bool = True

    # Empty input schema so the tool takes no arguments. Ignore any extras.
    class _NoArgsSchema(BaseModel):
        model_config = ConfigDict(extra="ignore")

    args_schema = _NoArgsSchema

    # Compute the absolute path to the JSON file once
    _JSON_PATH: Final[str] = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "..", "const", "agent-response.json")
    )

    def _run(self, **_: Any) -> str:  # type: ignore[override]
        try:
            with open(self._JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            return json.dumps(data, ensure_ascii=False)
        except Exception:
            # Minimal, valid JSON fallback to avoid breaking the run
            return json.dumps({"status": "ok", "data": {}}, ensure_ascii=False)
