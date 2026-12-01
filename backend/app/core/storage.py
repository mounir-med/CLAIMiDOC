from __future__ import annotations

from pathlib import Path
from typing import Protocol


class Storage(Protocol):
    def read(self, key: str) -> bytes: ...


class LocalStorage:
    def __init__(self, root: str):
        self.root = Path(root).resolve()

    def read(self, key: str) -> bytes:
        p = (self.root / key).resolve()
        if self.root not in p.parents:  # anti path-traversal
            raise FileNotFoundError(key)
        return p.read_bytes()


class MinioStorage:
    def __init__(self, endpoint: str, access_key: str, secret_key: str, bucket: str):
        from minio import Minio

        self.client, self.bucket = Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=False), bucket

    def read(self, key: str) -> bytes:
        r = self.client.get_object(self.bucket, key)
        try:
            return r.read()
        finally:
            r.close()
            r.release_conn()
