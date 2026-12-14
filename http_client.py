"""A small HTTP client: identifies itself, rate limits, retries with backoff."""
import logging
import time

import requests

from .config import USER_AGENT

log = logging.getLogger("ria.ingestion.http")


class ApiError(RuntimeError):
    pass


class Client:
    def __init__(self, min_interval=0.12, max_retries=5, timeout=25, session=None, sleep=time.sleep):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        self.min_interval, self.max_retries, self.timeout, self.sleep = min_interval, max_retries, timeout, sleep
        self._last = 0.0
        self.calls = 0

    def get_json(self, url, params=None):
        """Return (http_status, parsed_json or None). 404 is a normal outcome (None)."""
        for attempt in range(self.max_retries):
            gap = self.min_interval - (time.monotonic() - self._last)
            if gap > 0:
                self.sleep(gap)
            self._last = time.monotonic()
            self.calls += 1
            try:
                r = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                log.warning("network error on %s (%s), retry %d", url, exc, attempt + 1)
                self.sleep(2 ** attempt)
                continue
            if r.status_code == 404:
                return 404, None
            if r.status_code == 429 or r.status_code >= 500:
                wait = float(r.headers.get("Retry-After", 2 ** attempt))
                log.warning("HTTP %s on %s, waiting %.1fs", r.status_code, url, wait)
                self.sleep(wait)
                continue
            if r.status_code != 200:
                raise ApiError(f"HTTP {r.status_code} for {url}")
            data = r.json()
            # Deezer reports quota problems as HTTP 200 with an error object (code 4).
            if isinstance(data, dict) and isinstance(data.get("error"), dict):
                if data["error"].get("code") == 4:
                    self.sleep(2 ** attempt + 1)
                    continue
                return 404, None
            return 200, data
        raise ApiError(f"gave up after {self.max_retries} attempts: {url}")
