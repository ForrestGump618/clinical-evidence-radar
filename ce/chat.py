"""只在构建进程内处理配额。每次刷新重新尝试原服务，普通限流不切换。"""
from __future__ import annotations

import os
import re

import requests

_BACKUP_URL = "https://ciyuanweb.cn/v1/chat/completions"
_BACKUP_MODEL = "deepseek-v4.1-flash"
_EXHAUSTED = re.compile(
    r"insufficient[ _-](?:quota|balance|credits?|funds)|(?:quota|credits?|balance)[ _-](?:exhausted|depleted|insufficient)"
    r"|billing_hard_limit_reached|exceeded your current quota|余额不足|额度(?:已)?(?:不足|耗尽|用完)|配额(?:已)?(?:不足|耗尽|用完)",
    re.I,
)


def exhausted(response: requests.Response) -> bool:
    if response.status_code == 402:
        return True
    if response.status_code not in (400, 403, 429):
        return False
    try:
        error = response.json()["error"]
        return any(_EXHAUSTED.search(str(error.get(k, ""))) for k in ("code", "type", "message"))
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


class Chat:
    def __init__(self) -> None:
        self._key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        self._backup = os.getenv("CIYUAN_API_KEY", "").strip()
        base = os.getenv("DEEPSEEK_BASE_URL", "").strip() or "https://api.deepseek.com"
        self._url = base.rstrip("/") + "/chat/completions"
        self.model = os.getenv("DEEPSEEK_MODEL", "").strip() or "deepseek-flash"
        self.provider = "deepseek"
        self.enabled = bool(self._key)

    def complete(self, payload: dict, timeout: tuple[int, int]) -> str:
        if not self.enabled:
            raise RuntimeError("No active quota")
        response = requests.post(
            self._url, json={**payload, "model": self.model, "thinking": {"type": "disabled"}},
            headers={"Authorization": "Bearer " + self._key, "Content-Type": "application/json"},
            timeout=timeout, allow_redirects=False,
        )
        if exhausted(response):
            if self.provider == "deepseek" and self._backup:
                self.provider, self.model = "ciyuan", _BACKUP_MODEL
                self._url, self._key = _BACKUP_URL, self._backup
                print("[AI] primary quota exhausted, using backup Flash for this refresh", flush=True)
                return self.complete(payload, timeout)
            self.enabled = False
        if response.status_code != 200:
            raise RuntimeError(f"Chat HTTP {response.status_code}")
        choice = response.json()["choices"][0]
        content = choice["message"]["content"]
        if choice.get("finish_reason") != "stop" or not isinstance(content, str) or any(
            key and key in content for key in (self._key, self._backup, os.getenv("DEEPSEEK_API_KEY", "").strip())
        ) or re.search(r"sk-[A-Za-z0-9_-]{16,}", content):
            raise ValueError("Unusable model output")
        return content
