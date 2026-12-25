"""Deprecated: Authentication schemes for A2A protocol agents.

This module is deprecated. Import from aurocrew.a2a.auth instead:
- aurocrew.a2a.auth.ClientAuthScheme (replaces AuthScheme)
- aurocrew.a2a.auth.BearerTokenAuth
- aurocrew.a2a.auth.HTTPBasicAuth
- aurocrew.a2a.auth.HTTPDigestAuth
- aurocrew.a2a.auth.APIKeyAuth
- aurocrew.a2a.auth.OAuth2ClientCredentials
- aurocrew.a2a.auth.OAuth2AuthorizationCode
"""

from __future__ import annotations

from typing_extensions import deprecated

from aurocrew.a2a.auth.client_schemes import (
    APIKeyAuth as _APIKeyAuth,
    BearerTokenAuth as _BearerTokenAuth,
    ClientAuthScheme as _ClientAuthScheme,
    HTTPBasicAuth as _HTTPBasicAuth,
    HTTPDigestAuth as _HTTPDigestAuth,
    OAuth2AuthorizationCode as _OAuth2AuthorizationCode,
    OAuth2ClientCredentials as _OAuth2ClientCredentials,
)


@deprecated("Use ClientAuthScheme from aurocrew.a2a.auth instead", category=FutureWarning)
class AuthScheme(_ClientAuthScheme):
    """Deprecated: Use ClientAuthScheme from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class BearerTokenAuth(_BearerTokenAuth):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class HTTPBasicAuth(_HTTPBasicAuth):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class HTTPDigestAuth(_HTTPDigestAuth):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class APIKeyAuth(_APIKeyAuth):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class OAuth2ClientCredentials(_OAuth2ClientCredentials):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


@deprecated("Import from aurocrew.a2a.auth instead", category=FutureWarning)
class OAuth2AuthorizationCode(_OAuth2AuthorizationCode):
    """Deprecated: Import from aurocrew.a2a.auth instead."""


__all__ = [
    "APIKeyAuth",
    "AuthScheme",
    "BearerTokenAuth",
    "HTTPBasicAuth",
    "HTTPDigestAuth",
    "OAuth2AuthorizationCode",
    "OAuth2ClientCredentials",
]
