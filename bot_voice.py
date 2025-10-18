import discord
import os
import asyncio
import logging
import pprint
from dotenv import load_dotenv
from services import AssemblyAIService, AssemblyAIError
import subprocess
from discord.ext import commands
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Discord bot configuration
TOKEN = os.getenv("DISCORD_TOKEN", "")
INTENTS = discord.Intents.default()
INTENTS.message_content = True  # necessário para ler mensagens
INTENTS.voice_states = True
INTENTS.guilds = True

bot = commands.Bot(command_prefix="!", intents=INTENTS)

@bot.event
async def on_ready():
    logger.info(f"✅ Bot conectado como {bot.user}")
    print(f"✅ Bot conectado como {bot.user}")

@bot.command()
async def join(ctx):
    if ctx.author.voice and ctx.author.voice.channel:
        channel = ctx.author.voice.channel
        try:
            if ctx.voice_client:
                await ctx.send("Já estou em um canal de voz neste servidor.")
            else:
                await channel.connect()
                await ctx.send(f"🎙️ Entrei em **{channel.name}**")
        except Exception as e:
            await ctx.send(f"❌ Não consegui conectar: `{e}`")
    else:
        await ctx.send("❌ Você precisa estar em um canal de voz para eu entrar.")

@bot.command()
async def leave(ctx):
    """Sai do canal de voz"""
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Saí do canal de voz.")
    else:
        await ctx.send("❌ Não estou em nenhum canal de voz.")

@bot.command()
async def record(ctx, seconds: int = 10):
    """Grava o áudio do canal de voz por alguns segundos."""
    vc = ctx.voice_client
    if not vc:
        await ctx.send("❌ O bot precisa estar em um canal de voz primeiro (`!join`).")
        return

    filename = f"audios/record_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
    await ctx.send(f"🎧 Gravando {seconds}s de áudio...")
    
    # Tem que instalar o ffmpeg e adicionar como variável de ambiente, se não funcionar, usa o caminho absoluto
    process = subprocess.Popen([
        r"ffmpeg",
        "-f", "s16le",
        "-ar", "48000",
        "-ac", "2",
        "-i", "pipe:0",
        filename
    ], stdin=subprocess.PIPE)

    await asyncio.sleep(seconds)
    process.stdin.close()
    process.wait()

    await ctx.send(f"💾 Gravação salva em `{filename}`")

if __name__ == "__main__":
    if not TOKEN:
        logger.error("DISCORD_TOKEN not found in environment variables!")
        print("❌ Erro: Configure a variável DISCORD_TOKEN no arquivo .env")
    else:
        bot.run(TOKEN)
