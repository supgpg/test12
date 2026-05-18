import json
import anthropic


MODEL = "claude-opus-4-7"


class BaseAgent:
    def __init__(self, client: anthropic.Anthropic, system_prompt: str):
        self.client = client
        self.system_prompt = system_prompt

    def call_text(self, user_message: str, max_tokens: int = 4096, use_thinking: bool = False) -> str:
        kwargs = {
            "model": MODEL,
            "max_tokens": max_tokens,
            "system": [{
                "type": "text",
                "text": self.system_prompt,
                "cache_control": {"type": "ephemeral"},
            }],
            "messages": [{"role": "user", "content": user_message}],
        }
        if use_thinking:
            kwargs["thinking"] = {"type": "adaptive"}

        response = self.client.messages.create(**kwargs)

        for block in response.content:
            if block.type == "text":
                return block.text
        return ""

    def call_json(self, user_message: str, json_schema: dict, max_tokens: int = 4096) -> dict:
        response = self.client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=[{
                "type": "text",
                "text": self.system_prompt,
                "cache_control": {"type": "ephemeral"},
            }],
            messages=[{"role": "user", "content": user_message}],
            output_config={
                "format": {
                    "type": "json_schema",
                    "json_schema": {
                        "name": "response",
                        "schema": json_schema,
                    },
                }
            },
        )
        for block in response.content:
            if block.type == "text":
                return json.loads(block.text)
        return {}
