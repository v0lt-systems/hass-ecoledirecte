"""
Send what was read from Ecole Directe to the family's own Famille app.

Optional: nothing is sent until a link token is set in the options. The token is
minted by Famille for one account and only lets the bearer write to it. What is
sent is what Ecole Directe answered, never the credentials nor a session token.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from aiohttp import ClientError, ClientTimeout
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from custom_components.ecole_directe.const import LOGGER

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from custom_components.ecole_directe.api.client import EDEleve

SEND_TIMEOUT = 30
HTTP_OK = 200


def build_payload(
    eleves: list[EDEleve], answers: dict[str, dict[str, Any]], messages: list | None
) -> dict[str, Any]:
    """Build the body Famille expects: one entry per pupil, then the mailbox."""
    payload: dict[str, Any] = {
        "eleves": [
            {
                "id": eleve.eleve_id,
                "prenom": eleve.eleve_firstname,
                "nom": eleve.eleve_lastname,
                "classe": eleve.classe_name,
                **answers.get(eleve.eleve_id, {}),
            }
            for eleve in eleves
        ]
    }
    if messages is not None:
        payload["messages"] = messages
    return payload


async def async_send_to_famille(
    hass: HomeAssistant, url: str, token: str, payload: dict[str, Any]
) -> bool:
    """Post one reading. A failure is logged and never reaches the sensors."""
    if not url.startswith("https://"):
        LOGGER.error("Famille: the address must start with https://, nothing sent")
        return False
    try:
        async with async_get_clientsession(hass).post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
            timeout=ClientTimeout(total=SEND_TIMEOUT),
            # The token must never follow a redirect to another host.
            allow_redirects=False,
        ) as response:
            if response.status == HTTP_OK:
                return True
            LOGGER.error("Famille refused the reading: HTTP %s", response.status)
    except (ClientError, TimeoutError, TypeError, ValueError) as err:
        LOGGER.error("Famille could not be reached: %s", type(err).__name__)
    return False
