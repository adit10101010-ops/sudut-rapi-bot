import os
import json
import requests
import edge_tts
import asyncio
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip, TextClip, concatenate_videoclips
from google import genai

# 1. AMBIL DATA DARI DASHBOARD
payload = json.loads(os.getenv("PAYLOAD_DATA", "{}"))
product_name = payload.get("product_name", "Perabot Rumah Estetik")
product_price = payload.get("product_price", "Murah Banget")
product_selling_point = payload.get("selling_point", "Bikin rumah makin rapi dan hemat tempat")
media_urls = payload.get("images", [])  # Sekarang berisi URL klip video MP4

if not media_urls:
    raise ValueError("Tidak ada klip video yang dikirim!")

# 2. GEMINI API: BUAT NASKAH VOICE-OVER & TEKS LAYAR
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

prompt = f"""
Buat naskah video TikTok Affiliate (gaya soft-selling, santai, ramah, durasi sekitar 15-25 detik) untuk akun 'Sudut Rapi':
Nama Produk: {product_name}
Harga: {product_price}
Keunggulan: {product_selling_point}
Jumlah Klip Video: {len(media_urls)}

Format output HARUS JSON murni dengan struktur persis seperti ini:
{{
  "voice_over_script": "Teks narasi lengkap berbahasa Indonesia kasual untuk dibaca narator. Awali dengan hook masalah di rumah, jelaskan solusi dari produk ini, sebutkan harganya yang terjangkau, dan akhiri dengan ajakan klik keranjang kuning.",
  "scene_texts": [
    "Teks singkat 3-5 kata untuk klip ke-1",
    "Teks singkat 3-5 kata untuk klip ke-2"
  ],
  "tiktok_caption": "Caption menarik untuk postingan TikTok lengkap dengan hashtag relevan seperti #sudutrapi #perabotrumah #racunshopee #homeorganizer"
}}
Pastikan jumlah item di 'scene_texts' sama persis dengan jumlah klip ({len(media_urls)}).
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
VOICE = "id-ID-GadisNeural"

async def generate_speech(text, output_filename):
    communicate = edge_tts.Communicate(text, VOICE, rate="+8%")
    await communicate.save(output_filename)

audio_path = "voiceover.mp3"
asyncio.run(generate_speech(script_data["voice_over_script"], audio_path))

# 4. GABUNGKAN KLIP VIDEO BERGERAK & RENDER FULL-SCREEN (1080x1920)
audio_clip = AudioFileClip(audio_path)
total_duration = audio_clip.duration
num_clips = len(media_urls)
target_scene_dur = total_duration / num_clips

W, H = 1080, 1920
final_clips = []

for i, vid_url in enumerate(media_urls):
    local_vid_path = f"clip_{i}.mp4"
    resp = requests.get(vid_url, timeout=30)
    with open(local_vid_path, "wb") as f:
        f.write(resp.content)

    clip = VideoFileClip(local_vid_path).without_audio()

    # Sesuaikan durasi tiap klip agar pas mengikuti panjang suara narator
    if clip.duration >= target_scene_dur:
        clip = clip.subclip(0, target_scene_dur)
    else:
        # Ulangi (loop) klip jika durasi klip mentah lebih pendek dari jatah narasi
        loops = int(target_scene_dur // clip.duration) + 1
        clip = concatenate_videoclips([clip] * loops).subclip(0, target_scene_dur)

    # Crop & resize otomatis agar memenuhi layar vertikal 1080x1920 tanpa garis hitam
    clip_ratio = clip.w / clip.h
    target_ratio = W / H
    if clip_ratio > target_ratio:
        new_w = int(clip.h * target_ratio)
        x_center = clip.w / 2
        clip = clip.crop(x1=x_center - new_w / 2, x2=x_center + new_w / 2)
    else:
        new_h = int(clip.w / target_ratio)
        y_center = clip.h / 2
        clip = clip.crop(y1=y_center - new_h / 2, y2=y_center + new_h / 2)

    clip = clip.resize((W, H))

    # Teks overlay gaya TikTok
    scene_texts = script_data.get("scene_texts", [])
    scene_text = scene_texts[i] if i < len(scene_texts) else ""

    if scene_text:
        txt_clip = TextClip(
            scene_text,
            fontsize=54,
            color='white',
            font='DejaVu-Sans-Bold',
            bg_color='#3E3228',
            size=(900, None),
            method='caption'
        ).set_duration(target_scene_dur).set_position(('center', 1420))
        scene_clip = CompositeVideoClip([clip, txt_clip], size=(W, H))
    else:
        scene_clip = clip

    final_clips.append(scene_clip)

video = concatenate_videoclips(final_clips, method="compose").set_audio(audio_clip)

output_video_path = "video_sudut_rapi.mp4"
video.write_videofile(
    output_video_path,
    fps=24,
    codec="libx264",
    audio_codec="aac",
    temp_audiofile="temp-audio.m4a",
    remove_temp=True
)
