from typing import Literal
from ollama import chat
from pydantic import BaseModel


class Bug(BaseModel):
    severity: Literal["low", "medium", "high", "critical"]
    summary: str
    steps: list[str]


report = "Checkout button does nothing after applying a coupon. Customers cannot pay."

response = chat(
    model="llama3.2",
    messages=[
        {"role": "system", "content": (
            "You triage software bug reports. "
            "severity: critical if users cannot complete a core task such as paying, "
            "high if a major feature is broken, medium if there is a workaround, low if cosmetic. "
            "summary: one sentence. "
            "steps: 3 to 5 steps to reproduce the bug, not troubleshooting advice."
        )},
        {"role": "user", "content": report},
    ],
    format=Bug.model_json_schema(),
    options={"temperature": 0},
)
print(Bug.model_validate_json(response.message.content))