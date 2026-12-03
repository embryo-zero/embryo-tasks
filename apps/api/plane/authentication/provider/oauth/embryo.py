# Embryo ID (OpenID Connect) sign-in for Embryo Tasks. 2026-12-02, Embryo-Zero. AGPL-3.0 like the rest of Plane.
# Settings come from the environment: EMBRYO_ID_ISSUER, EMBRYO_ID_CLIENT, EMBRYO_ID_SECRET_FILE.
# Embryo ID only gives out email addresses proven by a code sent to that address, so the email is trusted.
import os
from datetime import datetime, timedelta
from urllib.parse import urlencode

import pytz

from plane.authentication.adapter.oauth import OauthAdapter
from plane.authentication.adapter.error import AUTHENTICATION_ERROR_CODES, AuthenticationException


def embryo_settings():
    issuer = os.environ.get("EMBRYO_ID_ISSUER", "https://node2-server.tail30a1b3.ts.net/id").rstrip("/")
    client = os.environ.get("EMBRYO_ID_CLIENT", "")
    secret = ""
    path = os.environ.get("EMBRYO_ID_SECRET_FILE", "")
    if path:
        try:
            secret = open(path).read().strip()
        except OSError:
            secret = ""
    return issuer, client, secret


def embryo_enabled():
    _, client, secret = embryo_settings()
    return bool(client and secret)


class EmbryoOAuthProvider(OauthAdapter):
    provider = "embryo"
    scope = "openid email profile"

    def __init__(self, request, code=None, state=None, callback=None):
        issuer, client_id, client_secret = embryo_settings()
        if not (client_id and client_secret):
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["EMBRYO_NOT_CONFIGURED"], error_message="EMBRYO_NOT_CONFIGURED"
            )
        self.token_url = f"{issuer}/token"
        self.userinfo_url = f"{issuer}/userinfo"
        redirect_uri = f"{'https' if request.is_secure() else 'http'}://{request.get_host()}/auth/embryo/callback/"
        url_params = {
            "client_id": client_id,
            "scope": self.scope,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "state": state,
        }
        auth_url = f"{issuer}/authorize?{urlencode(url_params)}"
        super().__init__(
            request, self.provider, client_id, self.scope, redirect_uri, auth_url,
            self.token_url, self.userinfo_url, client_secret, code, callback=callback,
        )

    def set_token_data(self):
        data = {
            "code": self.code,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code",
        }
        token_response = self.get_user_token(data=data, headers={"Accept": "application/json"})
        super().set_token_data(
            {
                "access_token": token_response.get("access_token"),
                "refresh_token": token_response.get("refresh_token", None),
                "access_token_expired_at": (
                    datetime.now(tz=pytz.utc) + timedelta(seconds=token_response.get("expires_in"))
                    if token_response.get("expires_in")
                    else None
                ),
                "refresh_token_expired_at": None,
                "id_token": token_response.get("id_token", ""),
            }
        )

    def set_user_data(self):
        info = self.get_user_response()
        email = info.get("email")
        if not email:
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["OAUTH_PROVIDER_UNVERIFIED_EMAIL"],
                error_message="OAUTH_PROVIDER_UNVERIFIED_EMAIL",
            )
        name = (info.get("name") or info.get("preferred_username") or "").strip()
        first, _, last = name.partition(" ")
        super().set_user_data(
            {
                "email": email,
                "user": {
                    "provider_id": str(info.get("sub")),
                    "email": email,
                    "avatar": "",
                    "first_name": first,
                    "last_name": last,
                    "is_password_autoset": True,
                },
            }
        )
