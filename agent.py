
import json
import re

from langchain_ollama import ChatOllama
from prompts import SYSTEM_PROMPT, build_user_prompt
from test_case_generator import parse_and_validate, ValidationError


class AgentError(RuntimeError):
    """A safe, user-facing agent failure."""


class TestCaseAgent:
    """Generates and validates test cases using a local Ollama model."""

    def __init__(
        self,
        model: str = "qwen2.5:1.5b",
        base_url: str = "http://localhost:11434"
    ):
        self.model = model

        self.llm = ChatOllama(
            model=model,
            base_url=base_url,
            temperature=0,
            format="json",
            num_predict=2048,
        )

    def extract_json(self, content: str) -> str:
        """Extract a JSON object from the model response."""

        content = content.strip()

        # Remove Markdown code fences if present
        content = re.sub(r"```(?:json)?", "", content)
        content = content.replace("```", "").strip()

        # Find the outermost JSON object
        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1 or end <= start:
            raise AgentError(
                "The model did not return a complete JSON object. "
                "Please try again with a shorter requirement."
            )

        json_text = content[start:end + 1]

        # Check whether JSON is valid
        try:
            json.loads(json_text)
        except json.JSONDecodeError as exc:
            raise AgentError(
                f"The model generated invalid JSON near line "
                f"{exc.lineno}, column {exc.colno}. "
                "Try reducing the number of test cases."
            ) from exc

        return json_text

    def generate(self, requirement: str, max_cases: int = 8) -> dict:
        prompt = build_user_prompt(requirement, max_cases)

        try:
            response = self.llm.invoke([
                ("system", SYSTEM_PROMPT),
                ("human", prompt),
            ])

            content = response.content

            if not isinstance(content, str):
                content = str(content)

            json_content = self.extract_json(content)

            return parse_and_validate(
                json_content,
                max_cases=max_cases
            )

        except AgentError:
            raise

        except ValidationError as exc:
            raise AgentError(
                f"The model returned JSON, but its test-case structure "
                f"was invalid. Details: {exc}"
            ) from exc

        except Exception as exc:
            message = str(exc)

            if "connection" in message.lower() or "connect" in message.lower():
                raise AgentError(
                    "Cannot connect to Ollama. Make sure Ollama is running."
                ) from exc

            if "not found" in message.lower():
                raise AgentError(
                    f"Model '{self.model}' was not found. "
                    f"Run: ollama pull {self.model}"
                ) from exc

            raise AgentError(
                f"Local AI generation failed: {message}"
            ) from exc
