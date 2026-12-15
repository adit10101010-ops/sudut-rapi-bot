import os
import json
import time
import requests
import edge_tts
import asyncio
from PIL import Image
from moviepy.editor import (
    VideoFileClip, ImageClip, AudioFileClip,
    CompositeVideoClip, TextClip, concatenate_videoclips
)
from google import genai

# 1. AMBIL DAFTAR FILE MEDIA DARI DASHBOARD
payload = json.loads(os.getenv("PAYLOAD_DATA", "{}"))
media_urls = payload.get("media", [])

if not media_urls:
    raise ValueError("Tidak ada foto atau video yang dikirim!")

W, H = 1080, 1920
local_files = []
gemini_inputs = []

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 2. UNDUH MEDIA & SIAPKAN UNTUK DILIHAT LANGSUNG OLEH GEMINI VISION
for i, url in enumerate(media_urls):
    is_video = url.lower().endswith((".mp4", ".mov", ".webm"))
    ext = ".mp4" if is_video else ".jpg"
    local_path = f"input_{i}{ext}"

    resp = requests.get(url, timeout=30)
    with open(local_path, "wb") as f:
        f.write(resp.content)

    local_files.append((local_path, is_video))

    if is_video:
        # Upload video ke Gemini File API agar AI bisa menonton isinya
        uploaded = client.files.upload(file=local_path)
        while uploaded.state.name == "PROCESSING":
            time.sleep(2)
            uploaded = client.files.get(name=uploaded.name)
        gemini_inputs.append(uploaded)
    else:
        # Buka foto langsung dengan PIL untuk dibaca Gemini Vision
        img = Image.open(local_path).convert("RGB")
        gemini_inputs.append(img)

# 3. GEMINI VISION: ANALISIS PRODUK DARI VISUAL & BUAT NASKAH OTOMATIS
prompt = f"""
Lihat dan analisis foto/video produk yang dilampirkan ini secara detail (jenis produk, fungsi, desain, warna, dan manfaatnya untuk merapikan rumah).
Buat naskah video TikTok Affiliate (gaya soft-selling, santai, ramah, relatable, durasi sekitar 15-25 detik) untuk akun 'Sudut Rapi':
Jumlah Klip Visual: {len(local_files)}

Format output HARUS JSON murni dengan struktur persis seperti ini:
{{
  "voice_over_script": "Teks narasi lengkap berbahasa Indonesia kasual untuk dibaca narator. Awali dengan hook masalah rumah yang berantakan/sempit, jelaskan produk yang terlihat di video/foto ini sebagai solusinya, sebutkan keunggulannya secara natural tanpa menyebut harga spesifik, dan akhiri dengan ajakan cek keranjang kuning.",
  "scene_texts": [
    "Teks singkat 3-5 kata untuk klip ke-1",
    "Teks singkat 3-5 kata untuk klip ke-2"
  ],
  "tiktok_caption": "Caption menarik untuk postingan TikTok lengkap dengan hashtag relevan seperti #sudutrapi #perabotrumah #racunshopee #homeorganizer"
}}
Pastikan jumlah item di 'scene_texts' sama persis dengan jumlah media ({len(local_files)}).
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=[*gemini_inputs, prompt],
    config={"response_mime_type": "application/json"}
)
script_data = json.loads(response.text)

print("=== CAPTION TIKTOK SIAP SALIN ===")
print(script_data.get("tiktok_caption", ""))
print("=================================")

# 4. EDGE-TTS: GENERATE SUARA NARASI (VOICE-OVER)
VOICE = "id-ID-GadisNeural"

async def generate_speech(text, output_filename):
    communicate = edge_tts.Communicate(text, VOICE, rate="+8%")
    await communicate.save(output_filename)

audio_path = "voiceover.mp3"
asyncio.run(generate_speech(script_data["voice_over_script"], audio_path))

# 5. RAKIT VIDEO VERTIKAL FULL-SCREEN (1080x1920) DARI FOTO MAUPUN VIDEO
audio_clip = AudioFileClip(audio_path)
total_duration = audio_clip.duration
num_clips = len(local_files)
target_scene_dur = total_duration / num_clips

final_clips = []

def fit_fullscreen(clip):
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
    return clip.resize((W, H))

for i, (path, is_video) in enumerate(local_files):
    if is_video:
        clip = VideoFileClip(path).without_audio()
        if clip.duration >= target_scene_dur:
            clip = clip.subclip(0, target_scene_dur)
        else:
            loops = int(target_scene_dur // clip.duration) + 1
            clip = concatenate_videoclips([clip] * loops).subclip(0, target_scene_dur)
        clip = fit_fullscreen(clip)
    else:
        clip = ImageClip(path).set_duration(target_scene_dur)
        clip = fit_fullscreen(clip)
        clip = clip.resize(lambda t: 1.0 + 0.05 * (t / target_scene_dur))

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
