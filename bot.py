import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID"))

# 디스코드 봇 설정
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

STOCK_FILE = "stock_data.json"

# 재고 데이터 불러오기
def load_stock():
    if not os.path.exists(STOCK_FILE):
        return {"stock": 0, "image_url": ""}
    with open(STOCK_FILE, "r") as f:
        return json.load(f)

# 재고 데이터 저장하기
def save_stock(data):
    with open(STOCK_FILE, "w") as f:
        json.dump(data, f)

# 🔧 재고 충전 커맨드 (관리자만 사용 가능)
@tree.command(name="재고충전", description="재고 수량과 이미지 URL을 설정합니다.")
@app_commands.describe(수량="입고할 재고 수량", 이미지="재고 이미지 URL (옵션)")
async def 재고충전(interaction: discord.Interaction, 수량: int, 이미지: str = None):
    await interaction.response.defer(thinking=True)  # 먼저 defer()로 응답 약속

    try:
        if interaction.user.id != OWNER_ID:
            await interaction.followup.send("❌ 이 명령어는 관리자만 사용할 수 있습니다.", ephemeral=True)
            return

        data = load_stock()
        data["stock"] = 수량
        if 이미지:
            data["image_url"] = 이미지
        save_stock(data)

        embed = discord.Embed(title="📦 현재 재고 갯수", description=f"{수량}개", color=0x00b300)
        if data.get("image_url"):
            embed.set_image(url=data["image_url"])

        await interaction.followup.send(embed=embed)

    except Exception as e:
        print(f"재고충전 오류: {e}")
        try:
            await interaction.followup.send(f"⚠️ 오류 발생: {e}", ephemeral=True)
        except discord.errors.NotFound:
            print("❗ 오류 응답도 실패 (interaction 만료)")

# 👁️‍🗨️ 다른 유저가 재고를 확인하는 커맨드
@tree.command(name="재고보기", description="현재 재고를 확인합니다.")
async def 재고보기(interaction: discord.Interaction):
    try:
        data = load_stock()
        embed = discord.Embed(
            title="📦 재고 확인 안내",
            description="밑에 버튼을 클릭해주세요",
            color=0x00b300
        )
        if data.get("image_url"):
            embed.set_image(url=data["image_url"])

        view = 재고버튼()
        await interaction.response.send_message(embed=embed, view=view)

    except Exception as e:
        print(f"재고보기 오류: {e}")
        await interaction.response.send_message(f"⚠️ 오류 발생: {e}", ephemeral=True)

# ✅ 버튼 클래스 정의
class 재고버튼(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📦 클릭하여 재고를 확인하기", style=discord.ButtonStyle.success)
    async def 확인(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            data = load_stock()
            embed = discord.Embed(title="📦 현재 재고 갯수", description=f"{data['stock']}개", color=0x00b300)
            if data.get("image_url"):
                embed.set_image(url=data["image_url"])
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"⚠️ 오류 발생: {e}", ephemeral=True)

# 🟢 봇 실행 시 초기화
@bot.event
async def on_ready():
    print(f"✅ 봇 실행됨: {bot.user}")
    GUILD_ID = 1400037551863107674  # 여기에 본인 서버 ID 숫자
    await bot.tree.sync(guild=discord.Object(id=GUILD_ID))
    print("📡 슬래시 커맨드가 서버에 등록되었습니다.")

# ▶️ 봇 시작
bot.run(TOKEN)