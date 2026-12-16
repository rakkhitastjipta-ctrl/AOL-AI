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

// Nilai "recycle" mengikuti Pasal 15 Permen PU No. 03/PRT/M/2013
const RECYCLE_TEXT = {
  ya: "Bisa didaur ulang",
  guna: "Bisa digunakan kembali",
  kompos: "Bisa dijadikan kompos",
  khusus: "Limbah B3 (tempat khusus)",
  tidak: "Tidak bisa didaur ulang",
};

// Urutan tempat sampah mengikuti Pasal 15 ayat (1) huruf a-e
const BIN_ORDER = ["Merah", "Hijau", "Kuning", "Biru", "Abu-abu"];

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
  document.getElementById("class-grid").innerHTML = classes.map((c) => `
    <div class="item"><span class="dot" style="background:${c.bin.color}"></span>
      <div><b>${c.name}</b><span class="small muted">${RECYCLE_TEXT[c.recycle]}</span></div>
    </div>`).join("");

  const bins = {};
  for (const c of classes) bins[c.bin.name] = c.bin;
  document.getElementById("bin-list").innerHTML = Object.values(bins)
    .sort((a, b) => BIN_ORDER.indexOf(a.name) - BIN_ORDER.indexOf(b.name))
    .map((b) => `
    <div class="bin"><span class="dot" style="background:${b.color}"></span>
      <b>${b.name}</b>&nbsp;<span class="muted">${b.desc}</span></div>`).join("");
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

  badge.textContent = `${top.name}  ${Math.round(top.prob * 100)}%`;
  badge.style.background = top.bin.color;
  badge.classList.remove("hidden");

  let bars = "";
  for (const r of items.slice(0, 3)) {
    bars += `
      <div class="row"><span>${r.name}</span><span>${Math.round(r.prob * 100)}%</span></div>
      <div class="bar"><div style="width:${r.prob * 100}%;background:${r.bin.color}"></div></div>`;
  }

  const warn = top.prob < MIN_CONF
    ? `<p class="warn">Belum yakin. Dekatkan benda dan pastikan cahaya cukup.</p>`
    : "";

  resultBox.innerHTML = `
    <h3>${top.name}</h3>
    <p class="conf">${Math.round(top.prob * 100)}% yakin</p>
    ${warn}
    <span class="tag ${top.recycle}">${RECYCLE_TEXT[top.recycle]}</span>
    <div class="binbox">
      <div class="swatch" style="background:${top.bin.color}"></div>
      <div><b>Tempat sampah ${top.bin.name}</b><br>
        <span class="small muted">${top.bin.desc}</span></div>
    </div>
    <p class="tip">${top.tip}</p>
    <p class="small muted">3 tebakan teratas</p>
    ${bars}`;
}

btnStart.addEventListener("click", startCamera);
btnStop.addEventListener("click", stopCamera);
mirror.addEventListener("change", () => video.classList.toggle("mirror", mirror.checked));

init().catch((err) => {
  console.error(err);
  loadStatus.textContent = "Model gagal dimuat. Coba muat ulang halaman.";
});