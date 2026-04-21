import requests
from typing import Any, Dict

DEFAULT_TIMEOUT = 10.0


def check_health(base_url: str) -> bool:
    """Call the backend health endpoint and assert the service is ready."""

    response = requests.get(f"{base_url}/health", timeout=DEFAULT_TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    return payload.get("status") == "ok"


def calculate(base_url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Send the calculation payload to the backend."""

    response = requests.post(
        f"{base_url}/calculate",
        json=payload,
        timeout=DEFAULT_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def submit_lead(base_url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Post lead capture data to the backend."""

    response = requests.post(
        f"{base_url}/leads",
        json=payload,
        timeout=DEFAULT_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()
