import datetime
from collections import defaultdict
from typing import Any, Optional

import discord

from bot.panic import PanicMode
from bot.trust_levels import is_trusted, is_security_whitelisted


class AntiRaid:
    def __init__(self, bot: discord.Client, config: dict[str, Any], panic: Optional[PanicMode] = None):
        self.bot = bot
        self.panic = panic or PanicMode(bot)
        self.join_buckets: dict[int, list[datetime.datetime]] = defaultdict(list)
        self.update_config(config)

    def update_config(self, config: dict[str, Any]) -> None:
        self.config = (config or {}).get('raid', {})

    def handle_member_join(self, member: discord.Member):
        if is_trusted(str(member.id), member.guild) or is_security_whitelisted(member.id):
            return
        conf = self.config or {}
        now = datetime.datetime.utcnow()
        bucket = self.join_buckets[member.guild.id]
        bucket.append(now)
        cutoff = now - datetime.timedelta(seconds=60)
        self.join_buckets[member.guild.id] = [ts for ts in bucket if ts >= cutoff]
        if len(self.join_buckets[member.guild.id]) >= conf.get('joinThreshold', 10):
            if conf.get('lockdownOnRaid', True):
                self.bot.loop.create_task(self.enable_lockdown(member.guild, 'Raid detection'))
        account_age_days = (now - member.created_at.replace(tzinfo=None)).days
        if account_age_days < conf.get('accountAgeDays', 7):
            if conf.get('kickYoungAccounts', False):
                self.bot.loop.create_task(member.kick(reason='Anti-raid: account too new'))
            elif conf.get('quarantineRoleId'):
                role = member.guild.get_role(int(conf['quarantineRoleId']))
                if role:
                    self.bot.loop.create_task(member.add_roles(role, reason='Anti-raid quarantine'))

    async def enable_lockdown(self, guild: discord.Guild, reason: str):
        # Le lockdown est géré par PanicMode (état persistant, redémarrage sans perte)
        await self.panic.enable(guild, reason)

    async def disable_lockdown(self, guild: discord.Guild, reason: str):
        await self.panic.disable(guild, reason)

    async def handle_lockdown_command(self, interaction: discord.Interaction, enable: bool):
        if not is_trusted(str(interaction.user.id), interaction.guild):
            await interaction.response.send_message('Action non autorisée.', ephemeral=True)
            return
        if enable:
            await self.enable_lockdown(interaction.guild, 'Manual lockdown command')
            await interaction.response.send_message('Lockdown activé.', ephemeral=True)
        else:
            await self.disable_lockdown(interaction.guild, 'Manual lockdown command')
            await interaction.response.send_message('Lockdown désactivé.', ephemeral=True)
