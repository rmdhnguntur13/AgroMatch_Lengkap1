(() => {
  "use strict";
  const modal = document.getElementById("agro-info-modal");
  if (!modal) return;
  const body = document.getElementById("agro-modal-body");
  const kicker = document.getElementById("agro-modal-kicker");
  const closeButtons = modal.querySelectorAll("[data-modal-close]");
  let lastTrigger = null;

  const crops = {
    "Cabai": {latin:"Capsicum annuum",temp:"15–32 °C (optimum 21–27 °C)",rh:"50–85% (optimum 60–75%)",rain:"600–1.250 mm",elev:"0–1.200 mdpl",age:"130 hari",soil:"Andosol, Regosol, Latosol, Aluvial",texture:"Lempung berpasir, lempung, lempung berliat",note:"Peka terhadap kondisi air berlebih maupun kekurangan air."},
    "Jagung": {latin:"Zea mays",temp:"10–35 °C (optimum 24–30 °C)",rh:"50–85% (optimum 60–80%)",rain:"500–800 mm",elev:"0–1.000 mdpl",age:"135 hari",soil:"Andosol, Latosol, Grumusol, Aluvial, Regosol",texture:"Lempung, lempung berdebu, lempung berliat, lempung berpasir",note:"Ketersediaan air penting terutama pada fase berbunga."},
    "Kentang": {latin:"Solanum tuberosum",temp:"7–25 °C (optimum 15–20 °C)",rh:"60–90% (optimum 75–85%)",rain:"500–700 mm",elev:"1.000–2.000 mdpl",age:"130 hari",soil:"Andosol, Regosol",texture:"Lempung berpasir, lempung berdebu, lempung",note:"Komoditas dataran tinggi yang memerlukan suhu relatif sejuk."},
    "Tomat": {latin:"Solanum lycopersicum",temp:"12–30 °C (optimum 20–25 °C)",rh:"50–85% (optimum 65–80%)",rain:"400–600 mm",elev:"200–1.500 mdpl",age:"130 hari",soil:"Andosol, Regosol, Latosol, Aluvial",texture:"Lempung berpasir, lempung, lempung berdebu",note:"Memerlukan kondisi suhu sesuai dan pasokan air relatif stabil."},
    "Kubis": {latin:"Brassica oleracea",temp:"7–25 °C (optimum 15–20 °C)",rh:"60–90% (optimum 75–85%)",rain:"380–500 mm",elev:"800–2.000 mdpl",age:"110 hari",soil:"Andosol, Regosol, Latosol",texture:"Lempung, lempung berdebu, lempung berliat",note:"Sayuran daun yang umumnya sesuai pada lingkungan sejuk."},
    "Wortel": {latin:"Daucus carota",temp:"7–26 °C (optimum 16–21 °C)",rh:"60–90% (optimum 70–85%)",rain:"400–600 mm",elev:"1.000–1.800 mdpl",age:"110 hari",soil:"Andosol, Regosol",texture:"Lempung berpasir, lempung berdebu",note:"Membutuhkan tanah gembur untuk mendukung pembentukan akar."},
    "Padi": {latin:"Oryza sativa",temp:"15–35 °C (optimum 25–30 °C)",rh:"65–90% (optimum 75–85%)",rain:"1.000–1.500 mm",elev:"0–800 mdpl",age:"150 hari",soil:"Aluvial, Gleisol, Latosol, Grumusol, Regosol",texture:"Liat, lempung berliat, lempung berdebu",note:"Kebutuhan air dan kondisi budidaya berbeda dari komoditas hortikultura."}
  };
  const esc = value => String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  const stat = (label,value) => '<div class="agro-modal-stat"><span>'+label+'</span><strong>'+value+'</strong></div>';

  function open(title, label, content, trigger) {
    lastTrigger = trigger;
    kicker.textContent = label;
    body.innerHTML = content;
    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden","false");
    document.body.classList.add("modal-open");
    modal.querySelector(".agro-modal-close").focus();
  }
  function close() {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden","true");
    document.body.classList.remove("modal-open");
    if (lastTrigger) lastTrigger.focus();
  }

  document.querySelectorAll(".modern-crop-card[data-crop]").forEach(card => {
    const show = () => {
      const name = card.dataset.crop, c = crops[name];
      if (!c) return;
      const image = card.querySelector("img")?.src || "";
      open(name, "PROFIL KOMODITAS / "+c.latin.toUpperCase(),
        '<h2 id="agro-modal-title">'+esc(name)+'</h2><p class="agro-modal-lead">'+esc(c.note)+'</p>'+
        '<div class="agro-modal-stats">'+stat("Suhu acuan",esc(c.temp))+stat("Kelembapan relatif",esc(c.rh))+stat("Curah hujan",esc(c.rain))+stat("Elevasi",esc(c.elev))+stat("Umur acuan",esc(c.age))+'</div>'+
        '<div class="agro-modal-detail-grid"><div><span>Jenis tanah acuan</span><p>'+esc(c.soil)+'</p></div><div><span>Tekstur tanah acuan</span><p>'+esc(c.texture)+'</p></div></div>'+
        '<p class="agro-modal-note">Rentang di atas mengikuti parameter tanaman yang digunakan pada modul analisis AgroMatch. Nilai ini merupakan acuan penyaringan, bukan jaminan hasil budidaya. Kebutuhan radiasi ditampilkan pada data iklim, tetapi belum menjadi komponen skor kesesuaian tanaman.</p>',
        card);
      modal.querySelector(".agro-modal-visual").style.backgroundImage = 'linear-gradient(90deg,rgba(9,34,22,.2),rgba(9,34,22,.12)),url("'+image+'")';
    };
    card.addEventListener("click",show);
    card.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();show();}});
  });

  document.querySelectorAll(".modern-feature-card[data-info]").forEach(card => {
    const show = () => {
      const analysis = card.dataset.info === "analysis";
      const content = analysis
        ? '<h2 id="agro-modal-title">Analisis Agroklimat</h2><p class="agro-modal-lead">Menilai kesesuaian iklim suatu wilayah terhadap kebutuhan acuan tanaman. Informasi tanah dan elevasi juga ditampilkan sebagai gambaran pendukung.</p><div class="agro-method-steps"><div><b>01</b><section><strong>Data masukan</strong><p>Data iklim harian mencakup suhu, kelembapan relatif, curah hujan, dan radiasi matahari. Pengguna memilih wilayah, komoditas, serta tanggal mulai tanam.</p></section></div><div><b>02</b><section><strong>Evaluasi per siklus</strong><p>Suhu dan kelembapan dibandingkan dengan rentang bertingkat; curah hujan siklus dibandingkan dengan rentang acuan tanaman.</p></section></div><div><b>03</b><section><strong>Pembobotan skor</strong><p>Skor dihitung dari suhu (35%), kelembapan relatif (25%), dan curah hujan (40%), lalu dirata-ratakan dari siklus tanam historis yang dianalisis.</p></section></div><div><b>04</b><section><strong>Kelas kesesuaian</strong><p>S1 ≥ 90, S2 ≥ 75, S3 ≥ 60, dan N di bawah 60. Informasi tanah dan elevasi ditampilkan terpisah sebagai data pendukung, bukan bagian dari skor. Radiasi matahari juga ditampilkan, tetapi belum masuk ke perhitungan skor.</p></section></div></div><p class="agro-modal-note">Kelas hasil dibaca sebagai berikut: S1 sangat sesuai, S2 cukup sesuai, S3 sesuai marginal, dan N tidak sesuai berdasarkan rentang acuan yang digunakan.</p><a class="agro-modal-link" href="analisis.html">Buka halaman Analisis ↗</a>'
        : '<h2 id="agro-modal-title">Rekomendasi Waktu Tanam</h2><p class="agro-modal-lead">Membandingkan beberapa tanggal mulai tanam berdasarkan perkiraan kebutuhan air tanaman dan curah hujan historis. DOY (Day of Year) adalah nomor urut hari dalam satu tahun.</p><div class="agro-method-steps"><div><b>01</b><section><strong>Cakupan data</strong><p>27 kabupaten/kota dan tujuh komoditas. Data iklim historis tersedia untuk 2000–2025, sedangkan simulasi siklus tanam lengkap menggunakan tahun tanam 2000–2024.</p></section></div><div><b>02</b><section><strong>Simulasi kandidat DOY</strong><p>Setiap kandidat waktu tanam dievaluasi terhadap data historis pada siklus pertumbuhan tanaman.</p></section></div><div><b>03</b><section><strong>Indikator kebutuhan air</strong><p>Hasil menyajikan ETc (perkiraan kebutuhan air tanaman), curah hujan, perkiraan defisit iklim, dan jumlah hari ketika defisit terjadi.</p></section></div><div><b>04</b><section><strong>Pemilihan waktu</strong><p>Kandidat dengan defisit iklim rata-rata terendah dipilih sebagai rekomendasi utama. Lima kandidat berikutnya disediakan sebagai alternatif.</p></section></div></div><p class="agro-modal-note">Defisit iklim adalah perkiraan bagian kebutuhan air tanaman yang tidak tertutupi curah hujan dalam perhitungan sederhana. Hasil simulasi bukan prakiraan cuaca, bukan pengukuran kekurangan air aktual di lahan, dan bukan jaminan kondisi musim mendatang.</p><a class="agro-modal-link" href="rekomendasi.html">Buka halaman Rekomendasi ↗</a>';
      open(analysis?"Analisis Agroklimat":"Rekomendasi Waktu Tanam",analysis?"METODE / CLIMATE EXPLORATION":"METODE / PLANTING SIMULATION",content,card);
      modal.querySelector(".agro-modal-visual").style.backgroundImage = "";
    };
    card.addEventListener("click",show);
    card.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();show();}});
  });
  closeButtons.forEach(button=>button.addEventListener("click",close));
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&modal.classList.contains("is-open"))close();});
})();