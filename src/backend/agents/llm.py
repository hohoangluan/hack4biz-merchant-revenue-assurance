"""Minimal OpenAI-compatible Chat Completions client."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Literal, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

AiMode = Literal['live', 'cached', 'off']
ENV_PATH = Path(__file__).resolve().parents[3] / '.env'
_CONFIG = {'AGENT_API_URL', 'AGENT_API_KEY', 'AGENT_MODEL', 'FINORA_AI_MODE'}


class LLMError(Exception):
    """Sanitized model transport or response error."""


class LLM(Protocol):
    model: str

    def complete(self, agent: str, messages: list[dict], tools: list[dict], *, timeout: float) -> dict: ...


def _settings(env_file: Path) -> dict[str, str]:
    values = {}
    if env_file.is_file():
        for line in env_file.read_text(encoding='utf-8-sig').splitlines():
            key, sep, value = line.strip().removeprefix('export ').partition('=')
            if sep and key.strip() in _CONFIG:
                values[key.strip()] = value.strip().strip('"\'')
    values.update({key: os.environ[key] for key in _CONFIG if key in os.environ})
    return values


def ai_mode(env_file: Path = ENV_PATH) -> AiMode:
    mode = _settings(env_file).get('FINORA_AI_MODE', 'cached').strip().casefold()
    if mode not in ('live', 'cached', 'off'):
        raise ValueError('FINORA_AI_MODE must be live, cached or off')
    return mode


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class OpenAICompatibleLLM:
    """Read a configured endpoint without exposing credentials in errors."""

    def __init__(self, api_url: str, api_key: str, model: str) -> None:
        parsed = urlsplit(api_url)
        if (parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username is not None
                or parsed.query or parsed.fragment):
            raise ValueError('invalid AGENT_API_URL')
        base = api_url.rstrip('/')
        self._url = base + ('/chat/completions' if base.endswith('/v1') else '/v1/chat/completions')
        self._key = api_key
        self.model = model

    @classmethod
    def from_env(cls, env_file: Path = ENV_PATH) -> OpenAICompatibleLLM | None:
        values = _settings(env_file)
        if not all(values.get(key) for key in ('AGENT_API_URL', 'AGENT_API_KEY', 'AGENT_MODEL')):
            return None
        return cls(values['AGENT_API_URL'], values['AGENT_API_KEY'], values['AGENT_MODEL'])

    def complete(self, agent: str, messages: list[dict], tools: list[dict], *, timeout: float = 60.0) -> dict:
        body = dict(model=self.model, messages=messages, temperature=0.2, response_format={'type': 'json_object'})
        if tools:
            body['tools'] = tools
        deadline = time.monotonic() + min(timeout, 60.0)
        for _attempt in range(2):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            request = Request(self._url, data=json.dumps(body).encode(), method='POST',
                              headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self._key})
            try:
                with build_opener(_NoRedirect()).open(request, timeout=remaining) as response:
                    message = json.loads(response.read())['choices'][0]['message']
                if not isinstance(message, dict):
                    raise TypeError
                return message
            except HTTPError as exc:
                exc.close()
                if exc.code not in (408, 429) and exc.code < 500:
                    raise LLMError('model request rejected') from None
            except (URLError, TimeoutError, ConnectionError):
                continue
            except (ValueError, TypeError, KeyError, IndexError):
                raise LLMError('malformed model response') from None
        raise LLMError('model unavailable or timed out')
