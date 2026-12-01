from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def get(
    url: str,
    *,
    timeout: int = 40,
    headers: Optional[dict] = None,
    cache_dir: Optional[Path] = None,
    cache_key: Optional[str] = None,
    binary: bool = False,
) -> bytes | str:
    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        key = cache_key or hashlib.sha1(url.encode()).hexdigest()[:16]
        path = cache_dir / f"{key}.bin"
        if path.exists():
            data = path.read_bytes()
            return data if binary else data.decode("utf-8", "ignore")
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*", **(headers or {})})
    with urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    if cache_dir is not None:
        path.write_bytes(data)
    return data if binary else data.decode("utf-8", "ignore")


def get_json(url: str, **kwargs) -> object:
    raw = get(url, **kwargs)
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "ignore")
    return json.loads(raw)
