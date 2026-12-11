"""Quiz de culture générale : une question toutes les 2 minutes, points et classement."""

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
from database.supabase_client import get_supabase

logger = logging.getLogger(__name__)

QUIZ_INTERVAL_MINUTES = 2
POINTS_PER_ANSWER = 10
HARD_POINTS = 30
HARD_CHANCE = 0.2  # probabilité qu'une question soit très difficile
DELETE_DELAY_SECONDS = 15  # après une bonne réponse
ANSWER_TIMEOUT_SECONDS = 20
TIMEOUT_DELETE_DELAY_SECONDS = 10

_PREFIXES = re.compile(
    r"^(?:(?:je (?:pense|crois|dirais) (?:que )?)|(?:c ?est )|(?:la reponse est )|"
    r"(?:il s ?agit d(?:e |u )?)|(?:le |la |les |l |un |une |en |au |a ))+"
)


def normalize(text: str) -> str:
    """Minuscules, sans accents, ponctuation, articles ni « c'est »."""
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


# ── Stockage (table `config` existante, une clé par serveur) ────────────────
def _read(key: str) -> Optional[object]:
    """Contrairement à db.get_kv, lève une erreur si Supabase est injoignable
    (pour ne jamais écraser les points avec un classement vide)."""
    client = get_supabase()
    if not client:
        raise RuntimeError("Supabase indisponible")
    rows = client.table("config").select("value").eq("key", key).limit(1).execute().data
    if not rows:
        return None
    value = rows[0]["value"]
    return json.loads(value) if isinstance(value, str) else value


def _write(key: str, value: object) -> None:
    client = get_supabase()
    if not client:
        raise RuntimeError("Supabase indisponible")
    client.table("config").upsert({"key": key, "value": value}, on_conflict="key").execute()


class Quiz(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.channels: Optional[dict[str, int]] = None  # guild_id -> channel_id
        self.active: dict[int, dict] = {}  # channel_id -> question en cours
        self.deck: list[tuple] = []
        self.hard_deck: list[tuple] = []
        self.lock = asyncio.Lock()
        self._cleanups: set[asyncio.Task] = set()

    async def cog_load(self) -> None:
        self.ask_loop.start()

    async def cog_unload(self) -> None:
        self.ask_loop.cancel()

    async def _load_channels(self) -> dict[str, int]:
        if self.channels is None:
            self.channels = await asyncio.to_thread(_read, "quiz_channels") or {}
        return self.channels

    def _next_question(self) -> tuple:
        # On épuise toute la banque avant de répéter une question
        if random.random() < HARD_CHANCE:
            if not self.hard_deck:
                self.hard_deck = random.sample(HARD_QUESTIONS, len(HARD_QUESTIONS))
            return (*self.hard_deck.pop(), True)
        if not self.deck:
            self.deck = random.sample(QUESTIONS, len(QUESTIONS))
        return (*self.deck.pop(), False)

    @staticmethod
    async def _delete(*messages: Optional[discord.Message]) -> None:
        for message in messages:
            if message is None:
                continue
            try:
                await message.delete()
            except discord.HTTPException:
                pass

    async def ask(self, channel: discord.abc.Messageable) -> None:
        previous = self.active.pop(channel.id, None)
        if previous:
            previous["timer"].cancel()
            await self._delete(previous["message"])
        question, answer, aliases, hard = self._next_question()
        points = HARD_POINTS if hard else POINTS_PER_ANSWER
        embed = discord.Embed(
            title="🔥 Question très difficile" if hard else "🧠 Question de culture générale",
            description=f"Réponds juste en dessous, en français ! Tu as **{ANSWER_TIMEOUT_SECONDS} secondes**.",
            color=0xE74C3C if hard else 0x5865F2,
        )
        footer = f"+{points} points pour la première bonne réponse"
        embed.set_footer(text=footer)
        try:
            image, filename = await generate_quiz_card(question, hard)
            embed.set_image(url=f"attachment://{filename}")
            message = await channel.send(embed=embed, file=discord.File(image, filename=filename))
        except Exception:
            logger.exception("Quiz : image impossible, envoi en texte")
            embed.set_image(url=None)
            embed.description = f"**{question}**\n\n{embed.description}"
            message = await channel.send(embed=embed)
        current = {"answer": answer, "aliases": aliases, "message": message, "points": points}
        self.active[channel.id] = current
        current["timer"] = self._spawn(self._timeout(channel, current))

    def _spawn(self, coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        self._cleanups.add(task)  # garde une référence jusqu'à la fin
        task.add_done_callback(self._cleanups.discard)
        return task

    async def _timeout(self, channel: discord.abc.Messageable, current: dict) -> None:
        await asyncio.sleep(ANSWER_TIMEOUT_SECONDS)
        if self.active.get(channel.id) is not current:
            return
        del self.active[channel.id]
        notice = None
        try:
            notice = await channel.send(f"⏰ Personne n'a trouvé ! La réponse était **{current['answer']}**.")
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
        for channel_id in list(channels.values()):
            channel = self.bot.get_channel(channel_id)
            if channel is None:
                continue
            try:
                await self.ask(channel)
            except Exception:
                logger.exception("Quiz : envoi impossible dans le salon %s", channel_id)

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
        del self.active[message.channel.id]
        current["timer"].cancel()

        try:
            total = await self._add_points(message.author, message.guild.id, current["points"])
            result = f"Tu gagnes **+{current['points']} points** (total : **{total}**)."
        except Exception:
            logger.exception("Quiz : points non enregistrés")
            result = "⚠️ Impossible d'enregistrer tes points pour le moment."

        reply = None
        try:
            reply = await message.channel.send(
                f"🎉 Ouais, bravo {message.author.mention}, c'était bien **{current['answer']}** ! {result}"
            )
        except discord.HTTPException:
            pass

        async def cleanup() -> None:
            await asyncio.sleep(DELETE_DELAY_SECONDS)
            await self._delete(current["message"], message, reply)

        self._spawn(cleanup())

    # ── Commandes ───────────────────────────────────────────────────────────
    @app_commands.command(name="quiz_start", description="Lance le quiz dans ce salon (admin)")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def quiz_start(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)
        try:
            channels = await self._load_channels()
            old_channel = channels.get(str(interaction.guild_id))
            updated = {**channels, str(interaction.guild_id): interaction.channel_id}
            await asyncio.to_thread(_write, "quiz_channels", updated)
            self.channels = updated
            if old_channel and old_channel != interaction.channel_id:
                previous = self.active.pop(old_channel, None)
                if previous:
                    previous["timer"].cancel()
                    await self._delete(previous["message"])
            await self.ask(interaction.channel)
        except Exception:
            logger.exception("Quiz : démarrage impossible")
            await interaction.followup.send("❌ Impossible de lancer le quiz (permissions du bot ou Supabase).")
            return
        await interaction.followup.send(
            f"✅ Quiz lancé ici : une question toutes les {QUIZ_INTERVAL_MINUTES} minutes."
        )

    @app_commands.command(name="quiz_stop", description="Arrête le quiz sur ce serveur (admin)")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def quiz_stop(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)
        try:
            channels = dict(await self._load_channels())
            channel_id = channels.pop(str(interaction.guild_id), None)
            await asyncio.to_thread(_write, "quiz_channels", channels)
            self.channels = channels
        except Exception:
            logger.exception("Quiz : arrêt impossible")
            await interaction.followup.send("❌ Impossible d'arrêter le quiz (Supabase).")
            return
        previous = self.active.pop(channel_id, None)
        if previous:
            previous["timer"].cancel()
            await self._delete(previous["message"])
        await interaction.followup.send("🛑 Quiz arrêté.")

    async def _scores(self, interaction: discord.Interaction) -> Optional[list[tuple[str, dict]]]:
        await interaction.response.defer()
        try:
            scores = await asyncio.to_thread(_read, f"quiz_points:{interaction.guild_id}") or {}
        except Exception:
            logger.exception("Quiz : lecture des points impossible")
            await interaction.followup.send("❌ Points indisponibles pour le moment.")
            return None
        return sorted(scores.items(), key=lambda item: item[1]["points"], reverse=True)

    @app_commands.command(name="points", description="Affiche tes points au quiz")
    @app_commands.guild_only()
    async def points(self, interaction: discord.Interaction, membre: Optional[discord.Member] = None) -> None:
        ranking = await self._scores(interaction)
        if ranking is None:
            return
        target = membre or interaction.user
        for rank, (user_id, entry) in enumerate(ranking, 1):
            if user_id == str(target.id):
                text = f"🧠 {target.mention} a **{entry['points']} points** (#{rank} sur {len(ranking)})."
                break
        else:
            text = f"🧠 {target.mention} n'a pas encore de points."
        await interaction.followup.send(text, allowed_mentions=discord.AllowedMentions.none())

    @app_commands.command(name="classement", description="Classement des points au quiz")
    @app_commands.guild_only()
    async def classement(self, interaction: discord.Interaction) -> None:
        ranking = await self._scores(interaction)
        if ranking is None:
            return
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        lines = [
            f"{medals.get(rank, f'**{rank}.**')} <@{user_id}> — {entry['points']} points"
            for rank, (user_id, entry) in enumerate(ranking[:10], 1)
        ]
        embed = discord.Embed(
            title="🏆 Classement du quiz",
            description="\n".join(lines) or "Personne n'a encore de points.",
            color=0xF1C40F,
        )
        await interaction.followup.send(embed=embed)
