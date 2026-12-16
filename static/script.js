// Kamera tampil langsung di browser. Setiap INTERVAL ms, satu gambar
// dikirim ke server (/predict) dan hasilnya ditampilkan.

const INTERVAL = 500;     // ms antar tebakan
const SEND_SIZE = 960;    // lebar gambar yang dikirim (cukup besar supaya kotak tengah tetap tajam)
const SMOOTH = 0.5;       // perata hasil, supaya tebakan tidak loncat-loncat
const MIN_CONF = 0.5;     // di bawah ini dianggap "belum yakin"

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const badge = document.getElementById("badge");
const placeholder = document.getElementById("placeholder");
const resultBox = document.getElementById("result");
const btnStart = document.getElementById("btn-start");
const btnStop = document.getElementById("btn-stop");
const mirror = document.getElementById("mirror");

let stream = null;
let timer = null;
let busy = false;
let avg = {};             // nama kelas -> peluang rata-rata

const RECYCLE_TEXT = {
  ya: "Bisa didaur ulang",
  khusus: "Daur ulang khusus",
  tidak: "Tidak bisa didaur ulang",
};

async function startCamera() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 1920 }, height: { ideal: 1080 } },
      audio: false,
    });
  } catch (err) {
    alert("Kamera tidak bisa dibuka. Pastikan izin kamera sudah diberikan.");
    return;
  }
  video.srcObject = stream;
  placeholder.classList.add("hidden");
  btnStart.disabled = true;
  btnStop.disabled = false;
  avg = {};
  timer = setInterval(sendFrame, INTERVAL);
}

function stopCamera() {
  clearInterval(timer);
  if (stream) stream.getTracks().forEach((t) => t.stop());
  stream = null;
  video.srcObject = null;
  placeholder.classList.remove("hidden");
  badge.classList.add("hidden");
  btnStart.disabled = false;
  btnStop.disabled = true;
}

function sendFrame() {
  if (busy || !video.videoWidth) return;
  busy = true;

  // ambil gambar dari video, diperkecil supaya cepat dikirim
  const scale = SEND_SIZE / video.videoWidth;
  canvas.width = SEND_SIZE;
  canvas.height = Math.round(video.videoHeight * scale);
  canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);

  canvas.toBlob(async (blob) => {
    const form = new FormData();
    form.append("image", blob, "frame.jpg");
    try {
      const res = await fetch("/predict", { method: "POST", body: form });
      if (res.ok) showResult(await res.json());
    } catch (err) {
      console.error(err);
    }
    busy = false;
  }, "image/jpeg", 0.85);
}

function showResult(list) {
  // ratakan dengan hasil sebelumnya
  for (const r of list) {
    avg[r.name] = avg[r.name] === undefined ? r.prob : SMOOTH * avg[r.name] + (1 - SMOOTH) * r.prob;
  }
  const items = list
    .map((r) => ({ ...r, prob: avg[r.name] }))
    .sort((a, b) => b.prob - a.prob);
  const top = items[0];

  // jumlahkan peluang per jenis sampah (5 jenis Permen PU No. 03/PRT/M/2013)
  const groups = {};
  for (const r of items) {
    const g = groups[r.bin.jenis] || (groups[r.bin.jenis] = { ...r.bin, prob: 0 });
    g.prob += r.prob;
  }
  const jenis = Object.values(groups).sort((a, b) => b.prob - a.prob);
  const best = jenis[0];

  badge.textContent = `${best.jenis}  ${Math.round(best.prob * 100)}%`;
  badge.style.background = best.color;
  badge.classList.remove("hidden");

  let bars = "";
  for (const g of jenis.slice(0, 3)) {
    const p = Math.min(g.prob, 1);
    bars += `
      <div class="prob-row">
        <div class="prob-header">
          <span class="prob-label">${g.jenis}</span>
          <span class="prob-value">${Math.round(p * 100)}%</span>
        </div>
        <div class="prob-bar-bg">
          <div class="prob-bar-fill" style="width:${p * 100}%;background:${g.color}"></div>
        </div>
      </div>`;
  }

  const warn = best.prob < MIN_CONF
    ? `<p class="warn">Belum yakin. Dekatkan benda dan pastikan cahaya cukup.</p>`
    : "";

  resultBox.innerHTML = `
    <div class="result-header">
      <h3>${best.jenis}</h3>
      <p class="conf">${Math.round(Math.min(best.prob, 1) * 100)}%</p>
      <p class="conf-label">tingkat keyakinan</p>
    </div>
    ${warn}
    <div class="bin-display">
      <div class="bin-header">
        <div class="bin-swatch" style="background:${best.color}"></div>
        <div class="bin-info">
          <h4>Tempat sampah ${best.name}</h4>
          <p>${best.desc}</p>
        </div>
      </div>
    </div>
    <div class="detected-item">
      <p>Terdeteksi sebagai: <strong>${top.name}</strong> (${Math.round(top.prob * 100)}%)</p>
    </div>
    <div class="tip-box"><p>${top.tip}</p></div>
    <div class="probabilities">
      <h4>3 jenis teratas</h4>
      ${bars}
    </div>`;
}

btnStart.addEventListener("click", startCamera);
btnStop.addEventListener("click", stopCamera);
mirror.addEventListener("change", () => video.classList.toggle("mirror", mirror.checked));
