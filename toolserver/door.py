"""Who may come in: a token has to be real, still good, and made for this server."""
import jwt
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings

from toolserver import issuer

RULES = AuthSettings(
    issuer_url=issuer.ISSUER,
    resource_server_url=issuer.TOOLS,
    required_scopes=["tools"],
    validate_token_resource=False,  # Door does it: jwt.decode checks the audience
)


class Door:
    """Asked for every call. None means: 401, and the tool never runs."""

    async def verify_token(self, token):
        try:
            found = jwt.decode(token, issuer.PUBLIC.read_bytes(), algorithms=["ES256"],
                               issuer=issuer.ISSUER, audience=issuer.TOOLS)
        except jwt.InvalidTokenError as wrong:
            print(f"refused: {wrong}", flush=True)
            return None
        return AccessToken(token=token, client_id=found["client_id"],
                           scopes=found["scope"].split(), expires_at=found["exp"],
                           resource=found["aud"])
