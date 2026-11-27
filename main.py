import sqlite3
from datetime import datetime
import discord
from discord.ext import commands
import ollama

# Masukkan token bot Discord BARU Anda di dalam tanda kutip di bawah ini:
TOKEN = "Your_bot_token"

# ==========================================
# 1. KATALOG DISCORD SHOP (Orbs & Unlimited Stock)
# ==========================================
PRODUK_TOKO = {
	"badge_apprentice": {
		"kategori": "Profile Badge",
		"nama": "Orbs Apprentice Badge",
		"harga": "120 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Lencana profil eksklusif Orbs Apprentice untuk kolektor awal."
	},
	"nitro_3day": {
		"kategori": "Nitro Credit",
		"nama": "3-Day Nitro Credit",
		"harga": "1.400 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Akses fitur Discord Nitro selama 3 hari penuh."
	},
	"deco_magic_mists": {
		"kategori": "Avatar Decoration",
		"nama": "Magic Mists (Avatar Deco)",
		"harga": "3.500 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Bingkai kabut sihir bercahaya di sekeliling foto profil."
	},
	"deco_infinite_swirl": {
		"kategori": "Avatar Decoration",
		"nama": "Infinite Swirl (Avatar Deco)",
		"harga": "3.500 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Bingkai pusaran energi kosmik animasi untuk avatar."
	},
	"deco_pondering_portal": {
		"kategori": "Avatar Decoration",
		"nama": "Pondering Portal (Avatar Deco)",
		"harga": "3.500 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Portal dimensi dengan percikan cahaya neon di sekitar avatar."
	},
	"effect_magic_mists": {
		"kategori": "Profile Effect",
		"nama": "Magic Mists (Profile Effect)",
		"harga": "3.500 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Efek animasi kabut mistis saat profilmu dibuka orang lain."
	},
	"effect_infinite_swirl": {
		"kategori": "Profile Effect",
		"nama": "Infinite Swirl (Profile Effect)",
		"harga": "3.500 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Efek pusaran galaksi layar penuh pada kartu profilmu."
	},
	"nameplate_cosmic": {
		"kategori": "Nameplate",
		"nama": "Cosmic Orbit Nameplate",
		"harga": "2.200 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Hiasan latar belakang animasi pada nama pengguna di daftar member."
	},
	"bundle_infinite_swirl": {
		"kategori": "Shop Bundle",
		"nama": "3pc Infinite Swirl Bundle",
		"harga": "8.900 Orbs",
		"stok": "Unlimited (∞)",
		"deskripsi": "Paket bundel lengkap berisi Avatar Decoration + Profile Effect tema Infinite Swirl."
	}
}

FAQ_DATA = {
	"cara_beli": {
		"pertanyaan": "Bagaimana cara beli item pakai Orbs di Discord?",
		"jawaban": (
			"Ikuti langkah berikut langsung di aplikasi Discord kamu:\n"
			"1️⃣ Buka aplikasi **Discord** → klik tab **Shop** (di sebelah kiri atas daftar DM).\n"
			"2️⃣ Pilih menu **Orbs Exclusives** atau ketik nama item di kolom **Search** (contoh: *Infinite Swirl* atau *Magic Mists*).\n"
			"3️⃣ Klik item yang diinginkan → tekan tombol **Claim / Buy with Orbs** untuk menukar saldo Orbs kamu."
		),
		"keywords": ["beli", "cara", "bayar", "pembayaran", "orb", "orbs", "tukar", "shop", "klaim", "claim"]
	},
	"cari_orbs": {
		"pertanyaan": "Bagaimana cara mendapatkan Orbs di Discord?",
		"jawaban": (
			"Kamu bisa mengumpulkan **Orbs** secara gratis dengan menyelesaikan misi di tab **Quests** "
			"(klik ikon kompas **Discover** → **Quests** → jalankan quest game/video berhadiah Orbs)."
		),
		"keywords": ["dapat", "dapet", "cari", "kumpul", "quest", "quests", "gratis"]
	},
	"permanen": {
		"pertanyaan": "Apakah item dari Discord Shop bersifat permanen?",
		"jawaban": "Ya! Semua **Avatar Decoration**, **Profile Effect**, dan **Nameplate** yang sudah diklaim dengan Orbs bersifat **permanen** di akun Discord kamu.",
		"keywords": ["permanen", "hilang", "selamanya", "durasi", "asli"]
	}
}

DAFTAR_PRODUK_TEKS = "\n".join(
	[f"- [{p['kategori']}] {p['nama']} | Harga: {p['harga']} | Stok: {p['stok']} | Info: {p['deskripsi']}" for p in PRODUK_TOKO.values()]
)
DAFTAR_FAQ_TEKS = "\n".join(
	[f"- {v['pertanyaan']}: {v['jawaban']}" for v in FAQ_DATA.values()]
)

KONTEKS_AI = f"""
KATALOG DISCORD SHOP:
{DAFTAR_PRODUK_TEKS}

PANDUAN CARA BELI & FAQ DISCORD SHOP:
{DAFTAR_FAQ_TEKS}
"""

# ==========================================
# 2. PENGATURAN DATABASE SQLITE
# ==========================================
DB_NAME = "discord_shop.db"

def init_db():
	conn = sqlite3.connect(DB_NAME)
	cursor = conn.cursor()
	cursor.execute("""
		CREATE TABLE IF NOT EXISTS tiket_pesanan (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			user_id TEXT NOT NULL,
			username TEXT NOT NULL,
			kategori TEXT NOT NULL,
			detail TEXT NOT NULL,
			created_at TEXT NOT NULL
		)
	""")
	conn.commit()
	conn.close()

def simpan_tiket(user_id: str, username: str, kategori: str, detail: str) -> int:
	conn = sqlite3.connect(DB_NAME)
	cursor = conn.cursor()
	waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
	cursor.execute("""
		INSERT INTO tiket_pesanan (user_id, username, kategori, detail, created_at)
		VALUES (?, ?, ?, ?, ?)
	""", (user_id, username, kategori, detail, waktu))
	ticket_id = cursor.lastrowid
	conn.commit()
	conn.close()
	return ticket_id

# ==========================================
# 3. KOMPONEN INTERAKTIF (DROPDOWN & TOMBOL)
# ==========================================
class ShopSelect(discord.ui.Select):
	def __init__(self, author_id: int):
		self.author_id = author_id
		options = [
			discord.SelectOption(
				label=f"{data['nama']} ({data['harga']})",
				value=key,
				description=f"{data['kategori']} • Stok: {data['stok']}"
			)
			for key, data in PRODUK_TOKO.items()
		]
		super().__init__(placeholder="✨ Pilih item untuk lihat panduan klaim di Discord...", min_values=1, max_values=1, options=options)

	async def callback(self, interaction: discord.Interaction):
		if interaction.user.id != self.author_id:
			await interaction.response.send_message("Menu ini hanya untuk pengguna yang membuka katalog/chat.", ephemeral=True)
			return

		item = PRODUK_TOKO[self.values[0]]
		order_id = simpan_tiket(
			user_id=str(interaction.user.id),
			username=str(interaction.user),
			kategori=item["kategori"],
			detail=f"{item['nama']} ({item['harga']})"
		)

		embed = discord.Embed(
			title="🛍️ Panduan Klaim Item Discord Shop!",
			description=(
				f"Halo **{interaction.user.display_name}**, pilihanmu sudah dicatat (`#{order_id}`)!\n\n"
				f"**Item Pilihan:** {item['nama']}\n"
				f"**Harga:** {item['harga']}\n\n"
				f"**Cara Beli Langsung di Discord:**\n"
				f"1️⃣ Buka **Discord** → masuk ke menu **Shop**\n"
				f"2️⃣ Klik **Search** dan ketik **`{item['nama']}`** (atau cek tab **Orbs Exclusives**)\n"
				f"3️⃣ Klik tombol **Buy / Claim with Orbs** untuk memasangnya ke profilmu!"
			),
			color=discord.Color.fuchsia()
		)
		await interaction.response.send_message(embed=embed)

class ShopView(discord.ui.View):
	def __init__(self, user_question: str, author_id: int):
		super().__init__(timeout=180)
		self.user_question = user_question
		self.author_id = author_id
		self.add_item(ShopSelect(author_id))

	@discord.ui.button(label="Tanya Admin / Bantuan Lain", style=discord.ButtonStyle.secondary, emoji="💬")
	async def btn_request(self, interaction: discord.Interaction, button: discord.ui.Button):
		if interaction.user.id != self.author_id:
			await interaction.response.send_message("Tombol ini hanya untuk pengirim pesan.", ephemeral=True)
			return

		ticket_id = simpan_tiket(
			user_id=str(interaction.user.id),
			username=str(interaction.user),
			kategori="BANTUAN ADMIN",
			detail=self.user_question
		)
		embed = discord.Embed(
			title="✅ Diteruskan ke Admin",
			description=f"Pertanyaanmu dicatat dengan tiket **`#{ticket_id}`**.\nDetail: *{self.user_question}*",
			color=discord.Color.blue()
		)
		for item in self.children:
			item.disabled = True
		await interaction.response.edit_message(embed=embed, view=self)

# ==========================================
# 4. KONFIGURASI UTAMA BOT
# ==========================================
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
	init_db()
	print(f"Bot Discord Shop ({bot.user}) siap melayani dengan Ollama!")

@bot.command(name="shop")
async def shop(ctx):
	"""Menampilkan katalog Avatar Decoration, Profile Effect & Nitro"""
	embed = discord.Embed(
		title="✨ Katalog Discord Shop (Orbs)",
		description="Pilih item pada menu dropdown di bawah untuk melihat langkah cara klaimnya di Discord Shop:",
		color=discord.Color.fuchsia()
	)
	for p in PRODUK_TOKO.values():
		embed.add_field(
			name=f"[{p['kategori']}] {p['nama']} — {p['harga']} (Stok: {p['stok']})",
			value=p["deskripsi"],
			inline=False
		)
	view = ShopView(user_question="Membuka !shop", author_id=ctx.author.id)
	await ctx.send(embed=embed, view=view)

@bot.command(name="rekomendasi")
async def rekomendasi(ctx, *, keinginan: str = None):
	"""Merekomendasikan item Discord Shop sesuai keinginan atau jumlah Orbs"""
	if not keinginan:
		await ctx.reply(
			"✨ Tulis keinginan atau jumlah Orbs kamu setelah perintah!\n"
			"Contoh: `!rekomendasi tema galaksi budget 4000 orbs` atau `!rekomendasi punya 1500 orbs dapet apa`"
		)
		return

	async with ctx.typing():
		try:
			client = ollama.AsyncClient()
			response = await client.chat(
				model="qwen2.5:3b",
				messages=[
					{
						"role": "system",
						"content": (
							f"Kamu adalah asisten ramah di Discord Shop. "
							f"Berikan 1 hingga 3 rekomendasi item yang PALING COCOK dengan keinginan atau jumlah Orbs pembeli, "
							f"HANYA dari daftar katalog berikut:\n{DAFTAR_PRODUK_TEKS}\n\n"
							f"Aturan menjawab:\n"
							f"1. Sebutkan nama item persis seperti di katalog, harga Orbs-nya, dan alasan singkat kenapa cocok.\n"
							f"2. Jelaskan singkat cara belinya: buka tab Shop di Discord -> Search nama item -> klik Claim/Buy with Orbs (JANGAN pernah menyebut QRIS, transfer bank, atau uang asli).\n"
							f"3. Jawab singkat, santai, dan ramah dalam Bahasa Indonesia."
						),
					},
					{"role": "user", "content": f"Keinginan pembeli: {keinginan}"},
				],
			)
			embed = discord.Embed(
				title="🎯 Rekomendasi Item Untukmu",
				description=response["message"]["content"],
				color=discord.Color.gold(),
			)
			embed.set_footer(text="Pilih item di menu bawah untuk melihat langkah detail klaimnya!")
			view = ShopView(user_question=f"!rekomendasi {keinginan}", author_id=ctx.author.id)
			await ctx.reply(embed=embed, view=view)
		except Exception as e:
			print(f"Error Ollama Rekomendasi: {e}")
			await ctx.reply(
				f"⚠️ Fitur rekomendasi AI sedang gangguan ({e}). "
				"Silakan ketik !shop untuk melihat semua daftar item secara manual."
			)


@bot.command(name="bantuan")
async def bantuan(ctx):
	"""Menampilkan panduan belanja & cara pakai Orbs"""
	embed = discord.Embed(
		title="👋 Selamat Datang di Asisten Discord Shop!",
		description=(
			"• Ketik !shop untuk melihat daftar item & panduan klaim.\n"
			"• Ketik !rekomendasi <keinginan> agar AI mencarikan item sesuai tema atau jumlah Orbs kamu.\n"
			"• Ketik pertanyaan bebas di chat (misal: cara beli pakai orbs, cara dapet orbs, atau apakah permanen)."
		),
		color=discord.Color.teal(),
	)
	await ctx.send(embed=embed)


@bot.command(name="pesanan")
async def lihat_pesanan(ctx):
	"""Melihat 5 riwayat pilihan/tiket terbaru"""
	conn = sqlite3.connect(DB_NAME)
	cursor = conn.cursor()
	cursor.execute(
		"SELECT id, username, kategori, detail, created_at "
		"FROM tiket_pesanan ORDER BY id DESC LIMIT 5"
	)
	rows = cursor.fetchall()
	conn.close()

	if not rows:
		await ctx.send("📭 Belum ada riwayat pilihan atau tiket yang masuk.")
		return

	embed = discord.Embed(
		title="📋 5 Riwayat Pilihan & Tiket Terbaru",
		color=discord.Color.purple(),
	)
	for row in rows:
		embed.add_field(
			name=f"#{row[0]} • {row[2]} ({row[4]})",
			value=f"Pengguna: {row[1]}\nDetail: {row[3]}",
			inline=False,
		)
	await ctx.send(embed=embed)


@bot.event
async def on_message(message: discord.Message):
	if message.author.bot:
		return
	if message.content.startswith("!"):
		await bot.process_commands(message)
		return

	pesan = message.content.strip()
	if not pesan:
		return

	for data in FAQ_DATA.values():
		if any(keyword in pesan.lower() for keyword in data["keywords"]):
			embed = discord.Embed(
				title=f"📌 {data['pertanyaan']}",
				description=data["jawaban"],
				color=discord.Color.green(),
			)
			view = ShopView(user_question=pesan, author_id=message.author.id)
			await message.reply(embed=embed, view=view)
			return

	async with message.channel.typing():
		try:
			client = ollama.AsyncClient()
			response = await client.chat(
				model="qwen2.5:3b",
				messages=[
					{
						"role": "system",
						"content": (
							"Kamu adalah asisten ramah di server Discord yang membantu pengguna "
							"memilih item Discord Shop (Avatar Decoration, Profile Effect, "
							"Nameplate, dan Nitro Credit) menggunakan Orbs. "
							f"Jawab singkat, ramah, dan membantu dalam Bahasa Indonesia HANYA "
							f"berdasarkan data berikut:\n{KONTEKS_AI}\n"
							"Ingat: JANGAN pernah menyebut pembayaran rupiah, transfer bank, "
							"atau QRIS. Pembelian dilakukan langsung di menu Shop Discord -> "
							"Search nama item -> Claim/Buy with Orbs."
						),
					},
					{"role": "user", "content": pesan},
				],
			)
			embed = discord.Embed(
				title="🤖 Asisten Discord Shop",
				description=response["message"]["content"],
				color=discord.Color.fuchsia(),
			)
			view = ShopView(user_question=pesan, author_id=message.author.id)
			await message.reply(embed=embed, view=view)
		except Exception as e:
			print(f"Error Ollama: {e}")
			await message.reply(
				f"⚠️ AI sedang tidak aktif ({e}). "
				"Silakan ketik !shop untuk langsung melihat katalog dan panduan klaim."
			)


bot.run(TOKEN)
