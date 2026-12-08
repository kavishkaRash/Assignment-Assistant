import re
import requests
from typing import Optional


class OllamaClient:
    """Client for communicating with the local Ollama API."""

    def __init__(
        self,
        model: str = "qwen3:4b",
        base_url: str = "http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_url = f"{self.base_url}/api/chat"

    def clean_response(self, content: str) -> str:
        """Remove internal thinking content and formatting tags."""

        if not isinstance(content, str):
            return ""

        content = content.strip()

        # Remove complete thinking blocks.
        content = re.sub(
            r"<think>.*?</think>",
            "",
            content,
            flags=re.DOTALL | re.IGNORECASE
        )

        # If a closing thinking tag remains, keep only text after it.
        if "</think>" in content.lower():
            parts = re.split(
                r"</think>",
                content,
                maxsplit=1,
                flags=re.IGNORECASE
            )
            content = parts[-1]

        # Remove any remaining thinking tags.
        content = re.sub(
            r"</?think>",
            "",
            content,
            flags=re.IGNORECASE
        )

        return content.strip()

    def validate_response(self, content: str) -> str:
        """Validate the final generated response."""

        content = self.clean_response(content)

        if not content:
            raise RuntimeError(
                "The AI returned an empty response. Please try again."
            )

        # Reject very short responses that may be incomplete.
        if len(content) < 15:
            raise RuntimeError(
                "The AI response was incomplete. Please try again."
            )

        return content

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1200
    ) -> str:

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=300
            )

            response.raise_for_status()

            result = response.json()

            message = result.get("message", {})
            content = message.get("content", "")

            if not content:
                raise RuntimeError(
                    "Ollama returned no message content."
                )

            return self.validate_response(content)

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Make sure Ollama is running."
            )

        except requests.exceptions.Timeout:
            raise RuntimeError(
                "The AI request timed out. Please try again."
            )

        except requests.exceptions.HTTPError as error:
            raise RuntimeError(
                f"Ollama returned an HTTP error: {error}"
            )

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Ollama API error: {error}"
            )

        except (KeyError, ValueError) as error:
            raise RuntimeError(
                f"Invalid response received from Ollama: {error}"
            )
