import logging
import re

import discord
from discord import app_commands
from discord.ext import tasks

import config
import state
from checker import check_all, notify
from ftp_source import FtpClient
from portal_source import PortalClient
from products import PRODUCTS

log = logging.getLogger("discord_bot")

INTERVAL_SETTING_KEY = "check_interval_minutes"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UpdateBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

        self.ftp = FtpClient(config.FTP_HOST, config.FTP_USER, config.FTP_PASSWORD)
        self.portal = PortalClient(config.PORTAL_BASE_URL, config.PORTAL_USER, config.PORTAL_PASSWORD)

        saved_interval = state.get_setting(INTERVAL_SETTING_KEY)
        self.interval_minutes = float(saved_interval) if saved_interval else config.CHECK_INTERVAL_MINUTES

        self.periodic_check.change_interval(minutes=self.interval_minutes)

    async def setup_hook(self):
        if config.DISCORD_GUILD_ID:
            guild = discord.Object(id=config.DISCORD_GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()
        self.periodic_check.start()

    async def on_ready(self):
        log.info("Zalogowano jako %s (co %s min)", self.user, self.interval_minutes)

    def get_notify_channel(self):
        channel = self.get_channel(config.DISCORD_CHANNEL_ID)
        return channel

    async def post_release_embed(self, release):
        channel = self.get_notify_channel()
        if channel is None:
            log.warning("Nie znaleziono kanału Discord o ID %s", config.DISCORD_CHANNEL_ID)
            return

        embed = discord.Embed(
            title=f"{release.product.name} — nowa wersja {release.version}",
            description=(release.changelog_text or "Brak jeszcze opisu zmian na stronie partnerskiej.")[:4000],
            color=discord.Color.blue(),
        )
        if release.changelog_url:
            embed.url = release.changelog_url
        await channel.send(embed=embed)

    async def run_check_cycle(self, *, notify_no_changes_to: discord.abc.Messageable | None = None):
        releases = check_all(self.ftp, self.portal)
        for release in releases:
            notify(release)
            await self.post_release_embed(release)

        if notify_no_changes_to is not None and not releases:
            await notify_no_changes_to.send("Sprawdzono — brak nowych wersji.")

        return releases

    @tasks.loop(minutes=60)
    async def periodic_check(self):
        try:
            await self.run_check_cycle()
        except Exception:
            log.exception("Błąd w cyklicznym sprawdzaniu wersji")

    @periodic_check.before_loop
    async def before_periodic_check(self):
        await self.wait_until_ready()


state.init_db()
bot = UpdateBot()


@bot.tree.command(name="sprawdz", description="Sprawdź teraz nowe wersje programów Insoft")
async def sprawdz(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)
    releases = await bot.run_check_cycle()
    if releases:
        names = ", ".join(f"{r.product.name} {r.version}" for r in releases)
        await interaction.followup.send(f"Znaleziono nowe wersje: {names} (szczegóły na kanale powiadomień).")
    else:
        await interaction.followup.send("Brak nowych wersji.")


@bot.tree.command(name="status", description="Pokaż ostatnio znane wersje i aktualny interwał sprawdzania")
async def status_cmd(interaction: discord.Interaction):
    lines = [f"Interwał sprawdzania: co {bot.interval_minutes:g} min"]
    for product in PRODUCTS:
        version = state.get_last_version(product.key) or "brak danych"
        lines.append(f"- {product.name}: {version}")
    await interaction.response.send_message("\n".join(lines))


@bot.tree.command(name="interval", description="Ustaw interwał sprawdzania wersji (w minutach)")
@app_commands.describe(minuty="Co ile minut bot ma sprawdzać nowe wersje")
async def interval_cmd(interaction: discord.Interaction, minuty: app_commands.Range[float, 1, 1440]):
    bot.interval_minutes = minuty
    bot.periodic_check.change_interval(minutes=minuty)
    state.set_setting(INTERVAL_SETTING_KEY, str(minuty))
    await interaction.response.send_message(f"Ustawiono interwał sprawdzania na {minuty:g} minut.")


@bot.tree.command(name="mail-lista", description="Pokaż listę adresów e-mail otrzymujących powiadomienia")
async def mail_lista(interaction: discord.Interaction):
    recipients = state.get_mail_recipients()
    if not recipients:
        await interaction.response.send_message("Lista odbiorców jest pusta.")
        return
    await interaction.response.send_message("Odbiorcy powiadomień:\n" + "\n".join(f"- {r}" for r in recipients))


@bot.tree.command(name="mail-dodaj", description="Dodaj adres e-mail do listy odbiorców powiadomień")
@app_commands.describe(email="Adres e-mail do dodania")
async def mail_dodaj(interaction: discord.Interaction, email: str):
    email = email.strip()
    if not EMAIL_RE.match(email):
        await interaction.response.send_message(f"'{email}' nie wygląda na poprawny adres e-mail.", ephemeral=True)
        return
    recipients = state.add_mail_recipient(email)
    await interaction.response.send_message(f"Dodano {email}. Aktualna lista: {', '.join(recipients)}")


@bot.tree.command(name="mail-usun", description="Usuń adres e-mail z listy odbiorców powiadomień")
@app_commands.describe(email="Adres e-mail do usunięcia")
async def mail_usun(interaction: discord.Interaction, email: str):
    recipients = state.remove_mail_recipient(email.strip())
    await interaction.response.send_message(f"Usunięto {email}. Aktualna lista: {', '.join(recipients) or '(pusta)'}")


def run():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    state.init_db()
    bot.run(config.DISCORD_BOT_TOKEN)
