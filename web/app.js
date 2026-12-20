// Versi website untuk Vercel: model (TFLite) berjalan langsung di browser.
// Dibuat dari model yang sama dengan web lokal lewat `python src/export_web.py`.

const INTERVAL = 500;     // ms antar tebakan
const CROP = 0.6;         // bagian tengah yang dibaca model, sama dengan kotak putih
const SMOOTH = 0.5;       // perata hasil, supaya tebakan tidak loncat-loncat
const MIN_CONF = 0.5;     // di bawah ini dianggap "belum yakin"

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d", { willReadFrequently: true });
const badge = document.getElementById("badge");
const placeholder = document.getElementById("placeholder");
const loadStatus = document.getElementById("load-status");
const resultBox = document.getElementById("result");
const btnStart = document.getElementById("btn-start");
const btnStop = document.getElementById("btn-stop");
const mirror = document.getElementById("mirror");

const RECYCLE_TEXT = {
  ya: "Bisa didaur ulang",
  khusus: "Daur ulang khusus",
  tidak: "Tidak bisa didaur ulang",
};

let model = null;
let classes = [];
let stream = null;
let timer = null;
let avg = {};             // nama kelas -> peluang rata-rata

async function init() {
  classes = await (await fetch("classes.json")).json();
  showClassList();

  tflite.setWasmPath("https://cdn.jsdelivr.net/npm/@tensorflow/tfjs-tflite@0.0.1-alpha.10/wasm/");
  model = await tflite.loadTFLiteModel("model.tflite");
  loadStatus.textContent = "Kamera belum aktif";
  btnStart.disabled = false;
}

function showClassList() {
  const order = ["Merah", "Hijau", "Kuning", "Biru", "Abu-abu"];
  const sortedClasses = [...classes].sort(
    (a, b) => order.indexOf(a.bin.name) - order.indexOf(b.bin.name)
  );
  document.getElementById("class-grid").innerHTML = sortedClasses.map((c) => `
    <div class="class-item"><span class="class-dot" style="background:${c.bin.color}"></span>
      <div><div class="class-name">${c.name}</div><div class="class-type">${c.bin.jenis}</div></div>
    </div>`).join("");

  const bins = {};
  for (const c of classes) bins[c.bin.name] = c.bin;
  document.getElementById("bin-list").innerHTML = order.filter((n) => bins[n]).map((n) => bins[n]).map((b) => `
    <div class="bin-item"><span class="bin-dot" style="background:${b.color}"></span>
      <div class="bin-text"><span class="bin-title">${b.jenis} (${b.name})</span><span class="bin-desc">${b.desc}</span></div>
    </div>`).join("");
}

// Tebak satu gambar (video atau <img>). Hasil: daftar kelas + peluang, urut dari terbesar.
function predict(source, width, height) {
  const s = Math.min(width, height) * CROP;
  ctx.drawImage(source, (width - s) / 2, (height - s) / 2, s, s, 0, 0, 224, 224);
  const probs = tf.tidy(() => {
    const x = tf.expandDims(tf.cast(tf.browser.fromPixels(canvas), "float32"), 0);
    return model.predict(x).dataSync();
  });
  return classes.map((c, i) => ({ ...c, prob: probs[i] })).sort((a, b) => b.prob - a.prob);
}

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
  timer = setInterval(() => {
    if (video.videoWidth) showResult(predict(video, video.videoWidth, video.videoHeight));
  }, INTERVAL);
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

init().catch((err) => {
  console.error(err);
  loadStatus.textContent = "Model gagal dimuat. Coba muat ulang halaman.";
});