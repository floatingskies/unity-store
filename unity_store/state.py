"""Persistent history and preferences for Unity Store."""

import json
import os
import tempfile
from datetime import datetime
from typing import Any, Dict, List


def config_dir() -> str:
    override = os.environ.get("UNITY_STORE_CONFIG_DIR")
    if override:
        return override
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config"
    )
    return os.path.join(base, "unity-store")


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class StateStore:
    """Small JSON file with action history and preferences."""

    def __init__(self, path: str = None):
        self.path = path or os.path.join(config_dir(), "state.json")
        self.data: Dict[str, Any] = {"history": [], "preferences": {}}
        self.load()

    def _defaults(self) -> Dict[str, Any]:
        return {"history": [], "preferences": {}}

    def load(self) -> None:
        data = self._defaults()
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (OSError, ValueError):
            raw = None
        if isinstance(raw, dict):
            history = raw.get("history")
            if isinstance(history, list):
                data["history"] = [item for item in history if isinstance(item, dict)]
            prefs = raw.get("preferences")
            if isinstance(prefs, dict):
                data["preferences"] = prefs
        self.data = data

    def save(self) -> None:
        folder = os.path.dirname(self.path)
        try:
            os.makedirs(folder, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(
                prefix="state-", suffix=".json", dir=folder
            )
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2, ensure_ascii=False)
            os.replace(tmp_path, self.path)
        except OSError:
            # A read-only home must not stop the store from working.
            pass

    def add_history(
        self,
        action: str,
        name: str,
        source: str = "",
        status: str = "ok",
        detail: str = "",
    ) -> Dict[str, Any]:
        entry = {
            "time": _now(),
            "action": action,
            "name": name,
            "source": source,
            "status": status,
            "detail": detail[:400],
        }
        history = self.data.setdefault("history", [])
        history.insert(0, entry)
        del history[100:]
        self.save()
        return entry

    def history(self) -> List[Dict[str, Any]]:
        return list(self.data.get("history", []))

    def get_preference(self, key: str, default: Any = None) -> Any:
        return self.data.get("preferences", {}).get(key, default)

    def set_preference(self, key: str, value: Any) -> None:
        self.data.setdefault("preferences", {})[key] = value
        self.save()

    @property
    def recommendations_enabled(self) -> bool:
        return bool(self.get_preference("recommendations", False))

    def set_recommendations_enabled(self, enabled: bool) -> None:
        self.set_preference("recommendations", bool(enabled))
