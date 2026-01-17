"""Utilities for file hashing and deduplication."""

import hashlib
from pathlib import Path


def chunk_reader(fobj: any, chunk_size: int = 1024 * 1024) -> any:  # type: ignore[name-defined]
    """Generator that reads a file in chunks of bytes.

    Args:
        fobj: File object to read from.
        chunk_size: Size of each chunk in bytes. Default 1MB.

    Yields:
        Chunks of bytes from the file.
    """
    while True:
        chunk = fobj.read(chunk_size)
        if not chunk:
            return
        yield chunk


def get_file_hash(
    file_path: str | Path,
    hash_algo: any = hashlib.sha256,  # type: ignore[name-defined]
) -> str:
    """Compute the full hash of a file.

    Args:
        file_path: Path to the file.
        hash_algo: Hash algorithm to use. Default SHA256.

    Returns:
        Hex digest of the file hash.

    Raises:
        OSError: If the file cannot be read.
    """
    hashobj = hash_algo()
    with open(file_path, "rb") as f:
        for chunk in chunk_reader(f):
            hashobj.update(chunk)
    return hashobj.hexdigest()


def get_file_size(file_path: str | Path) -> int:
    """Get the size of a file in bytes.

    Args:
        file_path: Path to the file.

    Returns:
        File size in bytes.

    Raises:
        OSError: If the file cannot be accessed.
    """
    return Path(file_path).stat().st_size
