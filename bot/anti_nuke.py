import asyncio
import datetime
import logging
import time
from collections import OrderedDict, defaultdict
from dataclasses import dataclass
from typing import Any, Optional

import discord
from discord import AuditLogAction

from bot import server_backup
from bot.panic import PanicMode
from bot.security_alerts import (
    CRITICAL_PERMISSIONS_MASK,
    check_bot_hierarchy,
    critical_permission_names,
    send_security_alert,
)
from bot.trust_levels import is_trusted, is_security_whitelisted

logger = logging.getLogger(__name__)

# Type d'action surveillée -> actions du journal d'audit correspondantes
ACTION_AUDIT_MAP: dict[str, tuple[AuditLogAction, ...]] = {
    'channel_delete': (AuditLogAction.channel_delete,),
    'role_delete': (AuditLogAction.role_delete,),
    'ban': (AuditLogAction.ban,),
    'webhook': (AuditLogAction.webhook_create,),
    'channel_update': (
        AuditLogAction.overwrite_create,
        AuditLogAction.overwrite_update,
        AuditLogAction.overwrite_delete,
    ),
    'role_create': (AuditLogAction.role_create,),
    'kick': (AuditLogAction.kick,),
    'guild_update': (AuditLogAction.guild_update,),
    'channel_create': (AuditLogAction.channel_create,),
    'emoji_delete': (AuditLogAction.emoji_delete, AuditLogAction.sticker_delete),
    'bulk_delete': (AuditLogAction.message_bulk_delete,),
    'prune': (AuditLogAction.member_prune,),
}

# Actions que les AUTRES bots font légitimement (tickets, purge...) : la règle « 1 action = sanction »
# des bots ne s'y applique pas, les seuils normaux s'appliquent.
LENIENT_FOR_BOTS = {'channel_create', 'role_create', 'guild_update', 'bulk_delete'}

# Actions qui modifient la structure du serveur : elles déclenchent / gèlent les snapshots
STRUCTURAL_ACTIONS = {'channel_delete', 'role_delete', 'channel_create', 'role_create', 'channel_update'}

SNAPSHOT_FREEZE_SECONDS = 1800        # après une action non autorisée
SNAPSHOT_FREEZE_ATTACK_SECONDS = 7200  # après une sanction anti-nuke

ACTION_LABELS: dict[str, str] = {
    'channel_delete': 'suppressions de salons',
    'role_delete': 'suppressions de rôles',
    'ban': 'bans',
    'webhook': 'créations de webhooks',
    'channel_update': 'modifications de permissions de salons',
    'role_create': 'créations de rôles',
    'kick': 'expulsions',
    'guild_update': 'modifications du serveur',
    'channel_create': 'créations de salons',
    'emoji_delete': "suppressions d'emojis / stickers",
    'bulk_delete': 'suppressions de messages en masse',
    'prune': 'prunes de membres',
    'critical_perm': 'attributions de permissions critiques',
    '__global__': 'actions sensibles (toutes catégories)',
}


@dataclass
class _Tracked:
    """Résultat du suivi d'une action : entrée d'audit, auteur, exemption et sanction éventuelle."""
    entry: discord.AuditLogEntry
    executor: discord.abc.User
    exempt: bool
    tripped: bool = False


class AntiNuke:
    def __init__(self, bot: discord.Client, config: dict[str, Any], panic: Optional[PanicMode] = None):
        self.bot = bot
        self.panic = panic or PanicMode(bot)
        self.action_buckets: dict[int, dict[int, dict[str, list[datetime.datetime]]]] = defaultdict(
            lambda: defaultdict(lambda: defaultdict(list))
        )
        # Entrées d'audit déjà traitées (évite les doubles comptages et les mauvaises attributions)
        self._seen_entries: OrderedDict[int, None] = OrderedDict()
        self._warmed_guilds: set[int] = set()
        self._last_problems: dict[int, str] = {}
        self._hierarchy_tasks: dict[int, asyncio.Task] = {}
        self._snapshot_frozen_until: dict[int, float] = {}
        self._snapshot_tasks: dict[int, asyncio.Task] = {}
        self._background_tasks: set[asyncio.Task] = set()
        self._snapshot_loop_started = False
        self.update_config(config)

    # ------------------------------------------------------------------ config

    def update_config(self, config: dict[str, Any]) -> None:
        self.config = (config or {}).get('nuke', {})
        self.panic.alert_config = self.config

    @staticmethod
    def _to_int(value: Any, fallback: int) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return fallback

    def _time_window(self) -> int:
        return self._to_int((self.config or {}).get('timeWindow') or (self.config or {}).get('time_window'), 30)

    def _slow_window(self) -> int:
        """Fenêtre longue : détecte les nuke « au goutte-à-goutte » (toujours >= fenêtre courte)."""
        return max(self._time_window(), self._to_int((self.config or {}).get('slowWindow'), 900))

    def _fast_limits(self) -> dict[str, int]:
        conf = self.config or {}
        return {
            'channel_delete': self._to_int(conf.get('channelDeleteLimit'), 3),
            'role_delete': self._to_int(conf.get('roleDeleteLimit'), 5),
            'ban': self._to_int(conf.get('banLimit'), 10),
            'webhook': self._to_int(conf.get('webhookCreateLimit'), 3),
            'channel_update': self._to_int(conf.get('channelUpdateLimit', conf.get('channelDeleteLimit')), 3),
            'role_create': self._to_int(conf.get('roleCreateLimit'), 3),
            'kick': self._to_int(conf.get('kickLimit'), 3),
            'guild_update': self._to_int(conf.get('guildUpdateLimit'), 3),
            'critical_perm': self._to_int(conf.get('criticalPermLimit'), 2),
            'channel_create': self._to_int(conf.get('channelCreateLimit'), 6),
            'emoji_delete': self._to_int(conf.get('emojiDeleteLimit'), 5),
            'bulk_delete': self._to_int(conf.get('bulkDeleteLimit'), 3),
            'prune': self._to_int(conf.get('pruneLimit'), 1),
        }

    async def _alert(self, guild: discord.Guild, title: str, description: str, **kwargs: Any) -> bool:
        return await send_security_alert(guild, title, description, config=self.config, **kwargs)

    # ------------------------------------------------------------------ audit log

    def _remember_entry(self, entry_id: int) -> None:
        self._seen_entries[entry_id] = None
        while len(self._seen_entries) > 1000:
            self._seen_entries.popitem(last=False)

    @staticmethod
    def _to_naive_utc(moment: Optional[datetime.datetime]) -> datetime.datetime:
        if moment is None:
            return datetime.datetime.utcnow()
        if moment.tzinfo is not None:
            moment = moment.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return moment

    @classmethod
    def _is_recent_audit_entry(cls, entry: discord.AuditLogEntry, max_age_seconds: int) -> bool:
        created_at = getattr(entry, 'created_at', None)
        if created_at is None:
            return True
        return (datetime.datetime.utcnow() - cls._to_naive_utc(created_at)).total_seconds() <= max_age_seconds

    async def _find_audit_entry(
        self,
        guild: discord.Guild,
        actions: tuple[AuditLogAction, ...],
        target_id: Optional[int],
        max_age: int,
        retries: int = 1,
        initial_delay: float = 0.0,
    ) -> Optional[discord.AuditLogEntry]:
        """Cherche une entrée d'audit récente, non traitée, qui vise bien la cible donnée."""
        if initial_delay:
            await asyncio.sleep(initial_delay)
        for attempt in range(retries + 1):
            for action in actions:
                try:
                    async for entry in guild.audit_logs(limit=10, action=action):
                        if not self._is_recent_audit_entry(entry, max_age):
                            break  # les entrées sont triées de la plus récente à la plus ancienne
                        if entry.id in self._seen_entries:
                            continue
                        if target_id is not None:
                            entry_target_id = getattr(entry.target, 'id', None)
                            if entry_target_id is None or int(entry_target_id) != int(target_id):
                                continue
                        return entry
                except discord.Forbidden:
                    logger.warning(
                        "Anti-nuke : accès au journal d'audit refusé sur '%s' (permission « Voir les logs du serveur » manquante).",
                        guild.name,
                    )
                    return None
                except Exception as exc:
                    logger.warning("Anti-nuke : lecture du journal d'audit impossible : %s", exc)
            if attempt < retries:
                await asyncio.sleep(1.0)  # le journal d'audit peut avoir un léger retard
        return None

    # ------------------------------------------------------------------ exemptions

    def _is_exempt(self, executor: discord.abc.User, guild: discord.Guild) -> bool:
        if self.bot.user and executor.id == self.bot.user.id:
            return True
        if is_security_whitelisted(executor.id):
            return True
        conf = self.config or {}
        is_bot_executor = bool(getattr(executor, 'bot', False))
        protect_bots = bool(conf.get('protectBots', True))
        if not is_bot_executor or not protect_bots:
            if is_trusted(str(executor.id), guild, allow_owner=conf.get('allowOwner', True)):
                return True
        return False

    # ------------------------------------------------------------------ comptage

    def _bump_bucket(
        self,
        guild_id: int,
        executor_id: int,
        action_type: str,
        timestamp: datetime.datetime,
        now: datetime.datetime,
    ) -> tuple[int, int]:
        """Ajoute une action et retourne (nombre dans la fenêtre courte, nombre dans la fenêtre longue)."""
        bucket = self.action_buckets[guild_id][executor_id][action_type]
        bucket.append(timestamp)
        slow_window = self._slow_window()
        fresh = [ts for ts in bucket if (now - ts).total_seconds() <= slow_window]
        self.action_buckets[guild_id][executor_id][action_type] = fresh
        fast_window = self._time_window()
        fast_count = sum(1 for ts in fresh if (now - ts).total_seconds() <= fast_window)
        return fast_count, len(fresh)

    def _trip_reasons(
        self,
        action_type: str,
        fast_count: int,
        slow_count: int,
        global_fast: int,
        global_slow: int,
        bot_mode: bool,
    ) -> list[str]:
        conf = self.config or {}
        multiplier = max(1, self._to_int(conf.get('slowLimitMultiplier'), 3))
        bot_limit = max(1, self._to_int(conf.get('botActionLimit'), 1))

        fast_limit = self._fast_limits().get(action_type, 0)
        slow_limit = fast_limit * multiplier if fast_limit else 0
        global_fast_limit = self._to_int(conf.get('globalActionLimit'), 4)
        global_slow_limit = self._to_int(conf.get('slowGlobalLimit'), 12)
        if bot_mode:
            fast_limit = min(fast_limit or bot_limit, bot_limit)
            slow_limit = min(slow_limit or bot_limit, bot_limit)
            global_fast_limit = min(global_fast_limit, bot_limit)
            global_slow_limit = min(global_slow_limit, bot_limit)

        fast_w = self._time_window()
        slow_w = self._slow_window()
        label = ACTION_LABELS.get(action_type, action_type)
        reasons: list[str] = []
        if fast_limit and fast_count >= fast_limit:
            reasons.append(f"{fast_count}/{fast_limit} {label} en {fast_w} s")
        if slow_limit and slow_count >= slow_limit:
            reasons.append(f"{slow_count}/{slow_limit} {label} en {max(1, slow_w // 60)} min")
        if global_fast_limit and global_fast >= global_fast_limit:
            reasons.append(f"{global_fast}/{global_fast_limit} actions sensibles en {fast_w} s")
        if global_slow_limit and global_slow >= global_slow_limit:
            reasons.append(f"{global_slow}/{global_slow_limit} actions sensibles en {max(1, slow_w // 60)} min")
        return reasons

    async def _track(
        self,
        guild: discord.Guild,
        action_type: str,
        actions: tuple[AuditLogAction, ...],
        target_id: Optional[int] = None,
        *,
        retries: int = 1,
        initial_delay: float = 0.0,
    ) -> Optional[_Tracked]:
        """Retrouve l'auteur d'une action, la compte, et sanctionne si un seuil est dépassé."""
        conf = self.config or {}
        max_age = self._to_int(conf.get('auditLogMaxAge'), 15)
        entry = await self._find_audit_entry(guild, actions, target_id, max_age, retries, initial_delay)
        if entry is None:
            return None
        self._remember_entry(entry.id)
        executor = entry.user
        if executor is None:
            return None
        if self._is_exempt(executor, guild):
            if action_type in STRUCTURAL_ACTIONS:
                # Changement légitime de la structure : on remet le snapshot à jour dans quelques instants
                self._schedule_snapshot(guild)
            return _Tracked(entry, executor, exempt=True)

        if action_type in STRUCTURAL_ACTIONS:
            # Auteur non autorisé : on gèle les snapshots pour ne pas photographier un serveur saccagé
            self._freeze_snapshots(guild.id, SNAPSHOT_FREEZE_SECONDS)

        now = datetime.datetime.utcnow()
        timestamp = min(self._to_naive_utc(getattr(entry, 'created_at', None)), now)
        fast_count, slow_count = self._bump_bucket(guild.id, executor.id, action_type, timestamp, now)
        global_fast, global_slow = self._bump_bucket(guild.id, executor.id, '__global__', timestamp, now)

        is_bot_executor = bool(getattr(executor, 'bot', False))
        bot_mode = is_bot_executor and bool(conf.get('protectBots', True)) and action_type not in LENIENT_FOR_BOTS
        reasons = self._trip_reasons(action_type, fast_count, slow_count, global_fast, global_slow, bot_mode)
        if not reasons:
            return _Tracked(entry, executor, exempt=False, tripped=False)

        await self._punish(guild, executor, is_bot_executor, reasons)
        self.action_buckets[guild.id][executor.id].clear()
        self._freeze_snapshots(guild.id, SNAPSHOT_FREEZE_ATTACK_SECONDS)

        # Panic mode : on verrouille le serveur pendant qu'on rétablit la situation
        if conf.get('panicOnNuke', True):
            try:
                await self.panic.enable(guild, "Anti-nuke : " + " ; ".join(reasons), by=executor.id)
            except Exception:
                logger.exception("Panic mode impossible à activer")
        # Restauration automatique de ce que l'auteur a détruit (en tâche de fond)
        if conf.get('autoRestore', True):
            self._spawn(self._auto_restore(guild, executor.id))
        return _Tracked(entry, executor, exempt=False, tripped=True)

    # ------------------------------------------------------------------ sanctions

    async def _punish(
        self,
        guild: discord.Guild,
        executor: discord.abc.User,
        bot_executor: bool,
        reasons: list[str],
    ) -> None:
        member = guild.get_member(executor.id)
        if member is None:
            try:
                member = await guild.fetch_member(executor.id)
            except Exception:
                member = None

        reason_text = "\n".join(f"• {reason}" for reason in reasons)
        action = (self.config or {}).get('botPunitiveAction' if bot_executor else 'punitiveAction', 'ban' if bot_executor else 'strip')

        if member is None:
            # L'auteur a quitté le serveur : on peut quand même le bannir par ID si c'est la sanction prévue
            detail = "L'auteur n'est plus sur le serveur."
            if action == 'ban':
                try:
                    await guild.ban(discord.Object(id=executor.id), reason='Anti-nuke protection (auteur parti)')
                    detail = "L'auteur avait quitté le serveur : banni par ID."
                except Exception as exc:
                    detail += f" Bannissement par ID impossible ({exc})."
            await self._alert(
                guild,
                "🚨 Anti-nuke déclenché",
                f"Auteur : <@{executor.id}> (`{executor.id}`)\n{reason_text}\n\n{detail}",
                ping_owner=True,
            )
            return

        success, detail = await self._apply_punishment(guild, member, bot_executor=bot_executor)
        await self._alert(
            guild,
            "🚨 Anti-nuke déclenché" if success else "❌ Anti-nuke : SANCTION IMPOSSIBLE",
            f"Auteur : {member.mention} (`{member.id}`){' — BOT' if bot_executor else ''}\n{reason_text}\n\n{detail}",
            ping_owner=True,
        )

    async def _apply_punishment(
        self,
        guild: discord.Guild,
        executor: discord.Member,
        bot_executor: bool = False,
    ) -> tuple[bool, str]:
        """Applique la sanction. Retourne (au moins une sanction appliquée, détail lisible)."""
        conf = self.config or {}
        action = conf.get('botPunitiveAction', 'ban') if bot_executor else conf.get('punitiveAction', 'strip')

        me = guild.me
        if me is not None and executor.id != guild.owner_id and executor.top_role >= me.top_role:
            return False, (
                "⛔ Le rôle de cet utilisateur est au-dessus (ou égal) à celui du bot : "
                "impossible de le sanctionner. Place le rôle du bot au-dessus de tous les admins."
            )

        done: list[str] = []
        errors: list[str] = []

        if action == 'ban':
            try:
                await guild.ban(
                    executor,
                    reason='Anti-nuke protection: bot executor' if bot_executor else 'Anti-nuke protection',
                )
                return True, "✅ Utilisateur banni."
            except Exception as exc:
                errors.append(f"bannissement : {exc}")
            if bot_executor:
                try:
                    await executor.kick(reason='Anti-nuke protection: bot executor')
                    return True, "✅ Bot expulsé (le bannissement a échoué)."
                except Exception as exc:
                    errors.append(f"expulsion : {exc}")

        try:
            roles_to_remove = [r for r in executor.roles if not r.is_default() and not r.managed]
            if roles_to_remove:
                await executor.remove_roles(*roles_to_remove, reason='Anti-nuke protection')
                done.append(f"{len(roles_to_remove)} rôle(s) retiré(s)")
        except Exception as exc:
            errors.append(f"retrait des rôles : {exc}")

        if not bot_executor:
            try:
                await executor.timeout(datetime.timedelta(hours=1), reason='Anti-nuke protection')
                done.append("exclusion temporaire de 1 h")
            except Exception as exc:
                errors.append(f"exclusion temporaire : {exc}")

        lines = []
        if done:
            lines.append("✅ " + ", ".join(done) + ".")
        if errors:
            lines.append("⚠️ Échecs : " + " ; ".join(errors) + ".")
        if not lines:
            lines.append("⚠️ Aucune sanction n'a pu être appliquée.")
        return bool(done), "\n".join(lines)

    # ------------------------------------------------------------------ handlers : suppressions / bans / etc.

    async def handle_channel_delete(self, channel: discord.abc.GuildChannel):
        await self._track(channel.guild, 'channel_delete', ACTION_AUDIT_MAP['channel_delete'], target_id=channel.id)

    async def handle_role_delete(self, role: discord.Role):
        await self._track(role.guild, 'role_delete', ACTION_AUDIT_MAP['role_delete'], target_id=role.id)

    async def handle_ban(self, guild: discord.Guild, user: Optional[discord.abc.User] = None):
        target_id = user.id if user is not None else None
        await self._track(guild, 'ban', ACTION_AUDIT_MAP['ban'], target_id=target_id)

    async def handle_webhook_create(self, channel: discord.abc.GuildChannel):
        await self._track(channel.guild, 'webhook', ACTION_AUDIT_MAP['webhook'])

    async def handle_channel_update(self, before: discord.abc.GuildChannel, after: discord.abc.GuildChannel):
        if before.permissions_synced == after.permissions_synced and before.overwrites == after.overwrites:
            return
        await self._track(after.guild, 'channel_update', ACTION_AUDIT_MAP['channel_update'], target_id=after.id)

    async def handle_kick(self, member: discord.Member):
        """Appelé sur chaque départ : ne compte que s'il s'agit d'une expulsion ou d'un prune (journal d'audit)."""
        tracked = await self._track(
            member.guild, 'kick', ACTION_AUDIT_MAP['kick'], target_id=member.id,
            retries=0, initial_delay=0.8,
        )
        if tracked is None:
            # Pas une expulsion : peut-être un prune (une seule entrée d'audit pour tous les membres retirés)
            await self._track(member.guild, 'prune', ACTION_AUDIT_MAP['prune'], retries=0)

    async def handle_channel_create(self, channel: discord.abc.GuildChannel):
        await self._track(channel.guild, 'channel_create', ACTION_AUDIT_MAP['channel_create'], target_id=channel.id)

    async def handle_emojis_update(self, guild: discord.Guild, before, after, *, stickers: bool = False):
        """Suppression d'emojis / de stickers (le nuke classique les efface aussi)."""
        action = AuditLogAction.sticker_delete if stickers else AuditLogAction.emoji_delete
        after_ids = {item.id for item in after}
        for item in before:
            if item.id not in after_ids:
                await self._track(guild, 'emoji_delete', (action,), target_id=item.id)

    async def handle_bulk_delete(self, guild: discord.Guild):
        await self._track(guild, 'bulk_delete', ACTION_AUDIT_MAP['bulk_delete'])

    async def handle_guild_update(self, before: discord.Guild, after: discord.Guild):
        await self._track(after, 'guild_update', ACTION_AUDIT_MAP['guild_update'])

    # ------------------------------------------------------------------ handlers : rôles et permissions critiques

    async def handle_role_create(self, role: discord.Role):
        guild = role.guild
        tracked = await self._track(guild, 'role_create', ACTION_AUDIT_MAP['role_create'], target_id=role.id)
        if tracked is None or tracked.exempt or role.managed:
            return
        if not (self.config or {}).get('protectCriticalPerms', True):
            return
        critical = role.permissions.value & CRITICAL_PERMISSIONS_MASK
        if not critical:
            return
        try:
            await role.edit(
                permissions=discord.Permissions(role.permissions.value & ~CRITICAL_PERMISSIONS_MASK),
                reason='Anti-nuke : permissions critiques retirées (créateur non autorisé)',
            )
            result = "✅ Permissions critiques retirées du rôle."
        except Exception as exc:
            result = f"❌ Impossible de retirer les permissions : {exc}"
        await self._alert(
            guild,
            "🛡️ Rôle créé avec des permissions critiques",
            f"Rôle : {role.mention} — permissions : {', '.join(critical_permission_names(critical))}\n"
            f"Créé par : <@{tracked.executor.id}> (`{tracked.executor.id}`)\n{result}",
            ping_owner=True,
        )

    async def handle_role_update(self, before: discord.Role, after: discord.Role):
        guild = after.guild
        me = guild.me

        # (a) Hiérarchie / permissions du rôle du bot ou d'un rôle dangereux modifié
        if before.position != after.position or before.permissions != after.permissions:
            touches_bot = me is not None and any(r.id == after.id for r in me.roles)
            if touches_bot or (after.permissions.value & CRITICAL_PERMISSIONS_MASK):
                self._schedule_hierarchy_check(guild)

        # (b) Permissions critiques gagnées par le rôle
        if not (self.config or {}).get('protectCriticalPerms', True):
            return
        gained = (after.permissions.value & ~before.permissions.value) & CRITICAL_PERMISSIONS_MASK
        if not gained:
            return
        tracked = await self._track(
            guild, 'critical_perm', (AuditLogAction.role_update,), target_id=after.id,
        )
        if tracked is None:
            await self._alert(
                guild,
                "⚠️ Permissions critiques ajoutées à un rôle (auteur introuvable)",
                f"Rôle : {after.mention} — permissions : {', '.join(critical_permission_names(gained))}\n"
                "Le journal d'audit n'a pas permis d'identifier l'auteur : rien n'a été annulé.",
                ping_owner=True,
            )
            return
        if tracked.exempt:
            return
        try:
            await after.edit(
                permissions=discord.Permissions(after.permissions.value & ~gained),
                reason='Anti-nuke : permissions critiques annulées (auteur non autorisé)',
            )
            result = "✅ Modification annulée."
        except Exception as exc:
            result = f"❌ Impossible d'annuler (hiérarchie ?) : {exc}"
        await self._alert(
            guild,
            "🛡️ Permissions critiques ajoutées à un rôle",
            f"Rôle : {after.mention} — permissions : {', '.join(critical_permission_names(gained))}\n"
            f"Auteur : <@{tracked.executor.id}> (`{tracked.executor.id}`)\n{result}",
            ping_owner=True,
        )

    async def handle_member_update(self, before: discord.Member, after: discord.Member):
        guild = after.guild

        # (a) Protection du bot : on prévient si on lui retire un rôle
        if self.bot.user and after.id == self.bot.user.id:
            after_ids = {r.id for r in after.roles}
            removed = [r for r in before.roles if r.id not in after_ids]
            if removed:
                await self._alert(
                    guild,
                    "⚠️ Des rôles ont été retirés au bot",
                    "Rôles retirés : " + ", ".join(r.name for r in removed)
                    + "\nVérifie que le bot garde bien un rôle au-dessus de tous les admins.",
                    ping_owner=True,
                )
                self._schedule_hierarchy_check(guild)
            return

        # (b) Attribution d'un rôle qui contient des permissions critiques
        if not (self.config or {}).get('protectCriticalPerms', True):
            return
        before_ids = {r.id for r in before.roles}
        added = [
            r for r in after.roles
            if r.id not in before_ids and not r.managed and (r.permissions.value & CRITICAL_PERMISSIONS_MASK)
        ]
        if not added:
            return
        tracked = await self._track(
            guild, 'critical_perm', (AuditLogAction.member_role_update,), target_id=after.id,
        )
        names = ", ".join(r.name for r in added)
        if tracked is None:
            await self._alert(
                guild,
                "⚠️ Rôle critique attribué (auteur introuvable)",
                f"Membre : {after.mention} — rôle(s) : {names}\nAucune action automatique n'a été prise.",
                ping_owner=True,
            )
            return
        if tracked.exempt:
            return
        try:
            await after.remove_roles(*added, reason='Anti-nuke : rôle critique attribué par un auteur non autorisé')
            result = "✅ Rôle(s) retiré(s)."
        except Exception as exc:
            result = f"❌ Impossible de retirer le rôle (hiérarchie ?) : {exc}"
        await self._alert(
            guild,
            "🛡️ Rôle critique attribué",
            f"Membre : {after.mention} — rôle(s) : {names}\n"
            f"Auteur : <@{tracked.executor.id}> (`{tracked.executor.id}`)\n{result}",
            ping_owner=True,
        )

    # ------------------------------------------------------------------ handler : ajout de bot

    async def handle_bot_add(self, member: discord.Member):
        """Un bot n'est accepté que s'il est ajouté par un utilisateur de confiance (ou s'il est whitelisté)."""
        if not member.bot or (self.bot.user and member.id == self.bot.user.id):
            return
        conf = self.config or {}
        if not conf.get('blockBotAdd', True):
            return
        if is_security_whitelisted(member.id):
            return
        guild = member.guild
        max_age = self._to_int(conf.get('auditLogMaxAge'), 15)
        entry = await self._find_audit_entry(guild, (AuditLogAction.bot_add,), member.id, max_age)
        if entry is not None:
            self._remember_entry(entry.id)
        executor = entry.user if entry is not None else None

        if executor is None:
            await self._alert(
                guild,
                "⚠️ Bot ajouté (auteur introuvable)",
                f"Bot : {member.mention} (`{member.id}`)\nImpossible d'identifier qui l'a ajouté : le bot n'a pas été expulsé.",
                ping_owner=True,
            )
            return
        if self._is_exempt(executor, guild):
            return
        try:
            await member.kick(reason='Anti-nuke : bot ajouté par un utilisateur non autorisé')
            result = "✅ Bot expulsé."
        except Exception as exc:
            result = f"❌ Impossible d'expulser le bot : {exc}"
        await self._alert(
            guild,
            "🛡️ Ajout de bot bloqué",
            f"Bot : {member.mention} (`{member.id}`)\nAjouté par : <@{executor.id}> (`{executor.id}`)\n{result}\n"
            "Pour autoriser ce bot : `/whitelist` sur le bot, puis relance l'invitation.",
            ping_owner=True,
        )

    # ------------------------------------------------------------------ hiérarchie du bot

    def _schedule_hierarchy_check(self, guild: discord.Guild) -> None:
        """Planifie (avec délai, un seul à la fois) une revérification de la hiérarchie du bot."""
        task = self._hierarchy_tasks.get(guild.id)
        if task is not None and not task.done():
            return

        async def _later() -> None:
            await asyncio.sleep(5)
            try:
                await self.run_hierarchy_check(guild)
            except Exception:
                logger.exception("Vérification de la hiérarchie du bot impossible")

        self._hierarchy_tasks[guild.id] = asyncio.create_task(_later())

    async def run_hierarchy_check(self, guild: discord.Guild, *, force: bool = False) -> list[str]:
        """Vérifie permissions + hiérarchie du bot. N'alerte que si le problème change (ou si force)."""
        problems = check_bot_hierarchy(guild)
        signature = "\n".join(problems)
        last = self._last_problems.get(guild.id, '')
        if problems and (force or signature != last):
            self._last_problems[guild.id] = signature
            await self._alert(
                guild,
                "⚠️ Le bot ne peut pas protéger correctement le serveur",
                "\n".join(f"• {problem}" for problem in problems)
                + "\n\n👉 Paramètres du serveur → Rôles : glisse le rôle du bot juste sous le tien, "
                  "au-dessus de tous les autres rôles qui ont des pouvoirs.",
                ping_owner=True,
            )
        elif not problems and last:
            self._last_problems[guild.id] = ''
            await self._alert(
                guild,
                "✅ Hiérarchie du bot corrigée",
                "Le bot a de nouveau les permissions et la hiérarchie nécessaires.",
                color=0x2ECC71,
                dm_owner_fallback=False,
            )
        elif not problems:
            self._last_problems[guild.id] = ''
        return problems

    # ------------------------------------------------------------------ tâches de fond

    def _spawn(self, coro) -> None:
        task = asyncio.create_task(coro)
        self._background_tasks.add(task)

        def _done(finished: asyncio.Task) -> None:
            self._background_tasks.discard(finished)
            if not finished.cancelled() and finished.exception() is not None:
                logger.error("Tâche de sécurité en échec", exc_info=finished.exception())

        task.add_done_callback(_done)

    # ------------------------------------------------------------------ snapshots

    def _freeze_snapshots(self, guild_id: int, seconds: int) -> None:
        until = time.monotonic() + seconds
        if until > self._snapshot_frozen_until.get(guild_id, 0):
            self._snapshot_frozen_until[guild_id] = until

    def unfreeze_snapshots(self, guild_id: int) -> None:
        """À appeler quand le owner a repris la main (fin de lockdown, restauration terminée)."""
        self._snapshot_frozen_until.pop(guild_id, None)

    def is_snapshot_frozen(self, guild_id: int) -> bool:
        return time.monotonic() < self._snapshot_frozen_until.get(guild_id, 0)

    async def maybe_snapshot(self, guild: discord.Guild, *, force: bool = False) -> bool:
        """Prend un snapshot, sauf en plein lockdown ou juste après une action non autorisée."""
        if not force and (self.panic.is_active(guild.id) or self.is_snapshot_frozen(guild.id)):
            return False
        try:
            return await server_backup.save_snapshot(guild)
        except Exception:
            logger.exception("Snapshot impossible sur '%s'", guild.name)
            return False

    def _schedule_snapshot(self, guild: discord.Guild, delay: float = 90.0) -> None:
        task = self._snapshot_tasks.get(guild.id)
        if task is not None and not task.done():
            return

        async def _later() -> None:
            await asyncio.sleep(delay)
            await self.maybe_snapshot(guild)

        self._snapshot_tasks[guild.id] = asyncio.create_task(_later())

    def start_snapshot_loop(self) -> None:
        """Snapshot périodique de tous les serveurs (une seule boucle, même si on_ready est rappelé)."""
        if self._snapshot_loop_started:
            return
        self._snapshot_loop_started = True

        async def _loop() -> None:
            await self.bot.wait_until_ready()
            while not self.bot.is_closed():
                for guild in list(self.bot.guilds):
                    await self.maybe_snapshot(guild)
                interval = max(5, self._to_int((self.config or {}).get('snapshotIntervalMinutes'), 20))
                await asyncio.sleep(interval * 60)

        self._spawn(_loop())

    # ------------------------------------------------------------------ restauration automatique

    async def _collect_destroyed(self, guild: discord.Guild, executor_id: int) -> tuple[set[int], set[int]]:
        """Identifiants des salons / rôles supprimés par cet auteur dans la fenêtre longue."""
        now = datetime.datetime.utcnow()
        window = self._slow_window()
        channel_ids: set[int] = set()
        role_ids: set[int] = set()
        for action, store in ((AuditLogAction.channel_delete, channel_ids), (AuditLogAction.role_delete, role_ids)):
            try:
                async for entry in guild.audit_logs(limit=100, action=action):
                    timestamp = self._to_naive_utc(getattr(entry, 'created_at', None))
                    if (now - timestamp).total_seconds() > window:
                        break
                    target_id = getattr(entry.target, 'id', None)
                    if entry.user is not None and entry.user.id == executor_id and target_id is not None:
                        store.add(int(target_id))
            except Exception as exc:
                logger.warning("Anti-nuke : lecture des suppressions impossible : %s", exc)
        return channel_ids, role_ids

    async def _auto_restore(self, guild: discord.Guild, executor_id: int) -> None:
        """Recrée ce que l'auteur sanctionné a détruit, d'après le dernier snapshot."""
        channel_ids, role_ids = await self._collect_destroyed(guild, executor_id)
        if not channel_ids and not role_ids:
            return
        data = await server_backup.load_snapshot_data(guild.id)
        if data is None:
            await self._alert(
                guild,
                "⚠️ Restauration impossible",
                f"{len(channel_ids)} salon(s) et {len(role_ids)} rôle(s) ont été supprimés, "
                "mais aucun snapshot n'existe. Fais `/snapshot` régulièrement.",
                ping_owner=True,
            )
            return
        missing = server_backup.find_missing(
            guild, data, role_ids=role_ids, channel_ids=channel_ids, use_previous=True,
        )
        if missing.is_empty:
            await self._alert(
                guild,
                "⚠️ Rien à restaurer automatiquement",
                f"{len(channel_ids)} salon(s) et {len(role_ids)} rôle(s) supprimés par l'auteur, "
                "mais aucun n'est présent dans le snapshot (créés trop récemment ?).",
                ping_owner=True,
            )
            return
        report = await server_backup.restore(guild, missing, reason="Anti-nuke : restauration automatique")
        await self._alert(
            guild,
            "♻️ Restauration automatique",
            f"{missing.describe()}\n\n{report.summary()}",
            color=0x2ECC71 if not report.failures else 0xF39C12,
            ping_owner=True,
        )

    # ------------------------------------------------------------------ démarrage

    async def warm_up(self, guild: discord.Guild) -> None:
        """Reconstitue les compteurs à partir du journal d'audit : un redémarrage / redéploiement
        ne remet plus les compteurs à zéro. Ne déclenche aucune sanction."""
        if guild.id in self._warmed_guilds:
            return
        self._warmed_guilds.add(guild.id)
        now = datetime.datetime.utcnow()
        slow_window = self._slow_window()
        restored = 0
        for action_type, actions in ACTION_AUDIT_MAP.items():
            for action in actions:
                try:
                    async for entry in guild.audit_logs(limit=100, action=action):
                        timestamp = self._to_naive_utc(getattr(entry, 'created_at', None))
                        if (now - timestamp).total_seconds() > slow_window:
                            break
                        executor = entry.user
                        if executor is None or self._is_exempt(executor, guild):
                            continue
                        if entry.id in self._seen_entries:
                            continue
                        self._remember_entry(entry.id)
                        buckets = self.action_buckets[guild.id][executor.id]
                        buckets[action_type].append(timestamp)
                        buckets['__global__'].append(timestamp)
                        restored += 1
                        if action_type in STRUCTURAL_ACTIONS and (now - timestamp).total_seconds() <= SNAPSHOT_FREEZE_SECONDS:
                            self._freeze_snapshots(guild.id, SNAPSHOT_FREEZE_SECONDS)
                except discord.Forbidden:
                    logger.warning("Anti-nuke : warm-up impossible sur '%s' (journal d'audit inaccessible).", guild.name)
                    return
                except Exception as exc:
                    logger.warning("Anti-nuke : warm-up partiel sur '%s' : %s", guild.name, exc)
        logger.info("Anti-nuke : %d action(s) récente(s) restaurée(s) depuis le journal d'audit de '%s'.", restored, guild.name)
