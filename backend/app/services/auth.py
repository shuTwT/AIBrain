from typing import Any

import httpx
from authlib.integrations.base_client import OAuthError
from authlib.oauth2.rfc6749 import OAuth2Token

from app.core.config import get_settings

settings = get_settings()


class OIDCService:
    def __init__(self):
        self.issuer = settings.oidc_issuer
        self.client_id = settings.oidc_client_id
        self.client_secret = settings.oidc_client_secret
        self.redirect_uri = settings.oidc_redirect_uri
        self._discovery_doc: dict[str, Any] | None = None

    async def get_discovery_document(self) -> dict[str, Any]:
        if self._discovery_doc:
            return self._discovery_doc

        discovery_url = f"{self.issuer.rstrip('/')}/.well-known/openid-configuration"
        async with httpx.AsyncClient() as client:
            response = await client.get(discovery_url)
            response.raise_for_status()
            self._discovery_doc = response.json()
        return self._discovery_doc

    async def get_authorization_url(self, state: str) -> str:
        discovery = await self.get_discovery_document()
        auth_endpoint = discovery.get("authorization_endpoint")

        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "scope": "openid profile email",
            "redirect_uri": self.redirect_uri,
            "state": state,
        }
        query_string = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{auth_endpoint}?{query_string}"

    async def exchange_code_for_token(self, code: str) -> OAuth2Token:
        discovery = await self.get_discovery_document()
        token_endpoint = discovery.get("token_endpoint")

        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(token_endpoint, data=data)
            response.raise_for_status()
            return OAuth2Token(response.json())

    async def get_user_info(self, access_token: str) -> dict[str, Any]:
        discovery = await self.get_discovery_document()
        userinfo_endpoint = discovery.get("userinfo_endpoint")

        async with httpx.AsyncClient() as client:
            response = await client.get(
                userinfo_endpoint, headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            return response.json()

    async def get_logout_url(self) -> str:
        discovery = await self.get_discovery_document()
        end_session_endpoint = discovery.get("end_session_endpoint")
        if end_session_endpoint:
            return f"{end_session_endpoint}?client_id={self.client_id}&redirect_uri={settings.app_name}"
        return ""


oidc_service = OIDCService()