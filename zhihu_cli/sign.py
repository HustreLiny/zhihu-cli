"""Compatibility API for the original question and topic request signatures.

Retains the sign_url API and vectors from the zhihu-plus-plus / zhihu-mcp-server
port. The block cipher and its attribution live in zhihu_cli.signing.
"""

from __future__ import annotations

import hashlib

from .signing import ZSE93, _encrypt_digest


def sign_url(url: str, d_c0: str, body: str | None = None) -> str:
    """Return the ``x-zse-96`` header value for ``url``.

    Args:
        url: Full request URL, including query string if any.
        d_c0: The ``d_c0`` cookie value from the logged-in session.
        body: Raw request body for write requests, ``None`` for GET.

    Returns:
        A header value such as ``2.0_xxxx``.
    """
    path = "/" + "/".join(url.split("//", 1)[1].split("/")[1:])
    parts = [ZSE93, path, d_c0]
    if body is not None:
        parts.append(body)
    digest = hashlib.md5("+".join(parts).encode()).hexdigest()
    return "2.0_" + _encrypt_digest(digest, prefix=b"\xd2\x00")
