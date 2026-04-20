import logging

from discord import Interaction, Object, app_commands

from application.auth_service import AuthService
from infrastructure import Settings


logger = logging.getLogger(__name__)


def register_auth_commands(
    tree: app_commands.CommandTree,
    guild_id: int,
    auth_service: AuthService,
    settings: Settings,
) -> None:
    guild = Object(id=guild_id)

    @app_commands.describe(mc_username="Your Minecraft username")
    @tree.command(
        name="link",
        description="Links your discord and minecraft accounts",
        guild=guild,
    )
    async def link(interaction: Interaction, mc_username: str) -> None:
        logger.info("/link invoked by user_id=%s", interaction.user.id)
        try:
            verification_response = await auth_service.verify_minecraft(
                discord_id=interaction.user.id,
                mc_username=mc_username,
            )
        except ValueError as exc:
            logger.warning("/link validation failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/link backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend verification service.",
                ephemeral=True,
            )
            return

        logger.info("/link completed for user_id=%s", interaction.user.id)

        if verification_response:
            await interaction.response.send_message(
                "Your Discord account has been successfully linked to your Minecraft account!",
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                f"Verification failed.\nPlease make sure your Minecraft username '{mc_username}' is correct, your map is on, and you are at the location: {settings.verification_location}",
                ephemeral=True,
            )

    @tree.command(
        name="getlinkedmc",
        description="Gets your linked Minecraft account",
        guild=guild,
    )
    async def getlinkedmc(interaction: Interaction) -> None:
        logger.info("/getlinkedmc invoked by user_id=%s", interaction.user.id)
        try:
            linked_username = await auth_service.get_linked_mc_username(
                discord_id=interaction.user.id,
            )
        except ValueError as exc:
            logger.warning(
                "/getlinkedmc validation failed for user_id=%s: %s",
                interaction.user.id,
                exc,
            )
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/getlinkedmc backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend linked account service.",
                ephemeral=True,
            )
            return

        if linked_username is None:
            logger.info("/getlinkedmc no linked account for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "You do not have a linked Minecraft account.",
                ephemeral=True,
            )
            return

        logger.info(
            "/getlinkedmc found linked account for user_id=%s username=%s",
            interaction.user.id,
            linked_username,
        )
        await interaction.response.send_message(
            f"Your linked Minecraft account is: {linked_username}",
            ephemeral=True,
        )

    @tree.command(
        name="unlink",
        description="Unlinks your discord and minecraft accounts",
        guild=guild,
    )
    async def unlink(interaction: Interaction) -> None:
        logger.info("/unlink invoked by user_id=%s", interaction.user.id)
        try:
            await auth_service.unlink_minecraft(
                discord_id=interaction.user.id,
            )
        except ValueError as exc:
            logger.warning(
                "/unlink validation failed for user_id=%s: %s",
                interaction.user.id,
                exc,
            )
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/unlink backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend unlink service.",
                ephemeral=True,
            )
            return

        logger.info("/unlink completed for user_id=%s", interaction.user.id)
        await interaction.response.send_message(
            "Your Discord account has been successfully unlinked from your Minecraft account.",
            ephemeral=True,
        )

    @tree.command(name="checkbalance", description="Checks your balance", guild=guild)
    async def checkbalance(interaction: Interaction) -> None:
        logger.info("/checkbalance invoked by user_id=%s", interaction.user.id)
        try:
            balance = await auth_service.get_balance(discord_id=interaction.user.id)
        except ValueError as exc:
            logger.warning(
                "/checkbalance failed for user_id=%s: %s",
                interaction.user.id,
                exc,
            )
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/checkbalance backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend balance service.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"Your balance is: {balance}",
            ephemeral=True,
        )

    @app_commands.describe(amount="The amount to add to your balance")
    @tree.command(name="addbalance", description="Adds to your balance", guild=guild)
    async def addbalance(interaction: Interaction, amount: int) -> None:
        logger.info(
            "/addbalance invoked by user_id=%s amount=%s",
            interaction.user.id,
            amount,
        )
        try:
            new_balance = await auth_service.add_balance(
                discord_id=interaction.user.id,
                amount=amount,
            )
        except ValueError as exc:
            logger.warning(
                "/addbalance failed for user_id=%s: %s",
                interaction.user.id,
                exc,
            )
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/addbalance backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend add balance service.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"Added {amount} to your balance. Your new balance is: {new_balance}",
            ephemeral=True,
        )

