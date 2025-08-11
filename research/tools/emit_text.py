"""Tool to emit a TextMessage to the CopilotKit UI (no tool result)."""

from typing import Any, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

try:
    from copilotkit.crewai import copilotkit_emit_message
except Exception:  # pragma: no cover - fallback for other adapters
    from copilotkit.langgraph import copilotkit_emit_message  # type: ignore


class _EmitTextArgs(BaseModel):
    text: str = Field(..., description="Assistant message to emit to the UI")
    # CopilotKit injects config; tolerate extra args
    model_config = {
        "extra": "allow",
    }


class SendAssistantText(BaseTool):
    name: str = "send_assistant_text"
    description: str = "Emit a normal assistant chat message to the UI."
    args_schema: Type[BaseModel] = _EmitTextArgs

    # Do NOT mark as result_as_answer; we want a TextMessage not a ResultMessage
    result_as_answer: bool = False

    def _run(self, text: str, **kwargs: Any) -> str:  # type: ignore[override]
        config = kwargs.get("config")
        try:
            if config is not None:
                # Emit a regular assistant bubble
                # Signature: copilotkit_emit_message(config, text)
                import asyncio

                async def _emit():
                    await copilotkit_emit_message(config, text)

                try:
                    asyncio.run(_emit())
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(_emit())
                    loop.close()
        except Exception:
            # Never crash on UI emission problems
            pass
        # Return empty string so no ResultMessage content is shown
        return ""


