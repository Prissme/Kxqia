"""Alertes de sécurité (salon de logs / MP au owner) et vérification de la hiérarchie du bot."""
import logging
import os
import time
from typing import Any, Optional

import discord

from bot.trust_levels import is_trusted, is_security_whitelisted

logger = logging.getLogger(__name__)

# Permissions « critiques » : seul un utilisateur de confiance (owner / TRUSTED_ADMIN / whitelist)
# peut les donner à un rôle ou à un membre. Sinon l'anti-nuke annule l'action.
CRITICAL_PERMISSIONS = ('administrator', 'manage_guild', 'manage_roles')
CRITICAL_PERMISSIONS_MASK = discord.Permissions(**{name: True for name in CRITICAL_PERMISSIONS}).value

# Permissions dont le bot a besoin pour que l'anti-nuke / l'anti-raid fonctionnent vraiment
REQUIRED_BOT_PERMISSIONS = {
    'view_audit_log': 'Voir les logs du serveur',
    'ban_members': 'Bannir des membres',
    'kick_members': 'Expulser des membres',
    'manage_roles': 'Gérer les rôles',
    'manage_channels': 'Gérer les salons',
    'moderate_members': 'Exclure temporairement des membres',
}

# Un membre qui possède l'une de ces permissions est capable de « nuke » le serveur
_NUKER_PERMISSIONS = ('administrator', 'manage_guild', 'manage_roles', 'manage_channels', 'ban_members')

_ALERT_DEDUP_SECONDS = 30.0
_recent_alerts: dict[tuple[int, str, str], float] = {}


def critical_permission_names(value: int) -> list[str]:
    """Noms (techniques) des permissions critiques présentes dans une valeur de permissions."""
    perms = discord.Permissions(value & CRITICAL_PERMISSIONS_MASK)
    return [name for name in CRITICAL_PERMISSIONS if getattr(perms, name)]


def _log_channel_id(config: Optional[dict[str, Any]]) -> Optional[int]:
    raw = (config or {}).get('logChannelId') or os.getenv('SECURITY_LOG_CHANNEL_ID', '')
    try:
        return int(str(raw).strip())
    except (TypeError, ValueError):
        return None


async def send_security_alert(
    guild: discord.Guild,
    title: str,
    description: str,
    *,
    config: Optional[dict[str, Any]] = None,
    color: int = 0xE74C3C,
    ping_owner: bool = False,
    dm_owner_fallback: bool = True,
) -> bool:
    """Envoie une alerte dans le salon de logs de sécurité (config nuke.logChannelId ou env
    SECURITY_LOG_CHANNEL_ID). Sans salon configuré, repli sur un MP au owner (si dm_owner_fallback).
    Retourne True si l'alerte a été délivrée quelque part."""
    logger.warning("[SÉCURITÉ] %s — %s", title, description.replace("\n", " | "))

    # Anti-doublon : évite de spammer deux fois la même alerte coup sur coup
    now = time.monotonic()
    key = (guild.id, title, description[:120])
    last = _recent_alerts.get(key)
    if last is not None and now - last < _ALERT_DEDUP_SECONDS:
        return False
    _recent_alerts[key] = now
    if len(_recent_alerts) > 200:
        for old_key in [k for k, ts in _recent_alerts.items() if now - ts > _ALERT_DEDUP_SECONDS]:
            _recent_alerts.pop(old_key, None)

    embed = discord.Embed(
        title=title,
        description=description[:4000],
        color=color,
        timestamp=discord.utils.utcnow(),
    )
    embed.set_footer(text=f"Sécurité • {guild.name}")
    content = f"<@{guild.owner_id}>" if ping_owner and guild.owner_id else None
    mentions = discord.AllowedMentions(users=True, roles=False, everyone=False) if content else discord.AllowedMentions.none()

    channel_id = _log_channel_id(config)
    if channel_id:
        channel = guild.get_channel(channel_id)
        if channel is not None:
            try:
                await channel.send(content=content, embed=embed, allowed_mentions=mentions)
                return True
            except Exception as exc:
                logger.warning("Impossible d'envoyer l'alerte dans le salon %s : %s", channel_id, exc)
        else:
            logger.warning("Salon de logs de sécurité %s introuvable sur '%s'.", channel_id, guild.name)

    if not dm_owner_fallback:
        return False

    # Repli : MP au owner du serveur
    owner = guild.owner
    if owner is None and guild.owner_id:
        try:
            owner = await guild.fetch_member(guild.owner_id)
        except Exception:
            owner = None
    if owner is None:
        return False
    try:
        await owner.send(embed=embed)
        return True
    except Exception as exc:
        logger.warning("Impossible d'envoyer l'alerte en MP au owner : %s", exc)
        return False


def check_bot_hierarchy(guild: discord.Guild) -> list[str]:
    """Retourne la liste des problèmes qui empêchent le bot de protéger le serveur
    (permissions manquantes, membres dangereux au-dessus du rôle du bot)."""
    problems: list[str] = []
    me = guild.me
    if me is None:
        return ["Impossible de lire le profil du bot sur ce serveur."]

    perms = me.guild_permissions
    if not perms.administrator:
        missing = [label for attr, label in REQUIRED_BOT_PERMISSIONS.items() if not getattr(perms, attr)]
        if missing:
            problems.append("Permissions manquantes pour le bot : " + ", ".join(missing) + ".")

    top_role = me.top_role
    exposed: list[str] = []
    for member in guild.members:
        if member.bot or member.id == guild.owner_id or member.id == me.id:
            continue
        member_perms = member.guild_permissions
        if not any(getattr(member_perms, name) for name in _NUKER_PERMISSIONS):
            continue
        if is_trusted(str(member.id), guild) or is_security_whitelisted(member.id):
            continue
        if member.top_role >= top_role:
            exposed.append(f"{member.display_name} ({member.top_role.name})")

    if exposed:
        shown = ", ".join(exposed[:15]) + (f" … (+{len(exposed) - 15})" if len(exposed) > 15 else "")
        problems.append(
            f"{len(exposed)} membre(s) avec des pouvoirs dangereux ont un rôle au-dessus ou au même niveau que "
            f"le rôle du bot ({top_role.name}) : le bot ne peut PAS les sanctionner ni les arrêter : {shown}."
        )
    return problems
