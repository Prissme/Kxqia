"""Quiz de culture générale (français / anglais) : points, indice, classement.

Plusieurs salons peuvent avoir leur quiz actif en même temps, sur un même serveur.
"""

import asyncio
import json
import logging
import random
import re
import unicodedata
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.card_generator import generate_quiz_card
from bot.quiz_questions import HARD_QUESTIONS, QUESTIONS
from bot.quiz_questions_en import HARD_QUESTIONS_EN, QUESTIONS_EN

logger = logging.getLogger(__name__)

QUIZ_INTERVAL_MINUTES = 1.5  # une question toutes les 1 min 30
POINTS_PER_ANSWER = 10
HARD_POINTS = 30
HARD_CHANCE = 0.2  # probabilité qu'une question soit très difficile
ANSWER_TIMEOUT_SECONDS = 30
HINT_AT_SECONDS = 15  # l'indice apparaît à mi-parcours
DELETE_DELAY_SECONDS = 15  # après une bonne réponse
TIMEOUT_DELETE_DELAY_SECONDS = 10  # après « personne n'a trouvé »

BANKS = {
    "fr": (QUESTIONS, HARD_QUESTIONS),
    "en": (QUESTIONS_EN, HARD_QUESTIONS_EN),
}

TEXT = {
    "fr": {
        "title": "🧠 Question de culture générale",
        "title_hard": "🔥 Question très difficile",
        "body": "Réponds juste en dessous, en français ! Tu as **{s} secondes**.",
        "footer": "+{p} points pour la première bonne réponse",
        "hint": "💡 Indice",
        "win": "🎉 Ouais, bravo {m}, c'était bien **{a}** ! Tu gagnes **+{p} points** (total : **{t}**).",
        "win_error": "🎉 Ouais, bravo {m}, c'était bien **{a}** ! ⚠️ Impossible d'enregistrer tes points pour le moment.",
        "timeout": "⏰ Personne n'a trouvé ! La réponse était **{a}**.",
        "started": "✅ Quiz lancé ici en **français** : une question toutes les {n} minutes.",
        "stopped": "🛑 Quiz arrêté dans ce salon.",
        "stopped_all": "🛑 Quiz arrêté dans **{n}** salon(s).",
        "not_running": "ℹ️ Aucun quiz n'est lancé dans ce salon.",
        "start_error": "❌ Impossible de lancer le quiz (permissions du bot ou Supabase).",
        "stop_error": "❌ Impossible d'arrêter le quiz (Supabase).",
        "unavailable": "❌ Points indisponibles pour le moment.",
        "my_points": "🧠 {m} a **{p} points** (#{r} sur {n}).",
        "no_points": "🧠 {m} n'a pas encore de points.",
        "board": "🏆 Classement du quiz",
        "board_empty": "Personne n'a encore de points.",
        "pts": "points",
    },
    "en": {
        "title": "🧠 General knowledge question",
        "title_hard": "🔥 Very hard question",
        "body": "Just type your answer below, in English! You have **{s} seconds**.",
        "footer": "+{p} points for the first correct answer",
        "hint": "💡 Hint",
        "win": "🎉 Yes, well done {m}, it was **{a}**! You win **+{p} points** (total: **{t}**).",
        "win_error": "🎉 Yes, well done {m}, it was **{a}**! ⚠️ Couldn't save your points right now.",
        "timeout": "⏰ Nobody found it! The answer was **{a}**.",
        "started": "✅ Quiz started here in **English**: one question every {n} minutes.",
        "stopped": "🛑 Quiz stopped in this channel.",
        "stopped_all": "🛑 Quiz stopped in **{n}** channel(s).",
        "not_running": "ℹ️ No quiz is running in this channel.",
        "start_error": "❌ Couldn't start the quiz (bot permissions or Supabase).",
        "stop_error": "❌ Couldn't stop the quiz (Supabase).",
        "unavailable": "❌ Points are unavailable right now.",
        "my_points": "🧠 {m} has **{p} points** (#{r} of {n}).",
        "no_points": "🧠 {m} has no points yet.",
        "board": "🏆 Quiz leaderboard",
        "board_empty": "Nobody has any points yet.",
        "pts": "points",
    },
}

_PREFIXES = re.compile(
    r"^(?:(?:je (?:pense|crois|dirais) (?:que )?)|(?:c ?est )|(?:la reponse est )|"
    r"(?:il s ?agit d(?:e |u )?)|(?:i (?:think|guess) (?:it ?s |it is |that it ?s )?)|(?:it ?s )|(?:it is )|"
    r"(?:the answer is )|(?:le |la |les |l |un |une |en |au |a |an |the ))+"
)


def normalize(text: str) -> str:
    """Minuscules, sans accents, ponctuation, articles ni « c'est » / « it's »."""
    text = text.lower().replace("œ", "oe")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())
    return _PREFIXES.sub("", text)


def _distance(a: str, b: str) -> int:
    """Distance d'édition (une inversion de deux lettres compte pour une faute)."""
    rows = [list(range(len(b) + 1))]
    for i, ca in enumerate(a, 1):
        row = [i]
        for j, cb in enumerate(b, 1):
            cost = min(rows[i - 1][j] + 1, row[j - 1] + 1, rows[i - 1][j - 1] + (ca != cb))
            if i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                cost = min(cost, rows[i - 2][j - 2] + 1)
            row.append(cost)
        rows.append(row)
    return rows[-1][-1]


def is_correct(guess: str, answer: str, aliases: tuple[str, ...] = ()) -> bool:
    guess = normalize(guess)
    if not guess:
        return False
    for expected in map(normalize, (answer, *aliases)):
        if guess.replace(" ", "") == expected.replace(" ", ""):
            return True
        # Aucune faute tolérée sur les nombres, formules et mots très courts
        if any(c.isdigit() for c in expected) or len(expected) <= 4:
            continue
        if _distance(guess, expected) <= (1 if len(expected) <= 7 else 2):
            return True
    return False


def make_hint(answer: str) -> Optional[str]:
    """Première et dernière lettre (ou chiffre) visibles ; None si moins de 3 caractères."""
    chars = [c for c in answer if c.isalnum()]
    if len(chars) < 3:
        return None
    first = next(i for i, c in enumerate(answer) if c.isalnum())
    last = max(i for i, c in enumerate(answer) if c.isalnum())
    words, current = [], []
    for i, c in enumerate(answer):
        if c.isspace():
            if current:
                words.append(" ".join(current))
                current = []
        elif c.isalnum():
            current.append(c if i in (first, last) else "_")
        else:
            current.append(c)
    if current:
        words.append(" ".join(current))
    return " / ".join(words)


# ── Stockage (table `config` existante, une clé par serveur) ────────────────
def _read(key: str) -> Optional[object]:
    """Contrairement à db.get_kv, lève une erreur si Supabase est injoignable
    (pour ne jamais écraser les points avec un classement vide)."""
    from database.supabase_client import get_supabase

    client = get_supabase()
    if not client:
        raise RuntimeError("Supabase indisponible")
    rows = client.table("config").select("value").eq("key", key).limit(1).execute().data
    if not rows:
        return None
    value = rows[0]["value"]
    return json.loads(value) if isinstance(value, str) else value


def _write(key: str, value: object) -> None:
    from database.supabase_client import get_supabase

    client = get_supabase()
    if not client:
        raise RuntimeError("Supabase indisponible")
    client.table("config").upsert({"key": key, "value": value}, on_conflict="key").execute()


def _entry(raw: object) -> dict:
    """Ancien format : un simple id de salon (français)."""
    return raw if isinstance(raw, dict) else {"channel": raw, "lang": "fr"}


def _entries(raw: object) -> list[dict]:
    """Liste des salons d'un serveur. Accepte le nouveau format (liste) et les anciens
    (un id de salon, ou un seul {channel, lang})."""
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else [raw]
    return [_entry(item) for item in items]


LANG_CHOICES = [
    app_commands.Choice(name="Français", value="fr"),
    app_commands.Choice(name="English", value="en"),
]


class Quiz(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.channels: Optional[dict[str, list[dict]]] = None  # guild_id -> [{channel, lang}, ...]
        self.active: dict[int, dict] = {}  # channel_id -> question en cours
        self.decks: dict[tuple[str, bool], list[tuple]] = {}
        self.lock = asyncio.Lock()
        self._tasks: set[asyncio.Task] = set()

    async def cog_load(self) -> None:
        self.ask_loop.start()

    async def cog_unload(self) -> None:
        self.ask_loop.cancel()

    async def _load_channels(self) -> dict[str, list[dict]]:
        if self.channels is None:
            raw = await asyncio.to_thread(_read, "quiz_channels") or {}
            self.channels = {guild: _entries(value) for guild, value in raw.items()}
        return self.channels

    def _next_question(self, lang: str) -> tuple:
        # On épuise toute la banque avant de répéter une question
        hard = random.random() < HARD_CHANCE
        deck = self.decks.setdefault((lang, hard), [])
        if not deck:
            bank = BANKS[lang][1 if hard else 0]
            deck.extend(random.sample(bank, len(bank)))
        return (*deck.pop(), hard)

    @staticmethod
    async def _delete(*messages: Optional[discord.Message]) -> None:
        for message in messages:
            if message is None:
                continue
            try:
                await message.delete()
            except discord.HTTPException:
                pass

    def _spawn(self, coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        self._tasks.add(task)  # garde une référence jusqu'à la fin
        task.add_done_callback(self._tasks.discard)
        return task

    def _drop(self, channel_id: int) -> Optional[dict]:
        current = self.active.pop(channel_id, None)
        if current:
            current["timer"].cancel()
        return current

    async def ask(self, channel: discord.abc.Messageable, lang: str = "fr") -> None:
        previous = self._drop(channel.id)
        if previous:
            await self._delete(previous["message"])
        t = TEXT[lang]
        question, answer, aliases, hard = self._next_question(lang)
        points = HARD_POINTS if hard else POINTS_PER_ANSWER
        embed = discord.Embed(
            title=t["title_hard"] if hard else t["title"],
            description=t["body"].format(s=ANSWER_TIMEOUT_SECONDS),
            color=0xE74C3C if hard else 0x5865F2,
        )
        embed.set_footer(text=t["footer"].format(p=points))
        try:
            image, filename = await generate_quiz_card(question, hard, lang)
            embed.set_image(url=f"attachment://{filename}")
            message = await channel.send(embed=embed, file=discord.File(image, filename=filename))
        except Exception:
            logger.exception("Quiz : image impossible, envoi en texte")
            embed.set_image(url=None)
            embed.description = f"**{question}**\n\n{embed.description}"
            message = await channel.send(embed=embed)
        current = {
            "answer": answer, "aliases": aliases, "message": message,
            "points": points, "lang": lang, "embed": embed,
        }
        self.active[channel.id] = current
        current["timer"] = self._spawn(self._run_timer(channel, current))

    async def _run_timer(self, channel: discord.abc.Messageable, current: dict) -> None:
        t = TEXT[current["lang"]]
        await asyncio.sleep(HINT_AT_SECONDS)
        hint = make_hint(current["answer"])
        if hint and self.active.get(channel.id) is current:
            current["embed"].add_field(name=t["hint"], value=f"`{hint}`", inline=False)
            try:
                await current["message"].edit(embed=current["embed"])
            except discord.HTTPException:
                logger.warning("Quiz : indice non affiché")
        await asyncio.sleep(ANSWER_TIMEOUT_SECONDS - HINT_AT_SECONDS)
        if self.active.get(channel.id) is not current:
            return
        del self.active[channel.id]
        notice = None
        try:
            notice = await channel.send(t["timeout"].format(a=current["answer"]))
        except discord.HTTPException:
            pass
        await asyncio.sleep(TIMEOUT_DELETE_DELAY_SECONDS)
        await self._delete(current["message"], notice)

    @tasks.loop(minutes=QUIZ_INTERVAL_MINUTES)
    async def ask_loop(self) -> None:
        try:
            channels = await self._load_channels()
        except Exception:
            logger.exception("Quiz : impossible de charger les salons")
            return
        # Tous les salons de tous les serveurs, chacun avec sa propre question
        for entries in list(channels.values()):
            for entry in list(entries):
                channel = self.bot.get_channel(entry["channel"])
                if channel is None:
                    continue
                try:
                    await self.ask(channel, entry["lang"])
                except Exception:
                    logger.exception("Quiz : envoi impossible dans le salon %s", entry["channel"])

    @ask_loop.before_loop
    async def _before_ask_loop(self) -> None:
        await self.bot.wait_until_ready()

    async def _add_points(self, member: discord.abc.User, guild_id: int, points: int) -> int:
        key = f"quiz_points:{guild_id}"
        async with self.lock:
            scores = await asyncio.to_thread(_read, key) or {}
            entry = scores.get(str(member.id), {"points": 0})
            entry = {"name": member.display_name, "points": entry["points"] + points}
            scores[str(member.id)] = entry
            await asyncio.to_thread(_write, key, scores)
        return entry["points"]

    async def handle_answer(self, message: discord.Message) -> None:
        """Appelé par on_message (après la modération)."""
        current = self.active.get(message.channel.id)
        if not current or not is_correct(message.content, current["answer"], current["aliases"]):
            return
        # Retiré avant tout `await` : un seul gagnant possible
        self._drop(message.channel.id)
        t = TEXT[current["lang"]]

        try:
            total = await self._add_points(message.author, message.guild.id, current["points"])
            text = t["win"].format(m=message.author.mention, a=current["answer"], p=current["points"], t=total)
        except Exception:
            logger.exception("Quiz : points non enregistrés")
            text = t["win_error"].format(m=message.author.mention, a=current["answer"])

        reply = None
        try:
            reply = await message.channel.send(text)
        except discord.HTTPException:
            pass

        async def cleanup() -> None:
            await asyncio.sleep(DELETE_DELAY_SECONDS)
            await self._delete(current["message"], message, reply)

        self._spawn(cleanup())

    # ── Commandes ───────────────────────────────────────────────────────────
    async def _guild_lang(self, guild_id: Optional[int], channel_id: Optional[int] = None) -> str:
        """Langue du quiz du salon donné, sinon celle du premier quiz du serveur (français par défaut)."""
        try:
            channels = await self._load_channels()
        except Exception:
            return "fr"
        entries = channels.get(str(guild_id), [])
        for entry in entries:
            if entry["channel"] == channel_id:
                return entry["lang"]
        return entries[0]["lang"] if entries else "fr"

    @app_commands.command(name="quiz_start", description="Lance le quiz dans ce salon (admin)")
    @app_commands.describe(language="Langue des questions et des réponses (français par défaut)")
    @app_commands.choices(language=LANG_CHOICES)
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def quiz_start(
        self, interaction: discord.Interaction, language: Optional[app_commands.Choice[str]] = None
    ) -> None:
        lang = language.value if language else "fr"
        guild_key = str(interaction.guild_id)
        await interaction.response.defer(ephemeral=True)
        try:
            channels = await self._load_channels()
            # Ajoute ce salon sans toucher aux quiz déjà lancés ailleurs sur le serveur
            entries = [e for e in channels.get(guild_key, []) if e["channel"] != interaction.channel_id]
            entries.append({"channel": interaction.channel_id, "lang": lang})
            updated = {**channels, guild_key: entries}
            await asyncio.to_thread(_write, "quiz_channels", updated)
            self.channels = updated
            await self.ask(interaction.channel, lang)
        except Exception:
            logger.exception("Quiz : démarrage impossible")
            await interaction.followup.send(TEXT[lang]["start_error"])
            return
        await interaction.followup.send(TEXT[lang]["started"].format(n=QUIZ_INTERVAL_MINUTES))

    @app_commands.command(name="quiz_stop", description="Arrête le quiz dans ce salon (admin)")
    @app_commands.describe(tous="Arrêter le quiz dans tous les salons du serveur")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def quiz_stop(self, interaction: discord.Interaction, tous: bool = False) -> None:
        await interaction.response.defer(ephemeral=True)
        guild_key = str(interaction.guild_id)
        lang = await self._guild_lang(interaction.guild_id, interaction.channel_id)
        try:
            channels = dict(await self._load_channels())
            entries = channels.get(guild_key, [])
            if tous:
                removed, remaining = entries, []
            else:
                removed = [e for e in entries if e["channel"] == interaction.channel_id]
                remaining = [e for e in entries if e["channel"] != interaction.channel_id]
            if not removed:
                await interaction.followup.send(TEXT[lang]["not_running"])
                return
            if remaining:
                channels[guild_key] = remaining
            else:
                channels.pop(guild_key, None)
            await asyncio.to_thread(_write, "quiz_channels", channels)
            self.channels = channels
        except Exception:
            logger.exception("Quiz : arrêt impossible")
            await interaction.followup.send(TEXT[lang]["stop_error"])
            return
        for entry in removed:
            previous = self._drop(entry["channel"])
            if previous:
                await self._delete(previous["message"])
        if tous:
            await interaction.followup.send(TEXT[lang]["stopped_all"].format(n=len(removed)))
        else:
            await interaction.followup.send(TEXT[lang]["stopped"])

    async def _scores(self, interaction: discord.Interaction, lang: str) -> Optional[list[tuple[str, dict]]]:
        await interaction.response.defer()
        try:
            scores = await asyncio.to_thread(_read, f"quiz_points:{interaction.guild_id}") or {}
        except Exception:
            logger.exception("Quiz : lecture des points impossible")
            await interaction.followup.send(TEXT[lang]["unavailable"])
            return None
        return sorted(scores.items(), key=lambda item: item[1]["points"], reverse=True)

    @app_commands.command(name="points", description="Affiche tes points au quiz")
    @app_commands.guild_only()
    async def points(self, interaction: discord.Interaction, membre: Optional[discord.Member] = None) -> None:
        lang = await self._guild_lang(interaction.guild_id, interaction.channel_id)
        ranking = await self._scores(interaction, lang)
        if ranking is None:
            return
        t = TEXT[lang]
        target = membre or interaction.user
        for rank, (user_id, entry) in enumerate(ranking, 1):
            if user_id == str(target.id):
                text = t["my_points"].format(m=target.mention, p=entry["points"], r=rank, n=len(ranking))
                break
        else:
            text = t["no_points"].format(m=target.mention)
        await interaction.followup.send(text, allowed_mentions=discord.AllowedMentions.none())

    @app_commands.command(name="classement", description="Classement des points au quiz")
    @app_commands.guild_only()
    async def classement(self, interaction: discord.Interaction) -> None:
        lang = await self._guild_lang(interaction.guild_id, interaction.channel_id)
        ranking = await self._scores(interaction, lang)
        if ranking is None:
            return
        t = TEXT[lang]
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        lines = [
            f"{medals.get(rank, f'**{rank}.**')} <@{user_id}> — {entry['points']} {t['pts']}"
            for rank, (user_id, entry) in enumerate(ranking[:10], 1)
        ]
        embed = discord.Embed(title=t["board"], description="\n".join(lines) or t["board_empty"], color=0xF1C40F)
        await interaction.followup.send(embed=embed)
