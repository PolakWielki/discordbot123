import discord
import os
from openai import OpenAI
from flask import Flask
from threading import Thread

# 1. Setup Keep-Alive Server for Render
app = Flask('')
@app.route('/')
def home(): return "I'm awake!"
def run(): app.run(host='0.0.0.0', port=8080)
def keep_alive():
    t = Thread(target=run)
    t.start()

# 2. Setup OpenRouter & Discord
# Use a free model like "google/gemini-2.0-flash-001:free"
client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.getenv("OPENROUTER_API_KEY"),
)

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.dm_messages = True  # Allows DMs

bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    # Check if it's a DM or a mention
    if isinstance(message.channel, discord.DMChannel) or bot.user.mentioned_in(message):
        async with message.channel.typing():
            response = client.chat.completions.create(
                model="google/gemini-2.0-flash-001:free",
                messages=[{"role": "user", "content": message.content}]
            )
            await message.reply(response.choices[0].message.content)

keep_alive()
bot.run(os.getenv("DISCORD_TOKEN"))
