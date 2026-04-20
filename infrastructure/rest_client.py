import logging
from urllib.parse import urljoin

import aiohttp


logger = logging.getLogger(__name__)


class RestClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"

    async def healthcheck(self) -> dict[str, str]:
        return {"status": "configured"}

    async def create_appeal(self, appealer_id: str, title: str, amount: int, description: str) -> dict | None:
        appeal_create_url = urljoin(self.base_url, "appeals/create")
        logger.info("POST %s", appeal_create_url)
        payload = {
            "appealer_id": appealer_id,
            "title": title,
            "amount": amount,
            "description": description,
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(appeal_create_url, json=payload) as response:
                logger.info("create_appeal response status=%s", response.status)

                if response.status == 204:
                    return None

                response_payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = (
                        response_payload.get("message")
                        if isinstance(response_payload, dict)
                        else None
                    )
                    logger.warning(
                        "create_appeal backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend appeal creation request failed")

                return response_payload

    async def close_appeal(self, appeal_id: int) -> dict | None:
        appeal_close_url = urljoin(self.base_url, f"appeals/{appeal_id}/close")
        logger.info("DELETE %s", appeal_close_url)

        async with aiohttp.ClientSession() as session:
            async with session.delete(appeal_close_url) as response:
                logger.info("close_appeal response status=%s", response.status)

                if response.status == 204:
                    return None

                response_payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = (
                        response_payload.get("message")
                        if isinstance(response_payload, dict)
                        else None
                    )
                    logger.warning(
                        "close_appeal backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend appeal close request failed")

                return response_payload

    async def lend_to_appeal(
        self,
        appeal_id: int,
        pledger_id: int,
        amount: int,
    ) -> dict | None:
        lend_url = urljoin(self.base_url, f"appeals/{appeal_id}/lend")
        logger.info("POST %s pledger_id=%s amount=%s", lend_url, pledger_id, amount)

        async with aiohttp.ClientSession() as session:
            async with session.post(
                lend_url,
                params={"pledger_id": pledger_id, "amount": amount},
            ) as response:
                logger.info("lend_to_appeal response status=%s", response.status)

                if response.status == 204:
                    return None

                response_payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = (
                        response_payload.get("message")
                        if isinstance(response_payload, dict)
                        else None
                    )
                    logger.warning(
                        "lend_to_appeal backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend lend request failed")

                return response_payload

    async def activate_appeal(self, appeal_id: int) -> dict | None:
        activate_url = urljoin(self.base_url, f"appeals/{appeal_id}/activate")
        logger.info("POST %s", activate_url)

        async with aiohttp.ClientSession() as session:
            async with session.post(activate_url) as response:
                logger.info("activate_appeal response status=%s", response.status)

                if response.status == 204:
                    return None

                response_payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = (
                        response_payload.get("message")
                        if isinstance(response_payload, dict)
                        else None
                    )
                    logger.warning(
                        "activate_appeal backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend activate request failed")

                return response_payload

    async def repay_appeal(
        self,
        appeal_id: int,
        payer_id: int,
        amount: int,
    ) -> dict | None:
        repay_url = urljoin(self.base_url, f"appeals/{appeal_id}/repay")
        logger.info("POST %s payer_id=%s amount=%s", repay_url, payer_id, amount)

        async with aiohttp.ClientSession() as session:
            async with session.post(
                repay_url,
                params={"payer_id": payer_id, "amount": amount},
            ) as response:
                logger.info("repay_appeal response status=%s", response.status)

                if response.status == 204:
                    return None

                response_payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = (
                        response_payload.get("message")
                        if isinstance(response_payload, dict)
                        else None
                    )
                    logger.warning(
                        "repay_appeal backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend repay request failed")

                return response_payload

    async def verify_minecraft(self, discord_id: int, mc_username: str) -> dict:
        verify_url = urljoin(self.base_url, f"auth/verify_minecraft/{discord_id}")
        logger.info(f"POST {verify_url} with {mc_username} for discord_id={discord_id}")
        async with aiohttp.ClientSession() as session:
            async with session.post(
                verify_url,
                params={"mc_username": mc_username},
            ) as response:
                logger.info("verify_minecraft response status=%s", response.status)
                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning("verify_minecraft backend error status=%s message=%s", response.status, error_message)
                    raise ValueError(error_message or "Backend verification request failed")
                return payload

    async def get_linked_mc_username(self, discord_id: int) -> dict:
        linked_url = urljoin(self.base_url, f"auth/get_linked_mc_username/{discord_id}")
        logger.info("GET %s", linked_url)
        async with aiohttp.ClientSession() as session:
            async with session.get(linked_url) as response:
                logger.info("get_linked_mc_username response status=%s", response.status)
                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning(
                        "get_linked_mc_username backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend linked account request failed")
                return payload

    async def unlink_minecraft(self, discord_id: int) -> dict | None:
        unlink_url = urljoin(self.base_url, f"auth/unlink_minecraft/{discord_id}")
        logger.info("PUT %s", unlink_url)
        async with aiohttp.ClientSession() as session:
            async with session.put(unlink_url) as response:
                logger.info("unlink_minecraft response status=%s", response.status)

                if response.status == 204:
                    return None

                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning(
                        "unlink_minecraft backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend unlink request failed")

                return payload

    async def get_id_from_discord(self, discord_id: int) -> dict | str | int:
        get_id_url = urljoin(self.base_url, f"auth/get_id_from_discord/{discord_id}")
        logger.info("GET %s", get_id_url)
        async with aiohttp.ClientSession() as session:
            async with session.get(get_id_url) as response:
                logger.info("get_id_from_discord response status=%s", response.status)
                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning(
                        "get_id_from_discord backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend account id lookup request failed")
                return payload

    async def get_balance(self, discord_id: int) -> dict | str | int | float:
        balance_url = urljoin(self.base_url, f"auth/balance/{discord_id}")
        logger.info("GET %s", balance_url)
        async with aiohttp.ClientSession() as session:
            async with session.get(balance_url) as response:
                logger.info("get_balance response status=%s", response.status)
                payload = await response.json(content_type=None)
                if response.status >= 400:
                    error_message = payload.get("message") if isinstance(payload, dict) else None
                    logger.warning(
                        "get_balance backend error status=%s message=%s",
                        response.status,
                        error_message,
                    )
                    raise ValueError(error_message or "Backend balance request failed")
                return payload
