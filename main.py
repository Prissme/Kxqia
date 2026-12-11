"""
main.py — Version finale avec contrôle XP complet
=================================================
- Limite journalière : 3000 XP (reset à minuit UTC)
- Diminishing returns : -75% après 2000 XP/jour
- Commandes admin : /addxp, /removexp
- Cache /leaderboard : 10 minutes (refresh auto en arrière-plan)
- Logs HTTP désactivés (plus de spam Koyeb)
- Level up : image seule (sans embed)
- Carte XP : classement #X/Y affiché
"""

import asyncio
import datetime
import io
import json
import logging
import os
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Optional, Tuple
from urllib.parse import urlparse

import discord
from discord import app_commands
from discord.ext import commands

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
    force=True
)
logging.getLogger("aiohttp").setLevel(logging.CRITICAL)
logging.getLogger("discord").setLevel(logging.WARNING)
logging.getLogger("supabase").setLevel(logging.CRITICAL)
logger = logging.getLogger(__name__)

from database import db
from database.batch_manager import (
    batch_logger,
    register_signal_handlers,
    start_periodic_flush,
)
from database.models import Config
from bot.anti_nuke import AntiNuke
from bot.anti_raid import AntiRaid
from bot import server_backup
from bot.panic import PanicMode
from bot.security_alerts import send_security_alert, check_bot_hierarchy
from bot.trust_levels import is_trusted
from bot.slow_mode import SlowModeManager
from bot.level_roles import sync_level_roles
from bot.quiz import Quiz
from bot.card_generator import generate_levelup_card, generate_topxp_card, generate_xp_card, generate_roles_card
from voice_xp import voice_xp_loop, get_daily_voice_xp, reset_daily_voice_xp, VOICE_DAILY_CAP

_topxp_cache: dict = {}
_topxp_data_cache: dict = {}
_daily_xp: defaultdict = defaultdict(lambda: defaultdict(int))
_last_xp_reset = datetime.datetime.utcnow()

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True
intents.messages = True
intents.reactions = True

bot = commands.Bot(command_prefix=commands.when_mentioned_or('!', 'e!'), intents=intents, help_command=None)
quiz = Quiz(bot)


async def _setup_hook() -> None:
    await bot.add_cog(quiz)


bot.setup_hook = _setup_hook
bot.trap_words: dict[int, str] = {}
bot.blacklist_words: dict[int, set[str]] = {}

XP_PER_MESSAGE = 5
XP_PER_REACTION = 3
XP_COOLDOWN_SECONDS = 30
XP_REACT_COOLDOWN_SEC = 60
MAX_LEVEL = 99
XP_BASE_BY_LEVEL = 100
XP_GROWTH_FACTOR = 1.12
DAILY_XP_CAP = 3000
DAILY_XP_THRESHOLD = 2000
DAILY_XP_REDUCTION = 0.25

_xp_last_gain_at: dict[tuple[int, int], datetime.datetime] = {}
_xp_react_cooldown: dict[tuple[int, int, int], datetime.datetime] = {}

# ── Système de quêtes journalières ──────────────────────────────────────────
QUEST_MESSAGE_COOLDOWN_SECONDS = 20
LEVEL_UP_MESSAGE_DELETE_AFTER = 8  # secondes avant auto-suppression du message de level up
QUEST_REWARD_MESSAGE_DELETE_AFTER = 8  # secondes avant auto-suppression du message de quête terminée

# Chaque type de quête possède plusieurs paliers de difficulté (cible, récompense XP).
QUEST_TEMPLATES: dict[str, list[dict]] = {
    "messages": [
        {"target": 15, "reward": 200, "label": "Envoyer {target} messages"},
        {"target": 35, "reward": 600, "label": "Envoyer {target} messages"},
        {"target": 70, "reward": 1400, "label": "Envoyer {target} messages"},
    ],
    "voice": [
        {"target": 10, "reward": 250, "label": "Passer {target} minutes en vocal (actif, non muet)"},
        {"target": 30, "reward": 700, "label": "Passer {target} minutes en vocal (actif, non muet)"},
        {"target": 60, "reward": 1600, "label": "Passer {target} minutes en vocal (actif, non muet)"},
    ],
    "reactions": [
        {"target": 5, "reward": 300, "label": "Obtenir {target} réactions sur tes messages"},
        {"target": 15, "reward": 900, "label": "Obtenir {target} réactions sur tes messages"},
        {"target": 30, "reward": 3000, "label": "Obtenir {target} réactions sur tes messages"},
    ],
}
QUEST_TYPE_EMOJIS = {"messages": "💬", "voice": "🎙️", "reactions": "❤️"}

# { guild_id: { user_id: {"date": "AAAA-MM-JJ", "quests": [ {...}, ... ]} } }
_quest_state: dict[int, dict[int, dict]] = defaultdict(dict)
_quest_msg_cooldown: dict[tuple[int, int], datetime.datetime] = {}

# Le salon Discord où envoyer le message
ROLE_CHANNEL_ID = 1267617798658457732

# Les IDs de tes 4 rôles précis
ROLE_COMPETITIVE_ID = 1406762832720035891
ROLE_YOUTUBE_ID = 1490295112104935514
ROLE_LFN_NEWS_ID = 1511392237324337222
ROLE_VOTE_PROFILS_ID = 1473663706100531282

# Le dictionnaire utilisé par le menu déroulant pour savoir quel rôle attribuer
ROLE_SELECT_VALUES = {
    "youtube": (ROLE_YOUTUBE_ID, "Youtube"),
    "competitive": (ROLE_COMPETITIVE_ID, "Competitive"),
    "news": (ROLE_LFN_NEWS_ID, "News"),
    "vote2profils": (ROLE_VOTE_PROFILS_ID, "Vote 2 Profils"),
}

ROLE_SELECT_CUSTOM_ID = "role_selector_menu"

LEVEL_ROLES: dict[int, int] = {
    1: 1504936470849392731,
    5: 1504564311345987704,
    10: 1504564312092709005,
    15: 1504564313480761456,
    20: 1504564314693042278,
    30: 1504564315687227402,
    50: 1504564316827947069,
}

# Rôle exclusif au top 1 XP — mis à jour toutes les heures
TOP1_XP_ROLE_ID = 1505229721825316915

URL_REGEX = re.compile(r"(https?://[^\s]+|www\.[^\s]+)", re.IGNORECASE)
DISCORD_INVITE_REGEX = re.compile(r"(?:https?://)?(?:www\.)?(?:discord\.gg|discord(?:app)?\.com/invite)/\S+", re.IGNORECASE)
ALLOWED_VIDEO_DOMAINS = ("youtube.com", "youtu.be", "tiktok.com")
ALLOWED_GIF_DOMAINS = (
    "tenor.com",
    "giphy.com",
    "klipy.com",
    "klipy.co",
    "klipy.io",
    "klipy.app",
    "klipy.cloud",
    "klipy-cdn.com",
    "discordapp.com",
    "discord.com",
    "media.discordapp.net",
    "cdn.discordapp.com",
)

start_time = datetime.datetime.utcnow()

db.init_db()
config = db.load_config()

slow_mode_manager = SlowModeManager(bot, config.to_dict())
panic_mode = PanicMode(bot)
anti_nuke = AntiNuke(bot, config.to_dict(), panic=panic_mode)
anti_raid = AntiRaid(bot, config.to_dict(), panic=panic_mode)

_background_tasks_started = False
_role_view_added = False
_roles_view: Optional["RoleButtonsView"] = None


def _ensure_background_tasks() -> None:
    global _background_tasks_started
    if _background_tasks_started:
        return
    start_periodic_flush(bot.loop)
    register_signal_handlers(bot.loop)
    _background_tasks_started = True


def _get_roles_view() -> "RoleButtonsView":
    global _roles_view
    if _roles_view is None:
        _roles_view = RoleButtonsView(bot)
    return _roles_view


def uptime() -> str:
    delta = datetime.datetime.utcnow() - start_time
    days, remainder = divmod(delta.total_seconds(), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)
    return f"{int(days)}d {int(hours)}h {int(minutes)}m"


def _is_privileged_member(member: discord.Member) -> bool:
    permissions = member.guild_permissions
    return permissions.administrator or permissions.manage_guild


def _security_owner_ids() -> set[str]:
    """IDs autorisés à gérer la whitelist de sécurité en plus du owner du serveur (env SECURITY_OWNER_IDS, séparés par des virgules)."""
    raw = os.getenv("SECURITY_OWNER_IDS", "")
    return {part.strip() for part in raw.split(",") if part.strip()}


def _is_security_owner(user_id: int, guild: Optional[discord.Guild]) -> bool:
    """True si l'utilisateur est le owner du serveur ou figure dans SECURITY_OWNER_IDS.
    Être administrateur ne suffit PAS pour les commandes sensibles (whitelist, XP, giverole...)."""
    uid = str(user_id)
    if uid in _security_owner_ids():
        return True
    return guild is not None and str(guild.owner_id) == uid


def _can_manage_security_whitelist(interaction: discord.Interaction) -> bool:
    return _is_security_owner(interaction.user.id, interaction.guild)


async def _security_log(
    guild: Optional[discord.Guild],
    title: str,
    description: str,
    *,
    color: int = 0xF39C12,
    dm: bool = False,
) -> None:
    """Trace une action sensible : table des logs + salon de logs de sécurité (MP au owner si dm=True)."""
    try:
        db.log_event(
            'security', 'warning', f"{title} — {description}"[:500],
            guild_id=str(guild.id) if guild else None,
        )
    except Exception:
        pass
    if guild is None:
        return
    try:
        await send_security_alert(
            guild, title, description,
            config=anti_nuke.config, color=color, dm_owner_fallback=dm,
        )
    except Exception:
        logger.exception("Impossible d'envoyer le log de sécurité")


async def _require_security_owner(
    interaction: discord.Interaction,
    command_name: str,
    *,
    allow_trusted: bool = False,
) -> bool:
    """Vérifie que l'auteur est le owner (ou, avec allow_trusted, un utilisateur de confiance).
    Sinon : refus éphémère + trace + alerte au owner."""
    if _can_manage_security_whitelist(interaction):
        return True
    if allow_trusted and interaction.guild is not None and is_trusted(str(interaction.user.id), interaction.guild):
        return True
    logger.warning("Tentative /%s refusée par %s (%s)", command_name, interaction.user, interaction.user.id)
    await _security_log(
        interaction.guild,
        "⛔ Tentative de commande réservée au owner",
        f"{interaction.user.mention} (`{interaction.user.id}`) a tenté `/{command_name}`.",
        color=0xE74C3C,
        dm=True,
    )
    await _send_ephemeral(interaction, "⛔ Commande réservée au propriétaire du serveur.")
    return False


def _extract_blocked_links(content: str) -> list[str]:
    return [url for url in URL_REGEX.findall(content) if not _is_allowed_link(url)]


def _is_allowed_link(url: str) -> bool:
    normalized = url.lower().strip("()[]<>.,!?\"'")
    if not normalized.startswith(("http://", "https://")):
        normalized = f"https://{normalized}"
    parsed = urlparse(normalized)
    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()
    if path.endswith((".gif", ".gifv")):
        return True
    if any(host == d or host.endswith(f".{d}") for d in ALLOWED_GIF_DOMAINS):
        return True
    return any(host == d or host.endswith(f".{d}") for d in ALLOWED_VIDEO_DOMAINS)


async def reset_daily_xp():
    """Reset les XP journaliers à minuit UTC tous les jours"""
    while True:
        now = datetime.datetime.utcnow()
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0) + datetime.timedelta(days=1)
        wait_seconds = (midnight - now).total_seconds()
        await asyncio.sleep(wait_seconds)
        global _daily_xp, _last_xp_reset, _quest_state
        _daily_xp = defaultdict(lambda: defaultdict(int))
        _last_xp_reset = datetime.datetime.utcnow()
        reset_daily_voice_xp()
        _quest_state = defaultdict(dict)
        logger.info("Reset quotidien des XP et des quêtes effectué.")

async def update_top1_xp_role():
    """Toutes les heures : attribue TOP1_XP_ROLE_ID au membre #1 XP
    et le retire aux anciens détenteurs."""
    await bot.wait_until_ready()
    while True:
        try:
            for guild in bot.guilds:
                role = guild.get_role(TOP1_XP_ROLE_ID)
                if role is None:
                    continue

                top = db.get_top_xp(str(guild.id), limit=1)
                if not top:
                    continue

                try:
                    top1_user_id = int(top[0].get("user_id", 0))
                except (ValueError, TypeError):
                    continue
                if not top1_user_id:
                    continue

                # Retire le rôle à tous les membres sauf le top 1
                for member in guild.members:
                    if role in member.roles and member.id != top1_user_id:
                        try:
                            await member.remove_roles(role, reason="Top 1 XP — rotation horaire")
                            logger.info("Rôle Top 1 XP retiré à %s", member)
                        except (discord.Forbidden, discord.HTTPException):
                            pass

                # Attribue le rôle au top 1 s'il ne l'a pas encore
                top1_member = guild.get_member(top1_user_id)
                if top1_member is None:
                    try:
                        top1_member = await guild.fetch_member(top1_user_id)
                    except (discord.NotFound, discord.HTTPException):
                        top1_member = None

                if top1_member and role not in top1_member.roles:
                    bot_member = guild.me
                    if bot_member and role < bot_member.top_role and not role.managed:
                        try:
                            await top1_member.add_roles(role, reason="Top 1 XP — rotation horaire")
                            logger.info("Rôle Top 1 XP attribué à %s", top1_member)
                        except (discord.Forbidden, discord.HTTPException):
                            pass

        except Exception as exc:
            logger.error("Erreur dans update_top1_xp_role: %s", exc)

        await asyncio.sleep(3600)  # 1 heure


async def update_topxp_cache():
    """Toutes les 10 minutes : régénère le cache /leaderboard en arrière-plan."""
    await bot.wait_until_ready()
    while True:
        try:
            for guild in bot.guilds:
                guild_id = guild.id
                data = db.get_top_xp(str(guild_id), limit=10)
                if not data:
                    continue
                _topxp_data_cache[guild_id] = (data, datetime.datetime.utcnow())

                enriched = []
                for entry in data:
                    user_id = entry.get('user_id')
                    member = guild.get_member(int(user_id)) if user_id and str(user_id).isdigit() else None
                    enriched.append({
                        **entry,
                        "user_name": member.display_name if member else (entry.get('user_name') or f'ID {user_id}'),
                        "avatar_url": str(member.display_avatar.url) if member else None,
                    })

                card_buf, fname = await generate_topxp_card(
                    guild_name=guild.name,
                    entries=enriched,
                    xp_to_level_fn=_xp_to_level,
                )
                if card_buf:
                    _topxp_cache[guild_id] = (card_buf, fname, datetime.datetime.utcnow())
                    logger.info("Cache /leaderboard régénéré pour %s", guild.name)

        except Exception as exc:
            logger.error("Erreur dans update_topxp_cache: %s", exc)

        await asyncio.sleep(600)  # 10 minutes


def _xp_required_for_next_level(level: int) -> int:
    if level < 0:
        return XP_BASE_BY_LEVEL
    return int(XP_BASE_BY_LEVEL * (XP_GROWTH_FACTOR ** level))


def _xp_total_for_level(level: int) -> int:
    if level <= 0:
        return 0
    total = 0
    for lvl in range(level):
        total += _xp_required_for_next_level(lvl)
    return total


MAX_XP = _xp_total_for_level(MAX_LEVEL)


def _xp_to_level(xp: int) -> int:
    if xp <= 0:
        return 0
    level = 0
    while level < MAX_LEVEL and xp >= _xp_total_for_level(level + 1):
        level += 1
    return level


def _xp_in_current_level(xp: int) -> tuple[int, int]:
    level = _xp_to_level(xp)
    if level >= MAX_LEVEL:
        req = _xp_required_for_next_level(MAX_LEVEL - 1)
        return req, req
    base = _xp_total_for_level(level)
    required = _xp_required_for_next_level(level)
    return max(0, xp - base), required


def _build_progress_bar(progress: int, required: int, size: int = 12) -> str:
    ratio = min(1.0, max(0.0, progress / required)) if required > 0 else 1.0
    filled = round(ratio * size)
    return f"{'█' * filled}{'░' * (size - filled)} {int(ratio * 100)}%"


def _get_daily_xp(guild_id: int, user_id: int) -> int:
    return _daily_xp[guild_id][user_id]


def _add_daily_xp(guild_id: int, user_id: int, amount: int) -> int:
    current = _get_daily_xp(guild_id, user_id)
    new_total = current + amount

    if new_total > DAILY_XP_CAP:
        remaining_cap = DAILY_XP_CAP - current
        if remaining_cap <= 0:
            return 0

        if current >= DAILY_XP_THRESHOLD:
            actual_add = int(amount * DAILY_XP_REDUCTION)
            new_total = current + actual_add
            if new_total > DAILY_XP_CAP:
                actual_add = DAILY_XP_CAP - current
            _daily_xp[guild_id][user_id] = new_total
            return actual_add
        else:
            _daily_xp[guild_id][user_id] = DAILY_XP_CAP
            return remaining_cap
    else:
        if current >= DAILY_XP_THRESHOLD:
            actual_add = int(amount * DAILY_XP_REDUCTION)
            _daily_xp[guild_id][user_id] = new_total
            return actual_add
        else:
            _daily_xp[guild_id][user_id] = new_total
            return amount


def _get_level_role_for_level(level: int) -> Optional[int]:
    best = None
    for required_level in sorted(LEVEL_ROLES.keys()):
        if level >= required_level:
            best = LEVEL_ROLES[required_level]
    return best


async def _sync_level_roles_hardcoded(member: discord.Member, new_level: int) -> Optional[discord.Role]:
    guild = member.guild
    bot_member = guild.me or guild.get_member(bot.user.id)
    if bot_member is None:
        return None

    target_role_id = _get_level_role_for_level(new_level)
    if db.is_level_hidden(str(guild.id), str(member.id)):
        # Rôle caché : on retire tous les rôles de niveau et on n'en attribue aucun
        target_role_id = None
    granted_role = None

    roles_to_remove = [
        guild.get_role(role_id)
        for role_id in LEVEL_ROLES.values()
        if role_id != target_role_id and guild.get_role(role_id) in member.roles
    ]
    roles_to_remove = [r for r in roles_to_remove if r is not None]
    if roles_to_remove:
        try:
            await member.remove_roles(*roles_to_remove, reason="Mise à jour rôle de niveau")
        except (discord.Forbidden, discord.HTTPException):
            pass

    if target_role_id is not None:
        target_role = guild.get_role(target_role_id)
        if target_role and target_role not in member.roles:
            if not target_role.managed and target_role < bot_member.top_role:
                try:
                    await member.add_roles(target_role, reason=f"Niveau {new_level} atteint")
                    granted_role = target_role
                except (discord.Forbidden, discord.HTTPException):
                    pass
        elif target_role and target_role in member.roles:
            granted_role = target_role

    return granted_role


def _get_user_rank(guild_id: int, user_id: int) -> tuple[Optional[int], Optional[int]]:
    """Retourne (rang, total) pour un utilisateur dans le classement XP."""
    try:
        top = db.get_top_xp(str(guild_id), limit=1000)
        user_id_str = str(user_id)
        for idx, entry in enumerate(top, start=1):
            if str(entry.get("user_id")) == user_id_str:
                return idx, len(top)
        # Pas dans le top 1000, on retourne quand même le total
        return None, len(top)
    except Exception:
        return None, None


def _today_str() -> str:
    return datetime.datetime.utcnow().date().isoformat()


def _generate_daily_quests() -> list[dict]:
    """Tire 3 quêtes journalières, une par type (messages / vocal / réactions),
    chacune avec un palier de difficulté aléatoire."""
    quests = []
    for quest_type, templates in QUEST_TEMPLATES.items():
        template = random.choice(templates)
        quests.append({
            "type": quest_type,
            "target": template["target"],
            "reward": template["reward"],
            "label": template["label"].format(target=template["target"]),
            "progress": 0,
            "completed": False,
        })
    return quests


def _get_user_quests(guild_id: int, user_id: int) -> list[dict]:
    """Retourne les quêtes du jour pour l'utilisateur, en les régénérant si la date a changé."""
    guild_state = _quest_state[guild_id]
    entry = guild_state.get(user_id)
    today = _today_str()
    if entry is None or entry.get("date") != today:
        entry = {"date": today, "quests": _generate_daily_quests()}
        guild_state[user_id] = entry
    return entry["quests"]


async def _grant_quest_reward(
    channel: discord.abc.Messageable,
    member: discord.Member,
    quest: dict,
) -> None:
    """Attribue l'XP de récompense d'une quête terminée (hors plafond journalier normal)."""
    try:
        guild_id_str = str(member.guild.id)
        user_id_str = str(member.id)
        current = db.get_user_xp(guild_id_str, user_id_str)
        current_xp = int(current.get('xp', 0) or 0)
        if current_xp >= MAX_XP:
            return

        old_level = _xp_to_level(current_xp)
        new_xp = min(MAX_XP, current_xp + quest["reward"])
        db.set_user_xp(guild_id_str, user_id_str, str(member), new_xp)

        try:
            sent = await channel.send(
                f"✅ {member.mention} a terminé la quête **{quest['label']}** — "
                f"+**{quest['reward']} XP** !"
            )
            _schedule_message_deletion(sent, QUEST_REWARD_MESSAGE_DELETE_AFTER)
        except (discord.Forbidden, discord.HTTPException):
            pass

        new_level = _xp_to_level(new_xp)
        if new_level > old_level:
            await _handle_level_up(channel, member, old_level, new_level, new_xp)
    except Exception:
        logger.exception("Erreur lors de l'attribution de la récompense de quête")


async def _progress_quest(
    channel: discord.abc.Messageable,
    member: discord.Member,
    quest_type: str,
    amount: int = 1,
) -> None:
    """Avance la progression d'une quête active du type donné, et distribue la
    récompense si elle vient d'être complétée."""
    if not isinstance(member, discord.Member) or member.bot:
        return

    quests = _get_user_quests(member.guild.id, member.id)
    quest = next((q for q in quests if q["type"] == quest_type and not q["completed"]), None)
    if quest is None:
        return

    quest["progress"] = min(quest["target"], quest["progress"] + amount)
    if quest["progress"] >= quest["target"]:
        quest["completed"] = True
        await _grant_quest_reward(channel, member, quest)


async def _grant_message_xp(message: discord.Message) -> None:
    if message.guild is None:
        return
    key = (message.guild.id, message.author.id)
    now = datetime.datetime.utcnow()
    last = _xp_last_gain_at.get(key)
    if last and (now - last).total_seconds() < XP_COOLDOWN_SECONDS:
        return

    guild_id = message.guild.id
    user_id = message.author.id
    base_xp = XP_PER_MESSAGE

    actual_xp = _add_daily_xp(guild_id, user_id, base_xp)
    if actual_xp <= 0:
        _xp_last_gain_at[key] = now
        return

    guild_id_str = str(guild_id)
    user_id_str = str(user_id)
    current = db.get_user_xp(guild_id_str, user_id_str)
    current_xp = int(current.get('xp', 0) or 0)

    if current_xp >= MAX_XP:
        _xp_last_gain_at[key] = now
        return

    old_level = _xp_to_level(current_xp)
    new_xp = min(MAX_XP, current_xp + actual_xp)
    db.set_user_xp(guild_id_str, user_id_str, str(message.author), new_xp)
    _xp_last_gain_at[key] = now

    new_level = _xp_to_level(new_xp)
    if new_level > old_level:
        await _handle_level_up(message.channel, message.author, old_level, new_level, new_xp)


async def _quest_voice_tick(channel: discord.abc.Messageable, member: discord.Member) -> None:
    """Appelée toutes les minutes par voice_xp_loop pour chaque membre éligible."""
    await _progress_quest(channel, member, "voice", 1)


async def _track_quest_message(message: discord.Message) -> None:
    """Fait progresser la quête 'messages' (avec cooldown anti-spam dédié)."""
    if message.guild is None or not isinstance(message.author, discord.Member):
        return
    if message.author.bot:
        return

    key = (message.guild.id, message.author.id)
    now = datetime.datetime.utcnow()
    last = _quest_msg_cooldown.get(key)
    if last and (now - last).total_seconds() < QUEST_MESSAGE_COOLDOWN_SECONDS:
        return
    _quest_msg_cooldown[key] = now

    await _progress_quest(message.channel, message.author, "messages", 1)


async def _grant_reaction_xp(reaction: discord.Reaction, reactor: discord.Member) -> None:
    message = reaction.message
    if message.guild is None:
        return
    if reactor.bot:
        return
    author = message.author
    if author.bot:
        return
    if author.id == reactor.id:
        return

    guild_id = message.guild.id
    now = datetime.datetime.utcnow()
    ck = (guild_id, reactor.id, author.id)
    last = _xp_react_cooldown.get(ck)
    if last and (now - last).total_seconds() < XP_REACT_COOLDOWN_SEC:
        return
    _xp_react_cooldown[ck] = now

    try:
        current = _get_reaction_count(guild_id, author.id)
        _increment_reaction_count(guild_id, author.id, str(author), current + 1)
    except Exception:
        pass

    await _progress_quest(message.channel, author, "reactions", 1)

    base_xp = XP_PER_REACTION
    actual_xp = _add_daily_xp(guild_id, author.id, base_xp)
    if actual_xp <= 0:
        return

    guild_id_str = str(guild_id)
    user_id_str = str(author.id)
    current = db.get_user_xp(guild_id_str, user_id_str)
    current_xp = int(current.get('xp', 0) or 0)

    if current_xp >= MAX_XP:
        return

    old_level = _xp_to_level(current_xp)
    new_xp = min(MAX_XP, current_xp + actual_xp)
    db.set_user_xp(guild_id_str, user_id_str, str(author), new_xp)

    new_level = _xp_to_level(new_xp)
    if new_level > old_level:
        if isinstance(author, discord.Member):
            await _handle_level_up(message.channel, author, old_level, new_level, new_xp)


async def _handle_level_up(
    channel: discord.abc.Messageable,
    member: discord.Member,
    old_level: int,
    new_level: int,
    new_xp: int,
) -> None:
    """Level up : envoie uniquement l'image GIF, sans embed."""
    if not isinstance(member, discord.Member):
        return

    try:
        await _sync_level_roles_hardcoded(member, new_level)
        xp_progress, xp_required = _xp_in_current_level(new_xp)

        card_buf, fname = await generate_levelup_card(
            member_name=member.display_name,
            avatar_url=str(member.display_avatar.url),
            old_level=old_level,
            new_level=new_level,
            xp_total=new_xp,
            xp_progress=xp_progress,
            xp_required=xp_required,
        )

        if card_buf:
            card_buf.seek(0)
            sent = await channel.send(file=discord.File(card_buf, filename=fname))
        else:
            # Fallback texte minimaliste si la génération échoue
            sent = await channel.send(f"🎉 {member.mention} — **Niveau {new_level}** !")
        _schedule_message_deletion(sent, LEVEL_UP_MESSAGE_DELETE_AFTER)
    except Exception:
        try:
            sent = await channel.send(f"🎉 {member.mention} — **Niveau {new_level}** !")
            _schedule_message_deletion(sent, LEVEL_UP_MESSAGE_DELETE_AFTER)
        except Exception:
            pass


def _schedule_message_deletion(message: Optional[discord.Message], delay: float) -> None:
    """Planifie la suppression d'un message après `delay` secondes, sans bloquer l'appelant."""
    if message is None:
        return

    async def _delete_later() -> None:
        await asyncio.sleep(delay)
        try:
            await message.delete()
        except (discord.Forbidden, discord.HTTPException, discord.NotFound):
            pass

    asyncio.create_task(_delete_later())


def _get_reaction_count(guild_id: int, user_id: int) -> int:
    client = db._ensure_client()
    if not client:
        return 0
    try:
        resp = (
            client.table("reaction_counts")
            .select("count")
            .eq("guild_id", str(guild_id))
            .eq("user_id", str(user_id))
            .limit(1)
            .execute()
        )
        return int(resp.data[0].get("count") or 0) if resp.data else 0
    except Exception:
        return 0


def _increment_reaction_count(guild_id: int, user_id: int, user_name: str, count: int) -> None:
    client = db._ensure_client()
    if not client:
        return
    try:
        client.table("reaction_counts").upsert(
            {
                "guild_id": str(guild_id),
                "user_id": str(user_id),
                "user_name": user_name,
                "count": count,
            },
            on_conflict="guild_id,user_id",
        ).execute()
    except Exception:
        pass


def _get_top_reactions(guild_id: int, limit: int = 10) -> list[dict]:
    client = db._ensure_client()
    if not client:
        return []
    try:
        resp = (
            client.table("reaction_counts")
            .select("user_id,user_name,count")
            .eq("guild_id", str(guild_id))
            .order("count", desc=True)
            .limit(limit)
            .execute()
        )
        return resp.data or []
    except Exception:
        return []

async def _send_ephemeral(interaction: discord.Interaction, content: str) -> None:
    if interaction.response.is_done():
        await interaction.followup.send(content, ephemeral=True)
    else:
        await interaction.response.send_message(content, ephemeral=True)


async def _send_roles_message(source: str, guild: Optional[discord.Guild] = None) -> None:
    channel = bot.get_channel(ROLE_CHANNEL_ID)
    if channel is None:
        try:
            channel = await bot.fetch_channel(ROLE_CHANNEL_ID)
        except Exception:
            return

    if not isinstance(channel, discord.TextChannel):
        return

    try:
        async for message in channel.history(limit=50):
            if message.author == bot.user and message.components:
                await message.delete()
                break
    except Exception:
        pass

    try:
        card_buf, fname = await generate_roles_card()
        if card_buf:
            card_buf.seek(0)
            file = discord.File(card_buf, filename=fname)
            view = RoleButtonsView(bot)

            embed = discord.Embed(
                title="🎭 Role Selection",
                description=(
                    "Use the menu below to toggle your roles.\n"
                    "One click is enough — the role is added or removed instantly."
                ),
                color=0x5865F2,
            )
            embed.add_field(
                name="<:Youtube:1490296513228701768> Youtube",
                value=f"<@&{ROLE_YOUTUBE_ID}> — YouTube content notifications.",
                inline=True,
            )
            embed.add_field(
                name="🏆 Competitive",
                value=f"<@&{ROLE_COMPETITIVE_ID}> — Competitive scene updates.",
                inline=True,
            )
            embed.add_field(
                name="📰 News",
                value=f"<@&{ROLE_LFN_NEWS_ID}> — Server announcements & news.",
                inline=True,
            )
            embed.add_field(
                name="🗳️ Vote 2 Profils",
                value=f"<@&{ROLE_VOTE_PROFILS_ID}> — Profile vote notifications.",
                inline=True,
            )
            embed.set_image(url=f"attachment://{fname}")

            await channel.send(file=file, embed=embed, view=view)
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de la carte de rôles : {e}")


class RoleButtonsView(discord.ui.View):
    def __init__(self, bot: commands.Bot):
        super().__init__(timeout=None)
        self.bot = bot

    async def _toggle_role(self, interaction: discord.Interaction, role_id: int, role_label: str) -> None:
        if interaction.guild is None or not isinstance(interaction.user, discord.Member):
            await _send_ephemeral(interaction, "This action must be used in a server.")
            return

        guild = interaction.guild
        role = guild.get_role(role_id)
        if role is None:
            await _send_ephemeral(interaction, f"Role **{role_label}** not found.")
            return

        bot_member = guild.me or guild.get_member(self.bot.user.id)
        if bot_member is None:
            await _send_ephemeral(interaction, "Unable to verify bot permissions.")
            return
        if not bot_member.guild_permissions.manage_roles:
            await _send_ephemeral(interaction, "I don't have permission to manage roles.")
            return
        if role.managed or role >= bot_member.top_role:
            await _send_ephemeral(interaction, "I can't assign this role (Discord hierarchy).")
            return

        member = interaction.user
        try:
            if role in member.roles:
                await member.remove_roles(role, reason="Removed via role menu")
                await _send_ephemeral(interaction, f"✅ Role {role.mention} removed.")
            else:
                await member.add_roles(role, reason="Added via role menu")
                await _send_ephemeral(interaction, f"✨ Role {role.mention} added.")
        except (discord.Forbidden, discord.HTTPException):
            await _send_ephemeral(interaction, "I don't have permission to modify this role.")

    @discord.ui.select(
        custom_id="role_selector_menu",
        placeholder="Select your roles",
        min_values=1,
        max_values=1,
        options=[
            discord.SelectOption(
                label="Youtube",
                value="youtube",
                description="Toggle the Youtube role",
                emoji=discord.PartialEmoji.from_str("<:Youtube:1490296513228701768>")
            ),
            discord.SelectOption(
                label="Competitive",
                value="competitive",
                description="Toggle the Competitive role",
                emoji="🏆"
            ),
            discord.SelectOption(
                label="News",
                value="news",
                description="Toggle the News role",
                emoji="📰"
            ),
            discord.SelectOption(
                label="Vote 2 Profils",
                value="vote2profils",
                description="Toggle the Vote 2 Profils role",
                emoji="🗳️"
            ),
        ],
    )
    async def role_selector(self, interaction: discord.Interaction, select: discord.ui.Select):
        selected_value = select.values[0] if select.values else None
        role_data = ROLE_SELECT_VALUES.get(selected_value or "")
        if role_data is None:
            await _send_ephemeral(interaction, "Invalid role.")
            return
        role_id, role_label = role_data
        await self._toggle_role(interaction, role_id, role_label)


def _iter_message_channels(guild: discord.Guild) -> Iterable[discord.abc.Messageable]:
    seen_ids: set[int] = set()
    for channel in guild.text_channels:
        if channel.id in seen_ids:
            continue
        seen_ids.add(channel.id)
        yield channel
        for thread in channel.threads:
            if thread.id in seen_ids:
                continue
            seen_ids.add(thread.id)
            yield thread
    for thread in guild.threads:
        if thread.id in seen_ids:
            continue
        seen_ids.add(thread.id)
        yield thread


async def collect_message_stats(guild: discord.Guild, cutoff: datetime.datetime) -> tuple[int, Counter]:
    authors: set[int] = set()
    counter: Counter[int] = Counter()
    for channel in _iter_message_channels(guild):
        permissions = channel.permissions_for(guild.me)
        if not (permissions.view_channel and permissions.read_message_history):
            continue
        try:
            async for message in channel.history(limit=None, after=cutoff, oldest_first=True):
                if message.author.bot:
                    continue
                authors.add(message.author.id)
                counter[message.author.id] += 1
        except (discord.Forbidden, discord.HTTPException):
            continue
    return len(authors), counter


async def _get_cached_topxp_data(guild_id: int) -> Optional[list]:
    now = datetime.datetime.utcnow()
    cached = _topxp_data_cache.get(guild_id)
    if cached and (now - cached[1]).total_seconds() < 600:
        return cached[0]
    try:
        data = db.get_top_xp(str(guild_id), limit=10)
        _topxp_data_cache[guild_id] = (data, now)
        return data
    except Exception:
        return None


class StealOrShareGame:
    """État partagé d'une partie Steal or Share entre deux joueurs."""

    def __init__(self, player1: discord.Member, player2: discord.Member, pot: int):
        self.player1 = player1
        self.player2 = player2
        self.pot = pot
        self.choices: dict[int, str] = {}  # user_id -> "share" | "steal"
        self.resolved = False

    def other(self, user_id: int) -> discord.Member:
        return self.player2 if user_id == self.player1.id else self.player1

    @property
    def both_chose(self) -> bool:
        return self.player1.id in self.choices and self.player2.id in self.choices

    def resolve(self) -> tuple[int, int, str]:
        """Retourne (xp_joueur1, xp_joueur2, résumé_texte)."""
        c1 = self.choices[self.player1.id]
        c2 = self.choices[self.player2.id]

        if c1 == "share" and c2 == "share":
            half = self.pot // 2
            return half, half, f"Les deux joueurs ont **partagé** — chacun repart avec **{half} XP**."
        if c1 == "steal" and c2 == "steal":
            return 0, 0, "Les deux joueurs ont **volé** — personne ne repart avec de l'XP !"
        # Un partage, un vol : le voleur rafle tout
        if c1 == "steal":
            return self.pot, 0, f"{self.player1.mention} a **volé** pendant que {self.player2.mention} partageait — {self.player1.mention} repart avec **{self.pot} XP** !"
        else:
            return 0, self.pot, f"{self.player2.mention} a **volé** pendant que {self.player1.mention} partageait — {self.player2.mention} repart avec **{self.pot} XP** !"


class StealOrShareChoiceView(discord.ui.View):
    """Vue privée envoyée à un joueur pour faire son choix (partager / voler)."""

    def __init__(self, game: StealOrShareGame, player: discord.Member, on_resolve):
        super().__init__(timeout=120)
        self.game = game
        self.player = player
        self.on_resolve = on_resolve

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.player.id:
            await interaction.response.send_message("Ce choix ne t'est pas destiné.", ephemeral=True)
            return False
        return True

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        if self.player.id not in self.game.choices:
            self.game.choices[self.player.id] = "steal"  # forfait = vol par défaut
            if self.game.both_chose and not self.game.resolved:
                self.game.resolved = True
                await self.on_resolve(self.game)

    async def _choose(self, interaction: discord.Interaction, choice: str):
        if self.player.id in self.game.choices:
            await interaction.response.send_message("Tu as déjà fait ton choix.", ephemeral=True)
            return

        self.game.choices[self.player.id] = choice
        for child in self.children:
            child.disabled = True

        label = "partager 🤝" if choice == "share" else "voler 🔪"
        await interaction.response.edit_message(
            content=f"✅ Tu as choisi de **{label}**. En attente de {self.game.other(self.player.id).mention}...",
            view=self,
        )
        self.stop()

        if self.game.both_chose and not self.game.resolved:
            self.game.resolved = True
            await self.on_resolve(self.game)

    @discord.ui.button(label='Partager', style=discord.ButtonStyle.success, emoji='🤝')
    async def share(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._choose(interaction, "share")

    @discord.ui.button(label='Voler', style=discord.ButtonStyle.danger, emoji='🔪')
    async def steal(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._choose(interaction, "steal")


@bot.tree.command(name='whitelist', description="Empêche un utilisateur ou un bot d'être flag par l'anti-nuke / anti-raid")
@app_commands.describe(cible="Utilisateur ou bot à ajouter à la whitelist de sécurité")
@app_commands.default_permissions(administrator=True)
async def whitelist_cmd(interaction: discord.Interaction, cible: discord.User):
    # Accès restreint au owner : les autres admins sont refusés (et tracés)
    if not await _require_security_owner(interaction, 'whitelist'):
        return
    try:
        db.add_to_security_whitelist(str(cible.id))
        await _security_log(
            interaction.guild, "🔐 Whitelist modifiée",
            f"{interaction.user.mention} a whitelisté {cible.mention} (`{cible.id}`).",
        )
        await interaction.response.send_message(
            f"✅ {cible.mention} est maintenant whitelisté(e) et ne peut plus être flag par l'anti-nuke / anti-raid.",
            ephemeral=True,
        )
    except Exception as e:
        logger.error(f"Erreur dans /whitelist: {e}")
        if not interaction.response.is_done():
            await interaction.response.send_message("Une erreur est survenue.", ephemeral=True)


@bot.tree.command(name='unwhitelist', description="Retire un utilisateur ou un bot de la whitelist de sécurité")
@app_commands.describe(cible="Utilisateur ou bot à retirer de la whitelist de sécurité")
@app_commands.default_permissions(administrator=True)
async def unwhitelist_cmd(interaction: discord.Interaction, cible: discord.User):
    # Accès restreint au owner : les autres admins sont refusés (et tracés)
    if not await _require_security_owner(interaction, 'unwhitelist'):
        return
    try:
        removed = db.remove_from_security_whitelist(str(cible.id))
        if removed:
            await _security_log(
                interaction.guild, "🔓 Whitelist modifiée",
                f"{interaction.user.mention} a retiré {cible.mention} (`{cible.id}`) de la whitelist.",
            )
        if removed:
            await interaction.response.send_message(
                f"✅ {cible.mention} a été retiré(e) de la whitelist de sécurité.",
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                f"ℹ️ {cible.mention} n'était pas dans la whitelist de sécurité.",
                ephemeral=True,
            )
    except Exception as e:
        logger.error(f"Erreur dans /unwhitelist: {e}")
        if not interaction.response.is_done():
            await interaction.response.send_message("Une erreur est survenue.", ephemeral=True)


@bot.tree.command(name='whitelistlist', description="Affiche la liste des utilisateurs / bots whitelistés (anti-nuke / anti-raid)")
@app_commands.default_permissions(administrator=True)
async def whitelistlist_cmd(interaction: discord.Interaction):
    # Réservé au owner, comme /whitelist et /unwhitelist
    if not await _require_security_owner(interaction, 'whitelistlist'):
        return
    try:
        ids = db.get_security_whitelist()
        if not ids:
            await interaction.response.send_message("ℹ️ La whitelist de sécurité est vide.", ephemeral=True)
            return
        lines = []
        for uid in ids:
            # Mention cliquable + ID brut (utile si le compte a quitté le serveur)
            lines.append(f"• <@{uid}> (`{uid}`)")
        texte = "\n".join(lines)
        # Limite Discord pour la description d'un embed : 4096 caractères
        if len(texte) > 4000:
            texte = texte[:4000] + "\n…"
        embed = discord.Embed(
            title=f"🔐 Whitelist de sécurité ({len(ids)})",
            description=texte,
            color=0x2ECC71,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except Exception as e:
        logger.error(f"Erreur dans /whitelistlist: {e}")
        if not interaction.response.is_done():
            await interaction.response.send_message("Une erreur est survenue.", ephemeral=True)


@bot.tree.command(name='lockdown', description="Panic mode : bloque l'écriture pour @everyone sur tout le serveur")
@app_commands.default_permissions(administrator=True)
async def lockdown_cmd(interaction: discord.Interaction):
    if not await _require_security_owner(interaction, 'lockdown', allow_trusted=True):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)
    state = await panic_mode.enable(
        interaction.guild, f"Lockdown manuel par {interaction.user}", by=interaction.user.id,
    )
    if state is None:
        await interaction.followup.send("ℹ️ Le lockdown est déjà actif. `/unlockdown` pour le lever.", ephemeral=True)
        return
    await interaction.followup.send(
        f"🔒 Lockdown activé : {state.get('locked', 0)} salon(s) verrouillé(s). `/unlockdown` pour le lever.",
        ephemeral=True,
    )


@bot.tree.command(name='unlockdown', description="Lève le lockdown et rétablit les permissions d'origine")
@app_commands.default_permissions(administrator=True)
async def unlockdown_cmd(interaction: discord.Interaction):
    if not await _require_security_owner(interaction, 'unlockdown', allow_trusted=True):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)
    done = await panic_mode.disable(interaction.guild, f"Levé par {interaction.user}", by=interaction.user.id)
    if not done:
        await interaction.followup.send("ℹ️ Aucun lockdown actif.", ephemeral=True)
        return
    anti_nuke.unfreeze_snapshots(interaction.guild.id)
    await interaction.followup.send("🔓 Lockdown levé : permissions d'origine rétablies.", ephemeral=True)


@bot.tree.command(name='snapshot', description="Enregistre l'état actuel des rôles et salons (base de la restauration)")
@app_commands.default_permissions(administrator=True)
async def snapshot_cmd(interaction: discord.Interaction):
    if not await _require_security_owner(interaction, 'snapshot'):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)
    ok = await anti_nuke.maybe_snapshot(interaction.guild, force=True)
    if not ok:
        await interaction.followup.send("❌ Snapshot impossible (voir les logs).", ephemeral=True)
        return
    guild = interaction.guild
    anti_nuke.unfreeze_snapshots(guild.id)
    await _security_log(guild, "📸 Snapshot enregistré", f"Demandé par {interaction.user.mention}.")
    await interaction.followup.send(
        f"📸 Snapshot enregistré : {len(guild.channels)} salon(s), {len(guild.roles) - 1} rôle(s).", ephemeral=True,
    )


class RestoreConfirmView(discord.ui.View):
    def __init__(self, author_id: int, missing: "server_backup.MissingItems"):
        super().__init__(timeout=90)
        self.author_id = author_id
        self.missing = missing

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("Cette confirmation ne t'est pas destinée.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Restaurer", style=discord.ButtonStyle.danger, emoji="♻️")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(content="⏳ Restauration en cours… (peut prendre quelques minutes)", view=self)
        guild = interaction.guild
        report = await server_backup.restore(
            guild, self.missing, reason=f"Restauration demandée par {interaction.user}",
        )
        anti_nuke.unfreeze_snapshots(guild.id)
        await _security_log(
            guild, "♻️ Restauration manuelle",
            f"{interaction.user.mention} : {report.summary()}", color=0x2ECC71,
        )
        try:
            await interaction.edit_original_response(content=report.summary(), view=None)
        except discord.HTTPException:
            pass  # le jeton d'interaction a expiré : le résumé est dans le salon de logs
        self.stop()

    @discord.ui.button(label="Annuler", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="Restauration annulée.", view=None)
        self.stop()


@bot.tree.command(name='restore', description="Recrée les salons et rôles supprimés (d'après le dernier snapshot)")
@app_commands.default_permissions(administrator=True)
async def restore_cmd(interaction: discord.Interaction):
    if not await _require_security_owner(interaction, 'restore'):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)
    data = await server_backup.load_snapshot_data(interaction.guild.id)
    if data is None:
        await interaction.followup.send("❌ Aucun snapshot disponible. Fais `/snapshot` d'abord.", ephemeral=True)
        return
    missing = server_backup.find_missing(interaction.guild, data)
    taken_at = (data.get('current') or {}).get('taken_at', '?')
    if missing.is_empty:
        await interaction.followup.send(f"✅ Rien à restaurer (snapshot du {taken_at} UTC).", ephemeral=True)
        return
    await interaction.followup.send(
        f"Snapshot du {taken_at} UTC : éléments absents du serveur :\n{missing.describe()}\n\n"
        "Les messages d'un salon supprimé ne reviennent pas. Confirmer la restauration ?",
        view=RestoreConfirmView(interaction.user.id, missing),
        ephemeral=True,
    )


@bot.tree.command(name='stealorshare', description="Lance une partie Steal or Share entre deux joueurs pour un pot d'XP")
@app_commands.describe(joueur1='Premier joueur', joueur2='Second joueur', xp='Montant d\'XP en jeu')
@app_commands.checks.has_permissions(administrator=True)
async def stealorshare(interaction: discord.Interaction, joueur1: discord.Member, joueur2: discord.Member, xp: int):
    if xp <= 0:
        await interaction.response.send_message("Le montant d'XP doit être positif.", ephemeral=True)
        return
    if joueur1.id == joueur2.id:
        await interaction.response.send_message("Il faut deux joueurs différents.", ephemeral=True)
        return
    if joueur1.bot or joueur2.bot:
        await interaction.response.send_message("Un bot ne peut pas participer.", ephemeral=True)
        return

    game = StealOrShareGame(joueur1, joueur2, xp)
    announce_channel = interaction.channel

    async def on_resolve(game: StealOrShareGame):
        xp1, xp2, summary = game.resolve()
        guild_id_str = str(interaction.guild.id)

        for player, reward in ((game.player1, xp1), (game.player2, xp2)):
            if reward <= 0:
                continue
            try:
                current = db.get_user_xp(guild_id_str, str(player.id))
                current_xp = int(current.get('xp', 0) or 0)
                old_level = _xp_to_level(current_xp)
                new_xp = min(MAX_XP, current_xp + reward)
                db.set_user_xp(guild_id_str, str(player.id), str(player), new_xp)
                new_level = _xp_to_level(new_xp)
                if new_level > old_level:
                    await _handle_level_up(announce_channel, player, old_level, new_level, new_xp)
            except Exception:
                logger.exception("Erreur lors de la distribution des gains Steal or Share")

        try:
            await announce_channel.send(
                f"🎲 **Steal or Share — Résultat**\n{summary}"
            )
        except (discord.Forbidden, discord.HTTPException):
            pass

    view1 = StealOrShareChoiceView(game, joueur1, on_resolve)
    view2 = StealOrShareChoiceView(game, joueur2, on_resolve)

    dm_failed = []

    try:
        await joueur1.send(
            f"🎲 **Steal or Share** — face à {joueur2.mention} sur **{interaction.guild.name}**\n"
            f"Fais ton choix : partager ou voler le pot de **{xp} XP** ? (2 minutes)",
            view=view1,
        )
    except (discord.Forbidden, discord.HTTPException):
        dm_failed.append(joueur1)

    try:
        await joueur2.send(
            f"🎲 **Steal or Share** — face à {joueur1.mention} sur **{interaction.guild.name}**\n"
            f"Fais ton choix : partager ou voler le pot de **{xp} XP** ? (2 minutes)",
            view=view2,
        )
    except (discord.Forbidden, discord.HTTPException):
        dm_failed.append(joueur2)

    warning = ""
    if dm_failed:
        noms = ", ".join(p.mention for p in dm_failed)
        warning = f"\n⚠️ Impossible d'envoyer un MP à {noms} (MPs fermés) — la partie ne pourra pas se terminer normalement."

    await interaction.response.send_message(
        f"🎲 **Steal or Share** lancé par {interaction.user.mention} !\n"
        f"{joueur1.mention} vs {joueur2.mention} — pot en jeu : **{xp} XP**\n"
        f"Chaque joueur a reçu son choix en message privé. Vous avez 2 minutes pour choisir.{warning}"
    )


@bot.tree.command(name='leaderboard', description='Affiche le classement XP du serveur')
async def leaderboard_slash(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message('Cette commande doit être utilisée sur un serveur.', ephemeral=True)
        return

    await interaction.response.defer()

    try:
        guild_id = interaction.guild.id
        top_entries = await _get_cached_topxp_data(guild_id)
        if not top_entries:
            await interaction.followup.send('Aucune XP enregistrée pour le moment.')
            return

        cached = _topxp_cache.get(guild_id)
        now = datetime.datetime.utcnow()
        if cached and (now - cached[2]).total_seconds() < 600:
            cached_buf, fname, _ = cached
            cached_buf.seek(0)
            await interaction.followup.send(file=discord.File(cached_buf, filename=fname))
            return

        enriched = []
        for entry in top_entries:
            user_id = entry.get('user_id')
            member = interaction.guild.get_member(int(user_id)) if user_id and str(user_id).isdigit() else None
            enriched.append({
                **entry,
                "user_name": member.display_name if member else (entry.get('user_name') or f'ID {user_id}'),
                "avatar_url": None,
            })

        card_buf, fname = await generate_topxp_card(
            guild_name=interaction.guild.name,
            entries=enriched,
            xp_to_level_fn=_xp_to_level,
        )

        if card_buf:
            card_buf.seek(0)
            _topxp_cache[guild_id] = (card_buf, fname, now)

        if card_buf:
            await interaction.followup.send(file=discord.File(card_buf, filename=fname))
        else:
            lines = []
            for idx, entry in enumerate(enriched, start=1):
                xp_value = int(entry.get('xp', 0) or 0)
                level = _xp_to_level(xp_value)
                lines.append(f'**{idx}.** {entry["user_name"]} — Niveau {level} ({xp_value:,} XP)')
            embed = discord.Embed(
                title='🏆 Top XP du serveur',
                description='\n'.join(lines),
                color=0x5865F2
            )
            await interaction.followup.send(embed=embed)

    except Exception as e:
        logger.error(f"Erreur dans /leaderboard: {e}")
        await interaction.followup.send("Une erreur est survenue.", ephemeral=True)


@bot.tree.command(name='addxp', description='Ajoute de l\'XP à un utilisateur (ignore les limites journalières)')
@app_commands.describe(user='Utilisateur', amount='Quantité d\'XP à ajouter')
@app_commands.default_permissions(administrator=True)
async def addxp(interaction: discord.Interaction, user: discord.Member, amount: int):
    # Réservé au owner : un admin ne peut pas se donner / donner de l'XP
    if not await _require_security_owner(interaction, 'addxp'):
        return
    if amount <= 0:
        await interaction.response.send_message("La quantité d'XP doit être positive.", ephemeral=True)
        return

    guild_id = interaction.guild.id
    user_id = user.id
    guild_id_str = str(guild_id)
    user_id_str = str(user_id)

    try:
        current = db.get_user_xp(guild_id_str, user_id_str)
        current_xp = int(current.get('xp', 0) or 0)
        new_xp = min(MAX_XP, current_xp + amount)

        db.set_user_xp(guild_id_str, user_id_str, str(user), new_xp)
        await _security_log(
            interaction.guild, "📊 /addxp utilisé",
            f"{interaction.user.mention} a ajouté {amount} XP à {user.mention} (total : {new_xp}).",
        )

        new_level = _xp_to_level(new_xp)
        old_level = _xp_to_level(current_xp)

        if new_level > old_level:
            await _handle_level_up(interaction.channel, user, old_level, new_level, new_xp)

        await interaction.response.send_message(
            f"✅ {amount} XP ajoutés à {user.mention} (Total: {new_xp} XP).",
            ephemeral=True
        )
    except Exception as e:
        logger.error(f"Erreur dans /addxp: {e}")
        await interaction.response.send_message("Une erreur est survenue.", ephemeral=True)


@bot.tree.command(name='removexp', description='Retire de l\'XP à un utilisateur (minimum 0)')
@app_commands.describe(user='Utilisateur', amount='Quantité d\'XP à retirer')
@app_commands.default_permissions(administrator=True)
async def removexp(interaction: discord.Interaction, user: discord.Member, amount: int):
    # Réservé au owner
    if not await _require_security_owner(interaction, 'removexp'):
        return
    if amount <= 0:
        await interaction.response.send_message("La quantité d'XP doit être positive.", ephemeral=True)
        return

    guild_id = interaction.guild.id
    user_id = user.id
    guild_id_str = str(guild_id)
    user_id_str = str(user_id)

    try:
        current = db.get_user_xp(guild_id_str, user_id_str)
        current_xp = int(current.get('xp', 0) or 0)
        new_xp = max(0, current_xp - amount)

        db.set_user_xp(guild_id_str, user_id_str, str(user), new_xp)
        await _security_log(
            interaction.guild, "📊 /removexp utilisé",
            f"{interaction.user.mention} a retiré {amount} XP à {user.mention} (total : {new_xp}).",
        )

        old_level = _xp_to_level(current_xp)
        new_level = _xp_to_level(new_xp)

        await interaction.response.send_message(
            f"✅ {amount} XP retirés à {user.mention} (Nouveau total: {new_xp} XP).",
            ephemeral=True
        )
    except Exception as e:
        logger.error(f"Erreur dans /removexp: {e}")
        if not interaction.response.is_done():
            await interaction.response.send_message("Une erreur est survenue.", ephemeral=True)


class ResetXPConfirmView(discord.ui.View):
    """Vue de confirmation pour le reset complet de l'XP du serveur (action irréversible)."""

    def __init__(self, author_id: int, guild_id: str):
        super().__init__(timeout=30)
        self.author_id = author_id
        self.guild_id = guild_id
        self.confirmed = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "Seule la personne ayant lancé la commande peut confirmer.", ephemeral=True
            )
            return False
        return True

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True

    @discord.ui.button(label='Confirmer le reset', style=discord.ButtonStyle.danger, emoji='⚠️')
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.confirmed = True
        for child in self.children:
            child.disabled = True

        try:
            removed = db.reset_guild_xp(self.guild_id)
            _daily_xp.pop(interaction.guild.id, None)
            await _security_log(
                interaction.guild, "🧨 XP du serveur réinitialisée",
                f"{interaction.user.mention} a réinitialisé l'XP de {removed} membre(s).",
                color=0xE74C3C, dm=True,
            )
            await interaction.response.edit_message(
                content=f"✅ XP réinitialisée pour tout le serveur ({removed} membre(s) concerné(s)).",
                view=self
            )
        except Exception as e:
            logger.error(f"Erreur dans /resetxp (confirm): {e}")
            await interaction.response.edit_message(content="Une erreur est survenue.", view=self)

        self.stop()

    @discord.ui.button(label='Annuler', style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(content="❌ Reset annulé.", view=self)
        self.stop()


@bot.tree.command(name='resetxp', description="Réinitialise l'XP de TOUT le serveur (irréversible)")
@app_commands.default_permissions(administrator=True)
async def resetxp(interaction: discord.Interaction):
    # Réservé au owner : action irréversible sur tout le serveur
    if not await _require_security_owner(interaction, 'resetxp'):
        return
    guild_id_str = str(interaction.guild.id)
    view = ResetXPConfirmView(author_id=interaction.user.id, guild_id=guild_id_str)
    await interaction.response.send_message(
        "⚠️ Cette action va **réinitialiser l'XP de tous les membres** de ce serveur. "
        "Cette opération est **irréversible**. Confirmer ?",
        view=view,
        ephemeral=True
    )


@bot.event
async def on_ready():
    global _role_view_added
    _ensure_background_tasks()
    await bot.change_presence(status=discord.Status.invisible)
    logger.info('%s est connecté!', bot.user)

    # Correction des indentations pour les tâches en arrière-plan
    bot.loop.create_task(reset_daily_xp())
    bot.loop.create_task(update_top1_xp_role())
    bot.loop.create_task(update_topxp_cache())
    bot.loop.create_task(voice_xp_loop(bot, db, _xp_to_level, _handle_level_up, MAX_XP, _quest_voice_tick))

    # Correction de la boucle for (Ligne 965 qui bloquait tout)
    for guild in bot.guilds:
        missing = [
            f"Niveau {lvl} (ID {rid})"
            for lvl, rid in LEVEL_ROLES.items()
            if guild.get_role(rid) is None
        ]
        if missing:
            logger.warning("Rôles de niveau introuvables dans '%s' : %s", guild.name, ", ".join(missing))
        else:
            logger.info("Tous les rôles de niveau sont présents dans '%s'.", guild.name)

    # Sécurité : reconstitue les compteurs anti-nuke (via le journal d'audit) et vérifie la hiérarchie du bot
    for guild in bot.guilds:
        try:
            await anti_nuke.warm_up(guild)
            await anti_nuke.run_hierarchy_check(guild)
            await panic_mode.restore_state(guild)  # lockdown encore actif avant le redémarrage ?
        except Exception:
            logger.exception("Vérifications de sécurité au démarrage impossibles sur '%s'", guild.name)
    anti_nuke.start_snapshot_loop()  # snapshots réguliers des rôles / salons (restauration après attaque)

    try:
        synced = await bot.tree.sync()
        logger.info("Slash commands synchronisées : %d commandes.", len(synced))
    except Exception:
        pass

    if not _role_view_added:
        bot.add_view(_get_roles_view())
        _role_view_added = True

    try:
        await _send_roles_message(source="on_ready")
    except Exception:
        pass


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    guild = message.guild
    if guild is None:
        return
    if isinstance(message.author, discord.Member) and not _is_privileged_member(message.author):
        lowered_content = message.content.lower()
        blocked_links = _extract_blocked_links(message.content)
        contains_invite = bool(DISCORD_INVITE_REGEX.search(lowered_content))
        blacklist_words = bot.blacklist_words.get(guild.id, set())
        contains_blacklisted = any(word in lowered_content for word in blacklist_words)

        if blocked_links or contains_invite or contains_blacklisted:
            try:
                await message.delete()
            except (discord.Forbidden, discord.HTTPException):
                pass
            else:
                if contains_blacklisted:
                    try:
                        await message.channel.send(
                            f"{message.author.mention} ton message a été supprimé (mot blacklisté).",
                            delete_after=6,
                        )
                        await message.author.timeout(datetime.timedelta(seconds=60), reason="Utilisation d'un mot blacklisté")
                    except (discord.Forbidden, discord.HTTPException):
                        pass
                else:
                    try:
                        await message.channel.send(
                            f"{message.author.mention} les liens web et invitations Discord sont bloqués ici.",
                            delete_after=6,
                        )
                    except (discord.Forbidden, discord.HTTPException):
                        pass
                db.log_event(
                    'moderation', 'info', 'Message supprimé automatiquement',
                    user_id=str(message.author.id), user_name=str(message.author),
                    channel_id=str(message.channel.id), guild_id=str(guild.id),
                )
                return

    await _grant_message_xp(message)
    await _track_quest_message(message)
    await bot.process_commands(message)
    slow_mode_manager.handle_message(message)
    await quiz.handle_answer(message)

    trap_word = bot.trap_words.get(guild.id)
    if trap_word and trap_word in message.content.lower():
        bot.trap_words.pop(guild.id, None)
        if not isinstance(message.author, discord.Member):
            return
        try:
            await message.author.timeout(datetime.timedelta(minutes=10), reason=f"Trap déclenché: {trap_word}")
            await message.channel.send(f"🪤 {message.author.mention} a déclenché le trap et prend 10 minutes.")
        except (discord.Forbidden, discord.HTTPException):
            pass


@bot.event
async def on_reaction_add(reaction: discord.Reaction, user: discord.User | discord.Member):
    if isinstance(user, discord.User):
        if reaction.message.guild is None:
            return
        try:
            user = await reaction.message.guild.fetch_member(user.id)
        except (discord.NotFound, discord.HTTPException):
            return
    await _grant_reaction_xp(reaction, user)


@bot.event
async def on_member_join(member: discord.Member):
    try:
        db.log_event('member', 'info', 'Nouveau membre',
                     user_id=str(member.id), user_name=str(member), guild_id=str(member.guild.id))
        anti_raid.handle_member_join(member)
    except Exception:
        logger.exception("Erreur dans on_member_join (anti-raid)")
    if member.bot:
        # Un bot n'est accepté que s'il est ajouté par un utilisateur de confiance
        try:
            await anti_nuke.handle_bot_add(member)
        except Exception:
            logger.exception("Erreur anti-nuke (ajout de bot)")


@bot.event
async def on_member_remove(member: discord.Member):
    try:
        db.log_event('member', 'info', 'Membre parti',
                     user_id=str(member.id), user_name=str(member), guild_id=str(member.guild.id))
    except Exception:
        pass
    # Détecte les expulsions en masse (le journal d'audit distingue kick / départ volontaire)
    try:
        await anti_nuke.handle_kick(member)
    except Exception:
        logger.exception("Erreur anti-nuke (expulsion)")


@bot.event
async def on_guild_channel_create(channel):
    try:
        await anti_nuke.handle_channel_create(channel)
    except Exception:
        logger.exception("Erreur anti-nuke (création de salon)")


@bot.event
async def on_guild_emojis_update(guild, before, after):
    try:
        await anti_nuke.handle_emojis_update(guild, before, after)
    except Exception:
        logger.exception("Erreur anti-nuke (emojis)")


@bot.event
async def on_guild_stickers_update(guild, before, after):
    try:
        await anti_nuke.handle_emojis_update(guild, before, after, stickers=True)
    except Exception:
        logger.exception("Erreur anti-nuke (stickers)")


@bot.event
async def on_raw_bulk_message_delete(payload):
    try:
        guild = bot.get_guild(payload.guild_id) if payload.guild_id else None
        if guild is not None:
            await anti_nuke.handle_bulk_delete(guild)
    except Exception:
        logger.exception("Erreur anti-nuke (suppression de messages en masse)")


@bot.event
async def on_guild_channel_delete(channel):
    try:
        await anti_nuke.handle_channel_delete(channel)
    except Exception:
        logger.exception("Erreur anti-nuke (suppression de salon)")


@bot.event
async def on_guild_role_create(role):
    try:
        await anti_nuke.handle_role_create(role)
    except Exception:
        logger.exception("Erreur anti-nuke (création de rôle)")


@bot.event
async def on_guild_role_delete(role):
    try:
        await anti_nuke.handle_role_delete(role)
    except Exception:
        logger.exception("Erreur anti-nuke (suppression de rôle)")


@bot.event
async def on_guild_role_update(before, after):
    try:
        await anti_nuke.handle_role_update(before, after)
    except Exception:
        logger.exception("Erreur anti-nuke (modification de rôle)")


@bot.event
async def on_member_update(before, after):
    try:
        await anti_nuke.handle_member_update(before, after)
    except Exception:
        logger.exception("Erreur anti-nuke (modification de membre)")


@bot.event
async def on_guild_update(before, after):
    try:
        await anti_nuke.handle_guild_update(before, after)
    except Exception:
        logger.exception("Erreur anti-nuke (modification du serveur)")


@bot.event
async def on_member_ban(guild, user):
    try:
        await anti_nuke.handle_ban(guild, user)
    except Exception:
        logger.exception("Erreur anti-nuke (ban)")


@bot.event
async def on_webhooks_update(channel):
    try:
        await anti_nuke.handle_webhook_create(channel)
    except Exception:
        logger.exception("Erreur anti-nuke (webhook)")


@bot.event
async def on_guild_channel_update(before, after):
    try:
        await anti_nuke.handle_channel_update(before, after)
    except Exception:
        logger.exception("Erreur anti-nuke (modification de salon)")


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
    if isinstance(error, commands.CommandNotFound):
        return
    try:
        logger.error('Error: %s', error)
    except Exception:
        pass


@bot.command(name='ping')
async def ping(ctx: commands.Context):
    await ctx.send(f'Pong! {round(bot.latency * 1000)}ms')


@bot.command(name='syncroles')
@commands.has_permissions(manage_roles=True)
async def sync_roles_cmd(ctx: commands.Context):
    if ctx.guild is None:
        return
    status_msg = await ctx.send("🔄 Synchronisation globale des rôles de niveau en cours...")
    count = 0
    for member in ctx.guild.members:
        if member.bot:
            continue
        entry = db.get_user_xp(str(ctx.guild.id), str(member.id))
        xp_value = int(entry.get('xp', 0) or 0)
        cur_level = _xp_to_level(xp_value)
        await _sync_level_roles_hardcoded(member, cur_level)
        count += 1
    await status_msg.edit(content=f"✅ Synchronisation terminée ! {count} membres mis à jour.")


@bot.command(name='blacklist')
async def blacklist_cmd(ctx: commands.Context):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return
    blacklist_words = bot.blacklist_words.get(ctx.guild.id, set())
    if not blacklist_words:
        embed = discord.Embed(title="📋 Liste des mots blacklistés",
                              description="Aucun mot blacklisté pour le moment.", color=0x5865F2)
        await ctx.send(embed=embed)
        return
    words_text = '\n'.join([f"• `{w}`" for w in sorted(blacklist_words)])
    embed = discord.Embed(
        title="📋 Liste des mots blacklistés",
        description=f"**Total:** {len(blacklist_words)} mot(s)\n\n{words_text}",
        color=0x5865F2,
    )
    await ctx.send(embed=embed)


@bot.command(name='rewards')
async def rewards_cmd(ctx: commands.Context):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return

    lines = []
    for level_threshold in sorted(LEVEL_ROLES.keys()):
        role_id = LEVEL_ROLES[level_threshold]
        role_obj = ctx.guild.get_role(role_id)
        if role_obj:
            lines.append(f"**Niveau {level_threshold}** → {role_obj.mention}")
        else:
            lines.append(f"**Niveau {level_threshold}** → <rôle introuvable ID {role_id}>")

    embed = discord.Embed(
        title="🏆 Récompenses de niveau XP",
        description="\n".join(lines),
        color=0x5865F2,
    )
    embed.set_footer(
        text=(
            f"Gagne de l'XP en envoyant des messages (+{XP_PER_MESSAGE} XP/msg, "
            f"cooldown {XP_COOLDOWN_SECONDS}s) et en recevant des réactions "
            f"(+{XP_PER_REACTION} XP/réaction).\n"
            f"Limite journalière: {DAILY_XP_CAP} XP (réduction de 75% après {DAILY_XP_THRESHOLD} XP)."
        )
    )
    if ctx.guild.icon:
        embed.set_thumbnail(url=ctx.guild.icon.url)
    await ctx.send(embed=embed)


@bot.command(name='xp')
async def xp_command_prefix(ctx: commands.Context, member: Optional[discord.Member] = None):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return

    target = member or ctx.author
    entry = db.get_user_xp(str(ctx.guild.id), str(target.id))
    xp_value = int(entry.get('xp', 0) or 0)
    level = _xp_to_level(xp_value)
    progress, required = _xp_in_current_level(xp_value)

    rank, total_members = _get_user_rank(ctx.guild.id, target.id)
    daily_xp = _get_daily_xp(ctx.guild.id, target.id)

    try:
        card_buf, fname = await generate_xp_card(
            member_name=target.display_name,
            avatar_url=str(target.display_avatar.url),
            level=level,
            xp_total=xp_value,
            xp_progress=progress,
            xp_required=required,
            rank=rank,
            total_members=total_members,
        )
        if card_buf:
            card_buf.seek(0)
            await ctx.send(file=discord.File(card_buf, filename=fname))
        else:
            progress_bar = _build_progress_bar(1, 1) if level >= MAX_LEVEL else _build_progress_bar(progress, required)
            rank_txt = f" | #{rank}/{total_members}" if rank else ""
            await ctx.send(
                f"**{target.display_name}** — Niveau {level}{rank_txt} | {xp_value} XP total\n"
                f"XP aujourd'hui: {daily_xp}/{DAILY_XP_CAP}\n"
                f"{progress_bar}"
            )
    except Exception:
        progress_bar = _build_progress_bar(1, 1) if level >= MAX_LEVEL else _build_progress_bar(progress, required)
        rank_txt = f" | #{rank}/{total_members}" if rank else ""
        await ctx.send(
            f"**{target.display_name}** — Niveau {level}{rank_txt} | {xp_value} XP total\n"
            f"XP aujourd'hui: {daily_xp}/{DAILY_XP_CAP}\n"
            f"{progress_bar}"
        )


@bot.command(name='quests')
async def quests_cmd(ctx: commands.Context):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return
    if not isinstance(ctx.author, discord.Member):
        return

    quests = _get_user_quests(ctx.guild.id, ctx.author.id)

    lines = []
    for quest in quests:
        emoji = QUEST_TYPE_EMOJIS.get(quest["type"], "📌")
        if quest["completed"]:
            lines.append(f"{emoji} ~~{quest['label']}~~ ✅ — **{quest['reward']} XP** (terminée)")
        else:
            bar = _build_progress_bar(quest["progress"], quest["target"])
            lines.append(
                f"{emoji} **{quest['label']}**\n"
                f"{bar} ({quest['progress']}/{quest['target']}) — récompense : **{quest['reward']} XP**"
            )

    embed = discord.Embed(
        title=f"📜 Quêtes journalières de {ctx.author.display_name}",
        description="\n\n".join(lines),
        color=0x5865F2,
    )
    embed.set_footer(text="Les quêtes se renouvellent chaque jour à minuit UTC.")
    if ctx.author.display_avatar:
        embed.set_thumbnail(url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command(name='reactlb')
async def reactlb(ctx: commands.Context):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return

    loop = asyncio.get_event_loop()
    entries = await loop.run_in_executor(None, lambda: _get_top_reactions(ctx.guild.id))
    if not entries:
        await ctx.send("Aucune réaction enregistrée pour le moment.")
        return

    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for idx, row in enumerate(entries):
        user_id = row.get("user_id")
        count = int(row.get("count") or 0)
        member = ctx.guild.get_member(int(user_id)) if user_id and str(user_id).isdigit() else None
        name = member.display_name if member else (row.get("user_name") or f"ID {user_id}")
        prefix = medals[idx] if idx < 3 else f"**{idx + 1}.**"
        s = "s" if count > 1 else ""
        lines.append(f"{prefix} {name} — **{count}** réaction{s} reçue{s}")

    embed = discord.Embed(
        title="💬 Classement des réactions reçues",
        description="\n".join(lines),
        color=0x5865F2,
    )
    embed.set_footer(text="Données persistées — le compteur ne se remet pas à zéro au redémarrage.")
    await ctx.send(embed=embed)


@bot.command(name='securitycheck')
@commands.has_permissions(administrator=True)
async def security_check(ctx: commands.Context):
    if ctx.guild is None:
        await ctx.send('Cette commande doit être utilisée sur un serveur.')
        return
    nuke_cfg = anti_nuke.config or {}
    raid_cfg = anti_raid.config or {}
    checks = [
        ("Anti-nuke activé", bool(nuke_cfg)),
        ("Anti-raid activé", bool(raid_cfg)),
        ("Seuil suppression salons", int(nuke_cfg.get('channelDeleteLimit', 3)) > 0),
        ("Seuil suppression rôles", int(nuke_cfg.get('roleDeleteLimit', 5)) > 0),
        ("Protection bot nuke", bool(nuke_cfg.get('protectBots', True))),
        ("Seuil global anti-nuke", int(nuke_cfg.get('globalActionLimit', 4)) > 0),
        ("Seuil joins raid", int(raid_cfg.get('joinThreshold', 10)) > 0),
        ("Âge min compte (jours)", int(raid_cfg.get('accountAgeDays', 7)) >= 1),
    ]
    lines = [f"{'✅' if ok else '⚠️'} {label}" for label, ok in checks]
    lines.append(f"• Action punitive anti-nuke: `{nuke_cfg.get('punitiveAction', 'strip')}`")
    lines.append(f"• Action bot nuke: `{nuke_cfg.get('botPunitiveAction', 'ban')}` dès `{nuke_cfg.get('botActionLimit', 1)}` action")
    lines.append(f"• Lockdown auto anti-raid: `{raid_cfg.get('lockdownOnRaid', True)}`")
    lines.append(f"• Kick comptes récents: `{raid_cfg.get('kickYoungAccounts', False)}`")
    lines.append(f"• Fenêtre lente : `{nuke_cfg.get('slowWindow', 900)} s` (seuils ×`{nuke_cfg.get('slowLimitMultiplier', 3)}`)")
    lines.append(f"• Protection des permissions critiques : `{nuke_cfg.get('protectCriticalPerms', True)}`")
    lines.append(f"• Blocage de l'ajout de bots : `{nuke_cfg.get('blockBotAdd', True)}`")
    log_channel = nuke_cfg.get('logChannelId') or os.getenv('SECURITY_LOG_CHANNEL_ID', '')
    lines.append(f"• Salon d'alertes : `{log_channel or 'non configuré (alertes en MP au owner)'}`")
    lines.append(f"• Panic mode auto sur nuke : `{nuke_cfg.get('panicOnNuke', True)}` — restauration auto : `{nuke_cfg.get('autoRestore', True)}`")
    lines.append(f"• Lockdown actif : `{'oui' if panic_mode.is_active(ctx.guild.id) else 'non'}`")
    snapshot_data = await server_backup.load_snapshot_data(ctx.guild.id)
    if snapshot_data:
        lines.append(f"• Dernier snapshot : `{(snapshot_data.get('current') or {}).get('taken_at', '?')} UTC`"
                     + (" (gelé)" if anti_nuke.is_snapshot_frozen(ctx.guild.id) else ""))
    else:
        lines.append("⚠️ Aucun snapshot : fais `/snapshot` (nécessaire pour la restauration).")
    problems = check_bot_hierarchy(ctx.guild)
    if problems:
        lines.extend(f"⚠️ {problem}" for problem in problems)
    else:
        lines.append("✅ Hiérarchie et permissions du bot OK")
    embed = discord.Embed(
        title="🛡️ Vérification sécurité anti-nuke / anti-raid",
        description='\n'.join(lines)[:4000],
        color=0x2ecc71,
    )
    await ctx.send(embed=embed)


@bot.command(name='giverole')
async def give_role_cmd(ctx: commands.Context, role: discord.Role):
    """Donne un rôle à tous les membres mentionnés dans le salon (historique complet). Réservé au owner."""
    if ctx.guild is None:
        return
    if not _is_security_owner(ctx.author.id, ctx.guild):
        await _security_log(
            ctx.guild, "⛔ Tentative de commande réservée au owner",
            f"{ctx.author.mention} (`{ctx.author.id}`) a tenté `!giverole {role.name}`.",
            color=0xE74C3C, dm=True,
        )
        await ctx.send("⛔ Commande réservée au propriétaire du serveur.")
        return
    me = ctx.guild.me
    if role.is_default() or role.managed or role >= me.top_role:
        await ctx.send(
            "❌ Impossible d'attribuer ce rôle (rôle @everyone, rôle géré par une intégration, "
            "ou placé au-dessus de mon rôle)."
        )
        return

    status_msg = await ctx.send("🔎 Analyse de l'historique du salon en cours...")

    mentioned_ids: set[int] = set()
    scanned = 0
    async for message in ctx.channel.history(limit=None):
        scanned += 1
        for user in message.mentions:
            if user.bot:
                continue
            mentioned_ids.add(user.id)

    added = already = absent = failed = 0
    total = len(mentioned_ids)
    await status_msg.edit(
        content=f"⏳ {scanned} messages analysés, {total} membre(s) mentionné(s). Attribution de {role.mention}..."
    )

    for user_id in mentioned_ids:
        member = ctx.guild.get_member(user_id)
        if member is None:
            absent += 1
            continue
        if member.bot:
            continue
        if role in member.roles:
            already += 1
            continue
        try:
            await member.add_roles(role, reason=f"!giverole par {ctx.author}")
            added += 1
        except (discord.Forbidden, discord.HTTPException):
            failed += 1
        await asyncio.sleep(0.5)

    await _security_log(
        ctx.guild, "🎭 !giverole exécuté",
        f"{ctx.author.mention} a donné {role.mention} à {added} membre(s) ({failed} échec(s)).",
    )
    await status_msg.edit(
        content=(
            f"✅ Terminé pour {role.mention} — **{added}** ajouté(s), "
            f"**{already}** déjà présent(s), **{absent}** absent(s) du serveur, "
            f"**{failed}** échec(s) sur {total} membre(s) mentionné(s)."
        ),
        allowed_mentions=discord.AllowedMentions.none(),
    )


@bot.tree.command(name='help', description='Liste des commandes disponibles pour les utilisateurs')
async def help_user(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 Guide de l'utilisateur",
        description="Voici les commandes que vous pouvez utiliser sur le serveur :",
        color=0x5865F2,
    )
    embed.add_field(
        name="✨ Expérience",
        value=(
            "`/xp [membre]` — Voir son niveau et son XP\n"
            "`/leaderboard` — Voir le classement XP du serveur\n"
            "`/hidelevel` — Cacher ou afficher ton rôle de niveau\n"
            "`!xp [membre]` — Alias préfixe (image seule)\n"
            "`!rewards` — Voir tous les rôles de récompense XP\n"
            "`!reactlb` — Classement des réactions reçues\n"
            "`!quests` — Voir tes 3 quêtes journalières et leur progression"
        ),
        inline=False,
    )
    embed.add_field(
        name="🧠 Quiz",
        value=(
            "`/points [membre]` — Voir ses points au quiz\n"
            "`/classement` — Classement du quiz"
        ),
        inline=False,
    )
    embed.add_field(
        name="⚙️ Utilitaires",
        value=(
            "`!ping` — Vérifier la latence du bot\n"
            "`!blacklist` — Voir les mots interdits sur le serveur"
        ),
        inline=False,
    )
    embed.add_field(
        name="📊 Système XP",
        value=(
            f"Limite journalière: **{DAILY_XP_CAP} XP**\n"
            f"Réduction de 75% après **{DAILY_XP_THRESHOLD} XP**"
        ),
        inline=False,
    )
    embed.set_footer(text=f"Uptime : {uptime()}")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name='helpadmin', description='Liste des commandes réservées à l\'administration')
@app_commands.checks.has_permissions(administrator=True)
async def help_admin(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛡️ Panneau d'Administration",
        description="Commandes de gestion et de modération :",
        color=0xFF0000,
    )
    embed.add_field(
        name="🔨 Modération",
        value=(
            "`/purge [n]` — Nettoyer les messages et verrouiller le salon\n"
            "`/unpurge` — Rouvre un salon verrouillé\n"
            "`/trap [mot]` — Poser un mot piège (timeout 10 min)"
        ),
        inline=False,
    )
    embed.add_field(
        name="🚫 Blacklist",
        value=(
            "`/addblacklist [mot]` — Bloquer un mot automatiquement\n"
            "`/removeblacklist [mot]` — Débloquer un mot"
        ),
        inline=False,
    )
    embed.add_field(
        name="📊 Système XP (Admin)",
        value=(
            "`/addxp [user] [amount]` — 🔒 Owner : ajoute de l'XP (ignore les limites)\n"
            "`/removexp [user] [amount]` — 🔒 Owner : retire de l'XP (min 0)\n"
            "`/resetxp` — 🔒 Owner : réinitialise l'XP de tout le serveur (irréversible)\n"
            "`/stealorshare [joueur1] [joueur2] [xp]` — Lance un mini-jeu Steal or Share\n"
            "`!syncroles` — Synchronise les rôles de niveau\n"
            "`/setup_roles` — Relancer l'embed de sélection des rôles"
        ),
        inline=False,
    )
    embed.add_field(
        name="🛡️ Sécurité",
        value=(
            "`!securitycheck` — Vérifier la config Anti-Nuke / Anti-Raid"
        ),
        inline=False,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name='xp', description='Affiche votre niveau et votre XP')
@app_commands.describe(membre='Membre dont vous voulez voir le profil XP')
async def xp_slash(interaction: discord.Interaction, membre: Optional[discord.Member] = None):
    if interaction.guild is None:
        await interaction.response.send_message('Cette commande doit être utilisée sur un serveur.', ephemeral=True)
        return

    await interaction.response.defer()

    target = membre or interaction.user
    entry = db.get_user_xp(str(interaction.guild.id), str(target.id))
    xp_value = int(entry.get('xp', 0) or 0)
    level = _xp_to_level(xp_value)
    progress, required = _xp_in_current_level(xp_value)

    rank, total_members = _get_user_rank(interaction.guild.id, target.id)
    daily_xp = _get_daily_xp(interaction.guild.id, target.id)

    try:
        card_buf, fname = await generate_xp_card(
            member_name=target.display_name,
            avatar_url=str(target.display_avatar.url),
            level=level,
            xp_total=xp_value,
            xp_progress=progress,
            xp_required=required,
            rank=rank,
            total_members=total_members,
        )
        if card_buf:
            card_buf.seek(0)
            await interaction.followup.send(file=discord.File(card_buf, filename=fname))
        else:
            progress_bar = _build_progress_bar(1, 1) if level >= MAX_LEVEL else _build_progress_bar(progress, required)
            rank_txt = f" | #{rank}/{total_members}" if rank else ""
            await interaction.followup.send(
                f"**{target.display_name}** — Niveau {level}{rank_txt} | {xp_value} XP total\n"
                f"XP aujourd'hui: {daily_xp}/{DAILY_XP_CAP}\n"
                f"{progress_bar}"
            )
    except Exception:
        progress_bar = _build_progress_bar(1, 1) if level >= MAX_LEVEL else _build_progress_bar(progress, required)
        rank_txt = f" | #{rank}/{total_members}" if rank else ""
        await interaction.followup.send(
            f"**{target.display_name}** — Niveau {level}{rank_txt} | {xp_value} XP total\n"
            f"XP aujourd'hui: {daily_xp}/{DAILY_XP_CAP}\n"
            f"{progress_bar}"
        )


@bot.tree.command(name='hidelevel', description='Cache ou affiche votre rôle de niveau XP')
async def hidelevel_slash(interaction: discord.Interaction):
    if interaction.guild is None or not isinstance(interaction.user, discord.Member):
        await interaction.response.send_message('Cette commande doit être utilisée sur un serveur.', ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    guild = interaction.guild
    member = interaction.user
    now_hidden = db.toggle_level_hidden(str(guild.id), str(member.id))

    # Applique tout de suite le changement (retire ou remet le rôle du palier actuel)
    entry = db.get_user_xp(str(guild.id), str(member.id))
    level = _xp_to_level(int(entry.get('xp', 0) or 0))
    await _sync_level_roles_hardcoded(member, level)

    if now_hidden:
        msg = "🙈 Ton rôle de niveau est maintenant **caché**. Ton XP et ton niveau continuent de compter. Relance `/hidelevel` pour le réafficher."
    else:
        msg = "👁️ Ton rôle de niveau est de nouveau **visible**."
    await interaction.followup.send(msg, ephemeral=True)


def run_bot():
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        logger.error('ERREUR: Token Discord non trouvé!')
        return
    bot.run(token)


if __name__ == '__main__':
    run_bot()
