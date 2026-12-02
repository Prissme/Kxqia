"""Panic mode (lockdown) : bloque l'écriture pour @everyone, avec un état persistant.

L'état d'origine des permissions est sauvegardé (table `config`, clé `security_lockdown:<guild_id>`) :
si le bot redémarre pendant un lockdown, il sait toujours comment tout rétablir.
"""
import asyncio
import datetime
import logging
from typing import Any, Optional

import discord

from bot.security_alerts import send_security_alert
from database import db

logger = logging.getLogger(__name__)

_LOCKABLE_TYPES = {
    discord.ChannelType.text,
    discord.ChannelType.news,
    discord.ChannelType.forum,
}


def _kv_key(guild_id: int) -> str:
    return f"security_lockdown:{guild_id}"


class PanicMode:
    def __init__(self, bot: discord.Client):
        self.bot = bot
        self.alert_config: dict[str, Any] = {}
        self._state: dict[int, dict[str, Any]] = {}
        self._locks: dict[int, asyncio.Lock] = {}

    def _lock(self, guild_id: int) -> asyncio.Lock:
        return self._locks.setdefault(guild_id, asyncio.Lock())

    def is_active(self, guild_id: int) -> bool:
        return guild_id in self._state

    def state(self, guild_id: int) -> Optional[dict[str, Any]]:
        return self._state.get(guild_id)

    async def _alert(self, guild: discord.Guild, title: str, description: str, **kwargs: Any) -> None:
        await send_security_alert(guild, title, description, config=self.alert_config, **kwargs)

    async def restore_state(self, guild: discord.Guild) -> bool:
        """Au démarrage : recharge un lockdown qui était encore actif avant le redémarrage."""
        if guild.id in self._state:
            return True  # déjà rechargé (on_ready peut être rappelé après une reconnexion)
        data = await asyncio.to_thread(db.get_kv, _kv_key(guild.id))
        if not isinstance(data, dict) or not isinstance(data.get('channels'), dict):
            return False
        self._state[guild.id] = data
        await self._alert(
            guild,
            "🔒 Lockdown toujours actif",
            f"Le serveur est en lockdown depuis {data.get('since', '?')} (raison : {data.get('reason', '?')}).\n"
            "Utilise `/unlockdown` pour rétablir les permissions d'origine.",
            ping_owner=True,
        )
        return True

    async def enable(self, guild: discord.Guild, reason: str, *, by: Optional[int] = None) -> Optional[dict[str, Any]]:
        """Active le lockdown. Retourne l'état, ou None si un lockdown est déjà actif."""
        async with self._lock(guild.id):
            if guild.id in self._state:
                return None
            default_role = guild.default_role
            state: dict[str, Any] = {
                'since': datetime.datetime.utcnow().isoformat(timespec='seconds'),
                'reason': reason,
                'by': by,
                'channels': {},
                'invites_paused': False,
            }
            self._state[guild.id] = state  # actif dès maintenant (évite les doubles déclenchements)

            locked = failed = 0
            for channel in guild.channels:
                if channel.type not in _LOCKABLE_TYPES:
                    continue
                # Inutile de verrouiller ce que @everyone ne voit déjà pas (salons staff) : moins d'appels API
                if not channel.permissions_for(default_role).view_channel:
                    continue
                original = channel.overwrites_for(default_role)
                allow, deny = original.pair()
                locked_overwrite = discord.PermissionOverwrite.from_pair(allow, deny)
                locked_overwrite.send_messages = False
                locked_overwrite.add_reactions = False
                locked_overwrite.create_public_threads = False
                locked_overwrite.create_private_threads = False
                locked_overwrite.send_messages_in_threads = False
                try:
                    await channel.set_permissions(default_role, overwrite=locked_overwrite, reason=f"Lockdown : {reason}")
                    state['channels'][str(channel.id)] = [allow.value, deny.value]
                    locked += 1
                except Exception as exc:
                    failed += 1
                    logger.warning("Lockdown : impossible de verrouiller #%s : %s", getattr(channel, 'name', channel.id), exc)

            # Pause des invitations (discord.py >= 2.4 uniquement : ignoré sinon)
            try:
                if 'INVITES_DISABLED' not in guild.features:
                    await guild.edit(invites_disabled=True, reason=f"Lockdown : {reason}")
                    state['invites_paused'] = True
            except (TypeError, discord.HTTPException):
                pass

            state['locked'] = locked
            state['failed'] = failed
            await asyncio.to_thread(db.set_kv, _kv_key(guild.id), state)

        await self._alert(
            guild,
            "🔒 Lockdown activé",
            f"Raison : {reason}\n{locked} salon(s) verrouillé(s)" + (f", {failed} échec(s)" if failed else "")
            + ("\nInvitations mises en pause." if state['invites_paused'] else "")
            + "\n\nPour rétablir : `/unlockdown`.",
            ping_owner=True,
        )
        return state

    async def disable(self, guild: discord.Guild, reason: str, *, by: Optional[int] = None) -> bool:
        """Désactive le lockdown et rétablit les permissions d'origine."""
        async with self._lock(guild.id):
            state = self._state.get(guild.id)
            if state is None:
                data = await asyncio.to_thread(db.get_kv, _kv_key(guild.id))
                state = data if isinstance(data, dict) and isinstance(data.get('channels'), dict) else None
            if state is None:
                return False

            default_role = guild.default_role
            restored = failed = 0
            for channel_id, pair in state.get('channels', {}).items():
                channel = guild.get_channel(int(channel_id))
                if channel is None:
                    continue
                original = discord.PermissionOverwrite.from_pair(
                    discord.Permissions(pair[0]), discord.Permissions(pair[1]),
                )
                try:
                    await channel.set_permissions(
                        default_role,
                        overwrite=None if original.is_empty() else original,
                        reason=f"Fin du lockdown : {reason}",
                    )
                    restored += 1
                except Exception as exc:
                    failed += 1
                    logger.warning("Fin du lockdown : #%s non rétabli : %s", getattr(channel, 'name', channel_id), exc)

            if state.get('invites_paused'):
                try:
                    await guild.edit(invites_disabled=False, reason=f"Fin du lockdown : {reason}")
                except (TypeError, discord.HTTPException):
                    pass

            self._state.pop(guild.id, None)
            await asyncio.to_thread(db.delete_kv, _kv_key(guild.id))

        await self._alert(
            guild,
            "🔓 Lockdown désactivé",
            f"{restored} salon(s) rétabli(s)" + (f", {failed} échec(s)" if failed else "") + f".\nRaison : {reason}",
            color=0x2ECC71,
            dm_owner_fallback=False,
        )
        return True
