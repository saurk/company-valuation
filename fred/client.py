import os
import requests
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load .env once on import (no error if file missing)
load_dotenv()

class FredClient:
    """Simple client for the FRED API.

    Parameters
    ----------
    api_key : Optional[str]
        FRED API key. If not provided, reads from environment variable FRED_API_KEY.
    base_url : str
        Base URL for the FRED API.
    timeout : int
        Request timeout in seconds.
    """

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.stlouisfed.org/fred", timeout: int = 30):
        self.api_key = api_key or os.getenv("FRED_API_KEY")
        if not self.api_key:
            raise ValueError("FRED API key not provided. Set FRED_API_KEY in .env or environment, or pass api_key.")
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"
        params = params or {}
        params.update({"api_key": self.api_key, "file_type": "json"})
        resp = requests.get(url, params=params, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def get_series(self, series_id: str, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"series_id": series_id}
        if observation_start:
            params["observation_start"] = observation_start
        if observation_end:
            params["observation_end"] = observation_end
        return self._get("series/observations", params)
