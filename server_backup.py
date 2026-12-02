"""Snapshots du serveur (rôles + salons) et restauration après une attaque.

Les snapshots sont stockés dans la table `config` (clé `security_snapshot:<guild_id>`) avec deux
générations : `current` (le plus récent) et `previous` (celui d'avant), pour retrouver ce qu'une
attaque a supprimé même si un snapshot a été pris en plein milieu.
"""
import asyncio
import datetime
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Optional

import discord

from database import db

logger = logging.getLogger(__name__)

SNAPSHOT_VERSION = 1
# Au-delà, on ne mémorise pas la liste des membres du rôle (ex. rôles de niveau : resynchronisés par le bot)
MAX_MEMBERS_PER_ROLE = 300

_SUPPORTED_TYPES = {
    discord.ChannelType.category,
    discord.ChannelType.text,
    discord.ChannelType.news,
    discord.ChannelType.voice,
    discord.ChannelType.stage_voice,
    discord.ChannelType.forum,
}

_restore_locks: dict[int, asyncio.Lock] = {}


def _kv_key(guild_id: int) -> str:
    return f"security_snapshot:{guild_id}"


# --------------------------------------------------------------------------- construction du snapshot

def _overwrites_to_list(channel: discord.abc.GuildChannel) -> list[dict[str, Any]]:
    result = []
    for target, overwrite in channel.overwrites.items():
        allow, deny = overwrite.pair()
        result.append({
            'id': target.id,
            'type': 'role' if isinstance(target, discord.Role) else 'member',
            'allow': allow.value,
            'deny': deny.value,
        })
    return result


def build_snapshot(guild: discord.Guild) -> dict[str, Any]:
    """Photographie les rôles (sans les rôles gérés par une intégration) et les salons du serveur."""
    members_by_role: dict[int, list[int]] = defaultdict(list)
    for member in guild.members:
        for role in member.roles:
            if not role.is_default():
                members_by_role[role.id].append(member.id)

    roles = []
    for role in guild.roles:
        if role.is_default() or role.managed:
            continue
        member_ids = members_by_role.get(role.id, [])
        roles.append({
            'id': role.id,
            'name': role.name,
            'color': role.colour.value,
            'hoist': role.hoist,
            'mentionable': role.mentionable,
            'permissions': role.permissions.value,
            'position': role.position,
            'members': member_ids if len(member_ids) <= MAX_MEMBERS_PER_ROLE else [],
        })

    channels = []
    for channel in guild.channels:
        if channel.type not in _SUPPORTED_TYPES:
            continue
        entry: dict[str, Any] = {
            'id': channel.id,
            'name': channel.name,
            'type': channel.type.value,
            'position': channel.position,
            'category_id': getattr(channel, 'category_id', None),
            'overwrites': _overwrites_to_list(channel),
        }
        if channel.type in (discord.ChannelType.text, discord.ChannelType.news):
            entry.update(
                topic=channel.topic, nsfw=channel.nsfw, slowmode_delay=channel.slowmode_delay,
            )
        elif channel.type in (discord.ChannelType.voice, discord.ChannelType.stage_voice):
            entry.update(bitrate=getattr(channel, 'bitrate', None), user_limit=getattr(channel, 'user_limit', 0))
        elif channel.type == discord.ChannelType.forum:
            entry.update(topic=getattr(channel, 'topic', None), nsfw=getattr(channel, 'nsfw', False))
        channels.append(entry)

    return {
        'version': SNAPSHOT_VERSION,
        'taken_at': datetime.datetime.utcnow().isoformat(timespec='seconds'),
        'guild_name': guild.name,
        'roles': roles,
        'channels': channels,
    }


# --------------------------------------------------------------------------- stockage

async def save_snapshot(guild: discord.Guild) -> bool:
    """Prend un snapshot et le range en `current` (l'ancien `current` devient `previous`)."""
    snapshot = build_snapshot(guild)
    key = _kv_key(guild.id)
    previous = await asyncio.to_thread(db.get_kv, key)
    previous_current = previous.get('current') if isinstance(previous, dict) else None
    data = {'current': snapshot, 'previous': previous_current}
    saved = await asyncio.to_thread(db.set_kv, key, data)
    if not saved:
        logger.warning("Snapshot de '%s' gardé en mémoire uniquement (Supabase indisponible).", guild.name)
    return True


async def load_snapshot_data(guild_id: int) -> Optional[dict[str, Any]]:
    data = await asyncio.to_thread(db.get_kv, _kv_key(guild_id))
    if isinstance(data, dict) and isinstance(data.get('current'), dict):
        return data
    return None


# --------------------------------------------------------------------------- éléments manquants

@dataclass
class MissingItems:
    roles: list[dict[str, Any]] = field(default_factory=list)
    channels: list[dict[str, Any]] = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not self.roles and not self.channels

    def describe(self, limit: int = 12) -> str:
        lines = []
        if self.roles:
            names = ", ".join(f"@{r['name']}" for r in self.roles[:limit])
            more = f" … (+{len(self.roles) - limit})" if len(self.roles) > limit else ""
            lines.append(f"**{len(self.roles)} rôle(s)** : {names}{more}")
        if self.channels:
            names = ", ".join(f"#{c['name']}" for c in self.channels[:limit])
            more = f" … (+{len(self.channels) - limit})" if len(self.channels) > limit else ""
            lines.append(f"**{len(self.channels)} salon(s)** : {names}{more}")
        return "\n".join(lines)


def find_missing(
    guild: discord.Guild,
    data: dict[str, Any],
    *,
    role_ids: Optional[set[int]] = None,
    channel_ids: Optional[set[int]] = None,
    use_previous: bool = False,
) -> MissingItems:
    """Compare le snapshot au serveur actuel. `role_ids` / `channel_ids` restreignent la recherche
    (ex. uniquement ce qu'un attaquant a supprimé). `use_previous` cherche aussi dans l'ancienne génération."""
    generations = [data.get('current') or {}]
    if use_previous and isinstance(data.get('previous'), dict):
        generations.append(data['previous'])

    roles: dict[int, dict[str, Any]] = {}
    channels: dict[int, dict[str, Any]] = {}
    for generation in reversed(generations):  # `current` écrase `previous`
        for role in generation.get('roles', []):
            roles[int(role['id'])] = role
        for channel in generation.get('channels', []):
            channels[int(channel['id'])] = channel

    missing = MissingItems()
    for role_id, role in roles.items():
        if guild.get_role(role_id) is not None:
            continue
        if role_ids is not None and role_id not in role_ids:
            continue
        missing.roles.append(role)
    for channel_id, channel in channels.items():
        if guild.get_channel(channel_id) is not None:
            continue
        if channel_ids is not None and channel_id not in channel_ids:
            continue
        missing.channels.append(channel)

    missing.roles.sort(key=lambda r: r.get('position', 0))
    missing.channels.sort(key=lambda c: (c['type'] != discord.ChannelType.category.value, c.get('position', 0)))
    return missing


# --------------------------------------------------------------------------- restauration

@dataclass
class RestoreReport:
    roles_created: int = 0
    channels_created: int = 0
    members_reassigned: int = 0
    failures: list[str] = field(default_factory=list)
    role_map: dict[int, int] = field(default_factory=dict)
    channel_map: dict[int, int] = field(default_factory=dict)

    def summary(self) -> str:
        text = (
            f"✅ {self.roles_created} rôle(s) recréé(s), {self.channels_created} salon(s) recréé(s), "
            f"{self.members_reassigned} attribution(s) de rôle rétablie(s)."
        )
        if self.failures:
            shown = "\n".join(f"• {failure}" for failure in self.failures[:10])
            more = f"\n… (+{len(self.failures) - 10})" if len(self.failures) > 10 else ""
            text += f"\n⚠️ Échecs :\n{shown}{more}"
        text += "\nℹ️ L'historique des messages d'un salon supprimé ne peut pas être restauré."
        return text


def _resolve_overwrites(
    guild: discord.Guild,
    items: list[dict[str, Any]],
    role_map: dict[int, int],
) -> dict[Any, discord.PermissionOverwrite]:
    result: dict[Any, discord.PermissionOverwrite] = {}
    for item in items:
        if item['type'] == 'role':
            target = guild.get_role(role_map.get(int(item['id']), int(item['id'])))
        else:
            target = guild.get_member(int(item['id']))
        if target is None:
            continue
        result[target] = discord.PermissionOverwrite.from_pair(
            discord.Permissions(item['allow']), discord.Permissions(item['deny']),
        )
    return result


async def _create_channel(
    guild: discord.Guild,
    entry: dict[str, Any],
    category: Optional[discord.CategoryChannel],
    overwrites: dict[Any, discord.PermissionOverwrite],
    reason: str,
) -> discord.abc.GuildChannel:
    kind = discord.ChannelType(entry['type'])
    common: dict[str, Any] = {'name': entry['name'], 'overwrites': overwrites, 'reason': reason}
    if entry.get('position') is not None:
        common['position'] = max(0, int(entry['position']))
    if kind == discord.ChannelType.category:
        return await guild.create_category(**common)
    common['category'] = category
    if kind in (discord.ChannelType.text, discord.ChannelType.news):
        return await guild.create_text_channel(
            topic=entry.get('topic'), nsfw=bool(entry.get('nsfw')),
            slowmode_delay=int(entry.get('slowmode_delay') or 0), **common,
        )
    if kind == discord.ChannelType.voice:
        bitrate = min(int(entry.get('bitrate') or 64000), guild.bitrate_limit)
        return await guild.create_voice_channel(bitrate=int(bitrate), user_limit=int(entry.get('user_limit') or 0), **common)
    if kind == discord.ChannelType.stage_voice:
        return await guild.create_stage_channel(**common)
    return await guild.create_forum(topic=entry.get('topic'), nsfw=bool(entry.get('nsfw')), **common)


async def restore(guild: discord.Guild, missing: MissingItems, *, reason: str = "Restauration de sécurité") -> RestoreReport:
    """Recrée les rôles et salons manquants (un seul restore à la fois par serveur)."""
    lock = _restore_locks.setdefault(guild.id, asyncio.Lock())
    async with lock:
        report = await _restore_locked(guild, missing, reason)
    if report.role_map or report.channel_map:
        try:
            await _remap_snapshot(guild.id, report.role_map, report.channel_map)
        except Exception:
            logger.exception("Mise à jour des identifiants du snapshot impossible")
    return report


async def _restore_locked(guild: discord.Guild, missing: MissingItems, reason: str) -> RestoreReport:
    report = RestoreReport()
    me = guild.me
    bot_top_position = me.top_role.position if me is not None else 1

    # 1) Rôles (du plus bas au plus haut)
    for entry in missing.roles:
        old_id = int(entry['id'])
        requested = discord.Permissions(entry.get('permissions', 0))
        try:
            try:
                role = await guild.create_role(
                    name=entry['name'], permissions=requested, colour=discord.Colour(entry.get('color', 0)),
                    hoist=bool(entry.get('hoist')), mentionable=bool(entry.get('mentionable')), reason=reason,
                )
            except discord.Forbidden:
                # Le bot ne peut pas donner des permissions qu'il n'a pas lui-même : on retire l'excédent
                allowed = discord.Permissions(requested.value & me.guild_permissions.value) if me else discord.Permissions.none()
                role = await guild.create_role(
                    name=entry['name'], permissions=allowed, colour=discord.Colour(entry.get('color', 0)),
                    hoist=bool(entry.get('hoist')), mentionable=bool(entry.get('mentionable')), reason=reason,
                )
                report.failures.append(f"Rôle @{entry['name']} recréé avec moins de permissions (le bot ne les possède pas).")
        except Exception as exc:
            report.failures.append(f"Rôle @{entry['name']} : {exc}")
            continue
        report.role_map[old_id] = role.id
        report.roles_created += 1
        try:
            target_position = max(1, min(int(entry.get('position', 1)), bot_top_position - 1))
            await role.edit(position=target_position, reason=reason)
        except Exception:
            report.failures.append(f"Position du rôle @{entry['name']} non rétablie.")

        # Réattribution aux membres (rôles à petit effectif uniquement)
        for member_id in entry.get('members', []):
            member = guild.get_member(int(member_id))
            if member is None:
                continue
            try:
                await member.add_roles(role, reason=reason)
                report.members_reassigned += 1
            except Exception:
                continue
            await asyncio.sleep(0.2)

    # 2) Salons : catégories d'abord, puis le reste
    for entry in missing.channels:
        old_id = int(entry['id'])
        category = None
        category_id = entry.get('category_id')
        if category_id is not None:
            mapped = report.channel_map.get(int(category_id), int(category_id))
            candidate = guild.get_channel(mapped)
            category = candidate if isinstance(candidate, discord.CategoryChannel) else None
        overwrites = _resolve_overwrites(guild, entry.get('overwrites', []), report.role_map)
        try:
            try:
                channel = await _create_channel(guild, entry, category, overwrites, reason)
            except discord.Forbidden:
                # Souvent : le bot ne peut pas définir certaines permissions de salon -> on recrée sans
                channel = await _create_channel(guild, entry, category, {}, reason)
                report.failures.append(f"Salon #{entry['name']} recréé sans ses permissions personnalisées.")
        except Exception as exc:
            report.failures.append(f"Salon #{entry['name']} : {exc}")
            continue
        report.channel_map[old_id] = channel.id
        report.channels_created += 1
        await asyncio.sleep(0.3)

    return report


async def _remap_snapshot(guild_id: int, role_map: dict[int, int], channel_map: dict[int, int]) -> None:
    """Remplace dans le snapshot les anciens identifiants par ceux des éléments recréés
    (sinon une deuxième restauration les recréerait une nouvelle fois)."""
    key = _kv_key(guild_id)
    data = await asyncio.to_thread(db.get_kv, key)
    if not isinstance(data, dict):
        return
    for generation_name in ('current', 'previous'):
        generation = data.get(generation_name)
        if not isinstance(generation, dict):
            continue
        for role in generation.get('roles', []):
            role['id'] = role_map.get(int(role['id']), role['id'])
        for channel in generation.get('channels', []):
            channel['id'] = channel_map.get(int(channel['id']), channel['id'])
            if channel.get('category_id') is not None:
                channel['category_id'] = channel_map.get(int(channel['category_id']), channel['category_id'])
            for overwrite in channel.get('overwrites', []):
                if overwrite.get('type') == 'role':
                    overwrite['id'] = role_map.get(int(overwrite['id']), overwrite['id'])
    await asyncio.to_thread(db.set_kv, key, data)
