<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sudut Rapi • Auto Video Affiliate</title>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
  <style>
    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background-color: #f5f0eb;
      color: #3e3228;
      max-width: 560px;
      margin: 40px auto;
      padding: 20px;
    }
    .card {
      background: #ffffff;
      padding: 28px;
      border-radius: 16px;
      box-shadow: 0 4px 15px rgba(0,0,0,0.06);
    }
    h2 { margin-top: 0; color: #3e3228; }
    p.sub { color: #7a6858; font-size: 14px; margin-top: -8px; margin-bottom: 20px; }
    label { display: block; font-weight: 600; margin-bottom: 8px; font-size: 14px; }
    input[type="password"], input[type="file"] {
      width: 100%;
      padding: 12px;
      border: 1px solid #d6ccc2;
      border-radius: 10px;
      box-sizing: border-box;
      font-size: 14px;
      background: #fff;
    }
    .preview-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin-top: 14px;
    }
    .preview-grid img, .preview-grid video {
      width: 100%;
      height: 115px;
      object-fit: cover;
      border-radius: 8px;
      border: 1px solid #e3d5ca;
      background: #000;
    }
    button {
      margin-top: 22px;
      width: 100%;
      padding: 15px;
      background-color: #6b5344;
      color: white;
      border: none;
      border-radius: 10px;
      font-size: 16px;
      font-weight: bold;
      cursor: pointer;
    }
    button:hover { background-color: #523e32; }
    button:disabled { background-color: #b5a89e; cursor: not-allowed; }
    .status {
      margin-top: 16px;
      padding: 14px;
      border-radius: 10px;
      font-size: 14px;
      display: none;
      word-break: break-word;
    }
    .token-box {
      background: #faf6f2;
      padding: 12px;
      border-radius: 10px;
      border: 1px dashed #c8b6a6;
      margin-bottom: 18px;
    }
    .result-box {
      display: none;
      margin-top: 20px;
      padding: 18px;
      background: #faf6f2;
      border: 1px solid #d6ccc2;
      border-radius: 12px;
    }
    .result-box video {
      width: 100%;
      max-height: 420px;
      border-radius: 10px;
      background: #000;
      margin-bottom: 12px;
    }
    .btn-download {
      display: block;
      text-align: center;
      background-color: #2e7d32;
      color: white;
      text-decoration: none;
      padding: 13px;
      border-radius: 10px;
      font-weight: bold;
      font-size: 15px;
    }
    .btn-download:hover { background-color: #1b5e20; }
    .history-section {
      margin-top: 25px;
      border-top: 1px solid #e3d5ca;
      padding-top: 15px;
    }
    .history-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 12px;
      background: #faf6f2;
      border-radius: 8px;
      margin-top: 8px;
      font-size: 13px;
    }
    .btn-small {
      width: auto;
      margin: 0;
      padding: 6px 12px;
      font-size: 12px;
      background-color: #6b5344;
    }
  </style>
</head>
<body>
  <div class="card">
    <h2>🏡 Sudut Rapi • Auto Video</h2>
    <p class="sub">Cukup unggah foto atau video produk — naskah & suara diisi otomatis oleh AI.</p>
    
    <div class="token-box">
      <label style="margin-top:0;">GitHub Personal Access Token (Tersimpan otomatis):</label>
      <input type="password" id="ghToken" placeholder="ghp_xxxxxxxxxxxx" />
    </div>

    <label>Pilih Foto atau Video Produk (2–5 file):</label>
    <input type="file" id="mediaInput" accept="image/*,video/mp4,video/*" multiple />
    <div class="preview-grid" id="previewGrid"></div>

    <button id="submitBtn" onclick="triggerWorkflow()">🚀 Buat Video Otomatis Sekarang</button>
    <div class="status" id="statusBox"></div>

    <div class="result-box" id="resultBox">
      <h3 style="margin-top:0;">🎉 Video Affiliate Siap Diunduh!</h3>
      <video id="videoPreview" controls></video>
      <a id="downloadLink" class="btn-download" download="video_sudut_rapi.mp4">⬇️ Download Video MP4</a>
    </div>

    <div class="history-section">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <strong>📂 Riwayat Video Selesai</strong>
        <button class="btn-small" onclick="loadRecentRuns()">🔄 Cek Daftar Terbaru</button>
      </div>
      <div id="historyList" style="margin-top:8px; font-size:13px; color:#6e5d4f;">
        Klik "Cek Daftar Terbaru" untuk mengunduh video yang sudah selesai diproses.
      </div>
    </div>
  </div>

  <script>
    const OWNER = "adit10101010-ops";
    const REPO = "sudut-rapi-bot";
    let selectedFiles = [];
    let pollTimer = null;

    const tokenInput = document.getElementById("ghToken");
    tokenInput.value = localStorage.getItem("sudut_rapi_gh_token") || "";
    tokenInput.addEventListener("change", () => {
      localStorage.setItem("sudut_rapi_gh_token", tokenInput.value.trim());
    });

    document.getElementById("mediaInput").addEventListener("change", function(e) {
      selectedFiles = Array.from(e.target.files).slice(0, 5);
      const grid = document.getElementById("previewGrid");
      grid.innerHTML = "";

      for (const file of selectedFiles) {
        const url = URL.createObjectURL(file);
        if (file.type.startsWith("video/")) {
          const vid = document.createElement("video");
          vid.src = url;
          vid.muted = true;
          grid.appendChild(vid);
        } else {
          const img = document.createElement("img");
          img.src = url;
          grid.appendChild(img);
        }
      }
    });

    function fileToBase64(file) {
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.readAsDataURL(file);
        reader.onload = () => resolve(reader.result.split(",")[1]);
        reader.onerror = (err) => reject(err);
      });
    }

    async function uploadToGitHub(file, index, token, batchId) {
      const base64Content = await fileToBase64(file);
      const ext = file.type.startsWith("video/") ? "mp4" : "jpg";
      const filePath = `temp_images/${batchId}_${index}.${ext}`;

      const res = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/contents/${filePath}`, {
        method: "PUT",
        headers: {
          "Accept": "application/vnd.github+json",
          "Authorization": `Bearer ${token}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: `Upload media ${batchId}_${index}`,
          content: base64Content
        })
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.message || "Gagal mengunggah file ke GitHub");
      }

      return `https://raw.githubusercontent.com/${OWNER}/${REPO}/main/${filePath}`;
    }

    async function triggerWorkflow() {
      const token = tokenInput.value.trim();
      const statusBox = document.getElementById("statusBox");
      const btn = document.getElementById("submitBtn");

      if (!token) return alert("Masukkan GitHub Token terlebih dahulu!");
      if (selectedFiles.length === 0) return alert("Pilih minimal 1 foto atau video!");

      btn.disabled = true;
      btn.innerText = "⏳ Mengunggah File...";
      document.getElementById("resultBox").style.display = "none";
      statusBox.style.display = "block";
      statusBox.style.background = "#fff3cd";

      try {
        const batchId = Date.now();
        const uploadedUrls = [];

        for (let i = 0; i < selectedFiles.length; i++) {
          statusBox.innerText = `Mengunggah file ke-${i + 1} dari ${selectedFiles.length}...`;
          const rawUrl = await uploadToGitHub(selectedFiles[i], i, token, batchId);
          uploadedUrls.push(rawUrl);
        }

        statusBox.innerText = "AI sedang menganalisis produk & merakit video...";
        const triggerTime = new Date().toISOString();

        const response = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/dispatches`, {
          method: "POST",
          headers: {
            "Accept": "application/vnd.github+json",
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            event_type: "generate_video",
            client_payload: {
              media: uploadedUrls
            }
          })
        });

        if (response.status === 204) {
          statusBox.innerHTML = `⏳ <b>AI sedang bekerja...</b> Menganalisis gambar/video, menulis naskah jualan, mengisi suara, & merender video (±1-2 menit).`;
          startPolling(token, triggerTime);
        } else {
          const err = await response.text();
          throw new Error(`HTTP ${response.status}: ${err}`);
        }
      } catch (error) {
        statusBox.style.background = "#f8d7da";
        statusBox.innerText = "❌ Gagal: " + error.message;
        btn.disabled = false;
        btn.innerText = "🚀 Buat Video Otomatis Sekarang";
      }
    }

    function startPolling(token, triggerTime) {
      if (pollTimer) clearInterval(pollTimer);
      const statusBox = document.getElementById("statusBox");
      const btn = document.getElementById("submitBtn");

      pollTimer = setInterval(async () => {
        try {
          const res = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/actions/runs?per_page=5`, {
            headers: {
              "Accept": "application/vnd.github+json",
              "Authorization": `Bearer ${token}`
            }
          });
          const data = await res.json();
          const run = (data.workflow_runs || []).find(r => new Date(r.created_at) >= new Date(Date.parse(triggerTime) - 10000));

          if (run) {
            if (run.status === "completed") {
              clearInterval(pollTimer);
              btn.disabled = false;
              btn.innerText = "🚀 Buat Video Otomatis Sekarang";

              if (run.conclusion === "success") {
                statusBox.style.background = "#d1e7dd";
                statusBox.innerHTML = `✅ <b>Selesai!</b> Sedang menyiapkan pratinjau & tombol unduh...`;
                await downloadArtifactAndPreview(run.id, token, `sudut_rapi_${run.run_number}`);
                statusBox.innerHTML = `✅ <b>Video selesai dirakit!</b> Silakan putar atau unduh di bawah.`;
                loadRecentRuns();
              } else {
                statusBox.style.background = "#f8d7da";
                statusBox.innerHTML = `❌ Proses gagal di server (${run.conclusion}). Cek log di <a href="${run.html_url}" target="_blank">GitHub Actions</a>.`;
              }
            } else {
              statusBox.innerHTML = `⏳ <b>Status server: ${run.status}...</b> AI sedang membaca produk & merakit video...`;
            }
          }
        } catch (e) {
          console.error(e);
        }
      }, 5000);
    }

    async function downloadArtifactAndPreview(runId, token, fileNamePrefix = "video_sudut_rapi") {
      const artRes = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/actions/runs/${runId}/artifacts`, {
        headers: {
          "Accept": "application/vnd.github+json",
          "Authorization": `Bearer ${token}`
        }
      });
      const artData = await artRes.json();
      const artifact = (artData.artifacts || [])[0];
      if (!artifact) return alert("File video tidak ditemukan di artifacts.");

      const zipRes = await fetch(artifact.archive_download_url, {
        headers: { "Authorization": `Bearer ${token}` }
      });
      const zipBlob = await zipRes.blob();
      const zip = await JSZip.loadAsync(zipBlob);
      const mp4File = Object.values(zip.files).find(f => f.name.endsWith(".mp4"));
      if (!mp4File) return alert("File MP4 tidak ditemukan dalam arsip.");

      const mp4Blob = await mp4File.async("blob");
      const videoUrl = URL.createObjectURL(new Blob([mp4Blob], { type: "video/mp4" }));

      const resultBox = document.getElementById("resultBox");
      const videoPreview = document.getElementById("videoPreview");
      const downloadLink = document.getElementById("downloadLink");

      videoPreview.src = videoUrl;
      downloadLink.href = videoUrl;
      downloadLink.download = `${fileNamePrefix}.mp4`;
      resultBox.style.display = "block";
      resultBox.scrollIntoView({ behavior: "smooth" });
    }

    async function loadRecentRuns() {
      const token = tokenInput.value.trim();
      if (!token) return alert("Masukkan GitHub Token dulu!");
      const listEl = document.getElementById("historyList");
      listEl.innerText = "Memuat daftar video...";

      const res = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/actions/runs?per_page=5`, {
        headers: {
          "Accept": "application/vnd.github+json",
          "Authorization": `Bearer ${token}`
        }
      });
      const data = await res.json();
      const runs = (data.workflow_runs || []).filter(r => r.conclusion === "success");

      if (runs.length === 0) {
        listEl.innerText = "Belum ada video yang selesai diproses.";
        return;
      }

      listEl.innerHTML = "";
      runs.forEach((run) => {
        const timeStr = new Date(run.created_at).toLocaleString("id-ID");
        const item = document.createElement("div");
        item.className = "history-item";
        item.innerHTML = `
          <span>🎬 Video #${run.run_number} (${timeStr})</span>
          <button class="btn-small" onclick="downloadArtifactAndPreview(${run.id}, '${token}', 'sudut_rapi_${run.run_number}')">⬇️ Download</button>
        `;
        listEl.appendChild(item);
      });
    }
  </script>
</body>
</html>
