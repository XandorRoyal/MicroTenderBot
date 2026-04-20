import logging

from discord import Interaction, Object, Thread, app_commands

from application.appeal_service import AppealService
from domain.exceptions import (
    AppealChannelNotFoundError,
    AppealError,
    AppealIdRequiredError,
    AppealNotFoundError,
    InvalidAppealIdError,
)


logger = logging.getLogger(__name__)


def register_appeal_commands(
    tree: app_commands.CommandTree,
    guild_id: int,
    appeal_service: AppealService,
) -> None:
    guild = Object(id=guild_id)

    @app_commands.describe(
        title="The title of the appeal",
        amount="The amount needed",
        description="A description of the appeal",
    )
    @tree.command(name="createappeal", description="Creates an appeal", guild=guild)
    async def createappeal(
        interaction: Interaction, title: str, amount: int, description: str
    ) -> None:
        logger.info("/createappeal invoked by user_id=%s title=%s", interaction.user.id, title)
        try:
            created_thread = await appeal_service.create(
                appealer_id=str(interaction.user.id),
                title=title,
                amount=amount,
                description=description,
            )
        except ValueError as exc:
            logger.warning("/createappeal validation failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except (AppealChannelNotFoundError, AppealError) as exc:
            logger.exception("/createappeal failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/createappeal backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend services.",
                ephemeral=True,
            )
            return

        logger.info("/createappeal created thread mention=%s", created_thread.mention)
        await interaction.response.send_message(
            f"Appeal forum post created! {created_thread.mention}"
        )

    @tree.command(name="closeappeal", description="Closes an appeal", guild=guild)
    async def closeappeal(interaction: Interaction) -> None:
        logger.info("/closeappeal invoked by user_id=%s", interaction.user.id)

        current_channel_id = (
            interaction.channel.id if isinstance(interaction.channel, Thread) else None
        )

        try:
            target_thread = await appeal_service.close(current_channel_id=current_channel_id)
        except (
            AppealIdRequiredError,
            AppealNotFoundError,
            InvalidAppealIdError,
            AppealError,
            ValueError,
        ) as exc:
            logger.warning("/closeappeal failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/closeappeal backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend close service.",
                ephemeral=True,
            )
            return

        logger.info("/closeappeal closed thread mention=%s", target_thread.mention)
        await interaction.response.send_message(f"Appeal closed: {target_thread.mention}")
        await appeal_service.archive_thread(target_thread.id)

    @tree.command(
        name="appealstatus",
        description="Checks the status of an appeal",
        guild=guild,
    )
    async def appealstatus(interaction: Interaction) -> None:
        await interaction.response.send_message("Checking appeal status...")

    @app_commands.describe(amount="The amount to repay")
    @tree.command(name="repay", description="Repays your debt", guild=guild)
    async def repay(interaction: Interaction, amount: int) -> None:
        logger.info(
            "/repay invoked by user_id=%s channel_id=%s amount=%s",
            interaction.user.id,
            interaction.channel_id,
            amount,
        )

        current_channel_id = (
            interaction.channel.id if isinstance(interaction.channel, Thread) else None
        )

        try:
            target_thread = await appeal_service.repay(
                current_channel_id=current_channel_id,
                payer_id=interaction.user.id,
                amount=amount,
            )
        except (
            AppealIdRequiredError,
            AppealNotFoundError,
            InvalidAppealIdError,
            AppealError,
            ValueError,
        ) as exc:
            logger.warning("/repay failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/repay backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend repay service.",
                ephemeral=True,
            )
            return

        logger.info(
            "/repay completed for user_id=%s thread_mention=%s amount=%s",
            interaction.user.id,
            target_thread.mention,
            amount,
        )
        await interaction.response.send_message(
            f"{interaction.user.mention} paid back ${amount} to the lenders."
        )

    @app_commands.describe(amount="The amount to pledge")
    @tree.command(name="lend", description="Lends money to the appeal", guild=guild)
    async def lend(interaction: Interaction, amount: int) -> None:
        logger.info(
            "/lend invoked by user_id=%s channel_id=%s amount=%s",
            interaction.user.id,
            interaction.channel_id,
            amount,
        )

        current_channel_id = (
            interaction.channel.id if isinstance(interaction.channel, Thread) else None
        )

        try:
            target_thread = await appeal_service.lend(
                current_channel_id=current_channel_id,
                pledger_id=interaction.user.id,
                amount=amount,
            )
        except (
            AppealIdRequiredError,
            AppealNotFoundError,
            InvalidAppealIdError,
            AppealError,
            ValueError,
        ) as exc:
            logger.warning("/lend failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/lend backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend lend service.",
                ephemeral=True,
            )
            return

        logger.info(
            "/lend completed for user_id=%s thread_mention=%s amount=%s",
            interaction.user.id,
            target_thread.mention,
            amount,
        )
        await interaction.response.send_message(
            f"{interaction.user.mention} has pledged ${amount} to this appeal."
        )

    @tree.command(name="activate", description="Activates an appeal", guild=guild)
    async def activate(interaction: Interaction) -> None:
        logger.info(
            "/activate invoked by user_id=%s channel_id=%s",
            interaction.user.id,
            interaction.channel_id,
        )

        current_channel_id = (
            interaction.channel.id if isinstance(interaction.channel, Thread) else None
        )

        try:
            target_thread = await appeal_service.activate(
                current_channel_id=current_channel_id,
            )
        except (
            AppealIdRequiredError,
            AppealNotFoundError,
            InvalidAppealIdError,
            AppealError,
            ValueError,
        ) as exc:
            logger.warning("/activate failed for user_id=%s: %s", interaction.user.id, exc)
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        except Exception:
            logger.exception("/activate backend call failed for user_id=%s", interaction.user.id)
            await interaction.response.send_message(
                "Could not reach the backend activate service.",
                ephemeral=True,
            )
            return

        logger.info(
            "/activate completed for user_id=%s thread_mention=%s",
            interaction.user.id,
            target_thread.mention,
        )
        await interaction.response.send_message("This appeal is now active.")
