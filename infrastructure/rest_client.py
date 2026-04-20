import logging
from urllib.parse import urljoin

import aiohttp


logger = logging.getLogger(__name__)


class RestClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json: dict | None = None,
        default_error: str = "Backend request failed",
    ) -> dict | list | str | int | float | None:
        url = urljoin(self.base_url, path)
        logger.info("%s %s", method, url)

        async with aiohttp.ClientSession() as session:
            async with session.request(method, url, params=params, json=json) as response:
                logger.info("%s response status=%s", path, response.status)

                if response.status == 204:
                    return None

                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning("%s backend error status=%s message=%s", path, response.status, error_message)
                    raise ValueError(error_message or default_error)

                return payload

    async def create_appeal(self, appealer_id: str, title: str, amount: int, description: str) -> dict | None:
        return await self._request(
            "POST",
            "appeals/create",
            json={"appealer_id": appealer_id, "title": title, "amount": amount, "description": description},
            default_error="Backend appeal creation request failed",
        )

    async def close_appeal(self, appeal_id: int) -> dict | None:
        return await self._request(
            "DELETE",
            f"appeals/{appeal_id}/close",
            default_error="Backend appeal close request failed",
        )

    async def lend_to_appeal(self, appeal_id: int, pledger_id: int, amount: int) -> dict | None:
        return await self._request(
            "POST",
            f"appeals/{appeal_id}/lend",
            params={"pledger_id": pledger_id, "amount": amount},
            default_error="Backend lend request failed",
        )

    async def activate_appeal(self, appeal_id: int) -> dict | None:
        return await self._request(
            "POST",
            f"appeals/{appeal_id}/activate",
            default_error="Backend activate request failed",
        )

    async def repay_appeal(self, appeal_id: int, payer_id: int, amount: int) -> dict | None:
        return await self._request(
            "POST",
            f"appeals/{appeal_id}/repay",
            params={"payer_id": payer_id, "amount": amount},
            default_error="Backend repay request failed",
        )

    async def verify_minecraft(self, discord_id: int, mc_username: str) -> dict:
        return await self._request(
            "POST",
            f"auth/verify_minecraft/{discord_id}",
            params={"mc_username": mc_username},
            default_error="Backend verification request failed",
        )

    async def get_linked_mc_username(self, discord_id: int) -> dict:
        return await self._request(
            "GET",
            f"account/get_linked_mc_username/{discord_id}",
            default_error="Backend linked account request failed",
        )

    async def unlink_minecraft(self, discord_id: int) -> dict | None:
        return await self._request(
            "PUT",
            f"account/unlink_minecraft/{discord_id}",
            default_error="Backend unlink request failed",
        )

    async def get_id_from_discord(self, discord_id: int) -> dict | str | int:
        return await self._request(
            "GET",
            f"account/get_id_from_discord/{discord_id}",
            default_error="Backend account id lookup request failed",
        )

    async def get_balance(self, discord_id: int) -> dict | str | int | float:
        return await self._request(
            "GET",
            f"account/balance/{discord_id}",
            default_error="Backend balance request failed",
        )

    async def add_balance(self, discord_id: int, amount: int) -> dict | str | int | float | None:
        return await self._request(
            "POST",
            f"account/add_balance/{discord_id}",
            params={"amount": amount},
            default_error="Backend add balance request failed",
        )
