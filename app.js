const surahSelect = document.getElementById("surahSelect");
const readerSelect = document.getElementById("readerSelect");
const loadBtn = document.getElementById("loadBtn");
const statusEl = document.getElementById("status");
const contentEl = document.getElementById("content");
const audioEl = document.getElementById("audio");

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`فشل الطلب: ${response.status}`);
  }
  return response.json();
}

async function loadSurahs() {
  statusEl.textContent = "جاري تحميل قائمة السور...";
  const data = await fetchJson("https://api.alquran.cloud/v1/surah");

  data.data.forEach((surah) => {
    const option = document.createElement("option");
    option.value = surah.number;
    option.textContent = `${surah.number}. ${surah.name} (${surah.englishName})`;
    surahSelect.appendChild(option);
  });

  statusEl.textContent = "تم تحميل السور بنجاح ✅";
}

async function loadSurahDetails() {
  const surahNumber = surahSelect.value;
  const reciter = readerSelect.value;

  if (!surahNumber) {
    statusEl.textContent = "اختر سورة أولاً.";
    return;
  }

  try {
    loadBtn.disabled = true;
    statusEl.textContent = "جاري تحميل الآيات...";
    contentEl.textContent = "";
    audioEl.src = "";

    const textData = await fetchJson(
      `https://api.alquran.cloud/v1/surah/${surahNumber}/ar.alafasy`
    );
    const recitationData = await fetchJson(
      `https://api.alquran.cloud/v1/surah/${surahNumber}/${reciter}`
    );

    const ayatText = textData.data.ayahs
      .map((ayah) => `${ayah.numberInSurah}) ${ayah.text}`)
      .join("\n");

    contentEl.textContent = ayatText;

    const firstAudio = recitationData.data.ayahs.find((ayah) => ayah.audio)?.audio;
    if (firstAudio) {
      audioEl.src = firstAudio;
    }

    statusEl.textContent = `تم تحميل سورة ${textData.data.name} بنجاح.`;
  } catch (error) {
    statusEl.textContent = `حدث خطأ: ${error.message}`;
  } finally {
    loadBtn.disabled = false;
  }
}

loadBtn.addEventListener("click", loadSurahDetails);

loadSurahs().catch((error) => {
  statusEl.textContent = `تعذر تحميل السور: ${error.message}`;
});
