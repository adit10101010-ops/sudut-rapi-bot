import os
import json
import base64
import requests
import edge_tts
import asyncio
from PIL import Image
from io import BytesIO
from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip, TextClip, concatenate_videoclips, ColorClip
from google import genai

# 1. AMBIL DATA DARI INPUT DASHBOARD
payload = json.loads(os.getenv("PAYLOAD_DATA", "{}"))
product_name = payload.get("product_name", "Perabot Rumah Estetik")
product_price = payload.get("product_price", "Murah Banget")
product_selling_point = payload.get("selling_point", "Bikin rumah makin rapi dan hemat tempat")
images_data = payload.get("images", [])  # Bisa berupa base64 data URI atau URL

if not images_data:
    raise ValueError("Tidak ada foto produk yang dikirim!")

# 2. GEMINI API: BUAT NASKAH VOICE-OVER & TEKS VIDEO
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

prompt = f"""
Buat naskah video TikTok Affiliate (gaya soft-selling, santai, ramah, durasi sekitar 20-30 detik) untuk akun 'Sudut Rapi':
Nama Produk: {product_name}
Harga: {product_price}
Keunggulan: {product_selling_point}
Jumlah Foto: {len(images_data)}

Format output HARUS JSON murni dengan struktur persis seperti ini:
{{
  "voice_over_script": "Teks narasi lengkap berbahasa Indonesia kasual untuk dibaca narator. Awali dengan hook masalah di rumah, jelaskan solusi dari produk ini, sebutkan harganya yang terjangkau, dan akhiri dengan ajakan klik keranjang kuning.",
  "scene_texts": [
    "Teks singkat 3-5 kata untuk foto ke-1",
    "Teks singkat 3-5 kata untuk foto ke-2"
  ],
  "tiktok_caption": "Caption menarik untuk postingan TikTok lengkap dengan hashtag relevan seperti #sudutrapi #perabotrumah #racunshopee #homeorganizer"
}}
Pastikan jumlah item di 'scene_texts' sama persis dengan jumlah foto ({len(images_data)}).
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={"response_mime_type": "application/json"}
)
script_data = json.loads(response.text)

print("=== CAPTION TIKTOK SIAP SALIN ===")
print(script_data.get("tiktok_caption", ""))
print("=================================")

# 3. EDGE-TTS: GENERATE SUARA NARASI (VOICE-OVER)
VOICE = "id-ID-GadisNeural"  # Suara wanita ramah & natural (bisa diganti id-ID-ArdiNeural untuk pria)

async def generate_speech(text, output_filename):
    communicate = edge_tts.Communicate(text, VOICE, rate="+6%")
    await communicate.save(output_filename)

audio_path = "voiceover.mp3"
asyncio.run(generate_speech(script_data["voice_over_script"], audio_path))

# 4. PROSES GAMBAR & RENDER VIDEO VERTIKAL (1080x1920)
audio_clip = AudioFileClip(audio_path)
total_duration = audio_clip.duration
num_scenes = len(images_data)
scene_duration = total_duration / num_scenes

W, H = 1080, 1920
clips = []

for i, img_item in enumerate(images_data):
    local_img_path = f"img_{i}.jpg"
    
    # Simpan gambar dari Base64 (upload langsung) atau URL
    if img_item.startswith("data:image"):
        header, encoded = img_item.split(",", 1)
        img_bytes = base64.b64decode(encoded)
        img = Image.open(BytesIO(img_bytes)).convert("RGB")
    else:
        resp = requests.get(img_item, timeout=15)
        img = Image.open(BytesIO(resp.content)).convert("RGB")
    
    # Resize gambar agar muat rapi di layar 1080x1920 tanpa gepeng
    img.thumbnail((W - 80, H - 450), Image.Resampling.LANCZOS)
    img.save(local_img_path, quality=95)
    
    # Latar belakang krem hangat sesuai tema Sudut Rapi
    bg_clip = ColorClip(size=(W, H), color=(245, 240, 235)).set_duration(scene_duration)
    
    # Klip foto dengan efek zoom-in perlahan
    img_clip = ImageClip(local_img_path).set_duration(scene_duration)
    img_clip = img_clip.resize(lambda t: 1.0 + 0.04 * (t / scene_duration))
    img_clip = img_clip.set_position(('center', 'center'))
    
    # Teks overlay di bagian bawah foto
    scene_texts = script_data.get("scene_texts", [])
    scene_text = scene_texts[i] if i < len(scene_texts) else ""
    
    if scene_text:
        txt_clip = TextClip(
            scene_text,
            fontsize=52,
            color='white',
            font='DejaVu-Sans-Bold',
            bg_color='#3E3228',
            size=(920, None),
            method='caption'
        ).set_duration(scene_duration).set_position(('center', 1480))
        scene_clip = CompositeVideoClip([bg_clip, img_clip, txt_clip], size=(W, H))
    else:
        scene_clip = CompositeVideoClip([bg_clip, img_clip], size=(W, H))
        
    clips.append(scene_clip)

video = concatenate_videoclips(clips, method="compose").set_audio(audio_clip)

output_video_path = "video_sudut_rapi.mp4"
video.write_videofile(
    output_video_path,
    fps=24,
    codec="libx264",
    audio_codec="aac",
    temp_audiofile="temp-audio.m4a",
    remove_temp=True
)
