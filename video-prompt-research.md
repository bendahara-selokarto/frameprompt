# Video Prompt Research

Catatan metodologi:

- `[FAKTA]` = tertulis eksplisit pada dokumentasi/blog resmi yang ditautkan.
- `[INFERENSI]` = sintesis dari contoh resmi, perilaku fitur, atau pola yang konsisten, tetapi tidak dinyatakan verbatim oleh platform.
- Cakupan dibatasi pada platform yang memiliki dokumentasi primer prompt paling jelas dan cukup operasional: `OpenAI Sora`, `Google Veo`, `Runway`, `Adobe Firefly`, dan `Luma Dream Machine`.

## 1. Ringkasan Global

- `[FAKTA]` Hampir semua platform efektif bila prompt memuat `subject + action + environment + camera + style/lighting + motion`.
- `[FAKTA]` Semua platform menekankan kejelasan visual, bukan bahasa percakapan, opini abstrak, atau instruksi samar.
- `[FAKTA]` Prompt video berbeda dari prompt image karena harus menjelaskan `perilaku temporal`: gerak subjek, gerak kamera, ritme, atau urutan aksi.
- `[FAKTA]` Banyak atribut sebaiknya diatur lewat parameter/UI, bukan prose prompt: durasi, resolusi, aspect ratio, seed, kamera preset, reference asset.
- `[FAKTA]` Prompt terlalu kompleks sering menurunkan reliabilitas, terutama pada klip pendek dan multi-event.
- `[INFERENSI]` Pola universal terbaik adalah: `tetapkan framing lebih dulu, jangkar subjek, beri satu aksi utama, baru lapiskan environment/style/light/motion`.

**Insight utama lintas platform**

- `[FAKTA]` Model video lebih patuh pada aksi yang `dapat divisualisasikan` daripada abstraksi konseptual.
- `[FAKTA]` Shot pendek dengan satu momen utama hampir selalu lebih stabil daripada prompt yang mencoba merangkum satu adegan panjang.
- `[FAKTA]` Detail berguna jika selaras; detail yang saling bertabrakan justru menurunkan adherence.
- `[INFERENSI]` Semakin native suatu platform terhadap workflow film/video, semakin besar bobot elemen `camera grammar` dan `timing`.

**Pola umum prompt efektif**

- `[FAKTA]` Satu subjek utama atau sedikit subjek yang jelas.
- `[FAKTA]` Satu aksi dominan yang bisa selesai dalam durasi klip.
- `[FAKTA]` Lokasi, waktu, cuaca, atau ambience yang cukup spesifik.
- `[FAKTA]` Framing, angle, dan camera movement yang eksplisit bila penting.
- `[FAKTA]` Style dan lighting ditulis sebagai hasil visual, bukan label samar.
- `[INFERENSI]` Detail tekstur sebaiknya ditempatkan setelah struktur shot terbentuk.

**Kesalahan umum**

- `[FAKTA]` Bahasa ambigu seperti "beautiful", "interesting", "cinematic" tanpa rincian visual.
- `[FAKTA]` Negative phrasing atau larangan verbal di platform yang tidak mendukungnya.
- `[FAKTA]` Multi-event chaining pada video pendek.
- `[FAKTA]` Terlalu banyak subjek atau terlalu banyak perubahan dalam satu prompt.
- `[FAKTA]` Menulis ke prompt sesuatu yang sebenarnya hanya bisa dikontrol lewat parameter/UI.

---

## 2. Analisis per Platform

### OpenAI Sora

**Sumber:**

- https://developers.openai.com/api/docs/guides/video-generation
- https://cookbook.openai.com/examples/sora/sora2_prompting_guide

**Cara Model Memahami Prompt:**

- `[FAKTA]` Prompt mengendalikan `subject, motion, lighting, style`, sedangkan `model`, `size`, dan `seconds` harus diatur sebagai parameter API.
- `[FAKTA]` OpenAI merekomendasikan menyebut `shot type, subject, action, setting, lighting`.
- `[FAKTA]` Prompt yang baik menjelaskan shot seperti storyboard: framing kamera, depth of field, action in beats, lighting, palette.
- `[INFERENSI]` Sora memahami prompt secara `eksplisit-cinematographic`: istilah kamera/lensa/grade dipakai langsung bila jelas, lalu model mengisi detail yang tidak ditentukan.

**Struktur Prompt:**

- `[FAKTA]` Template resmi Sora:
  - prose scene description
  - `Cinematography`
  - `Actions`
  - `Dialogue` bila ada
- `[FAKTA]` Multi-shot boleh, tetapi setiap blok shot sebaiknya dipisah jelas: satu setup kamera, satu aksi subjek, satu resep lighting per blok.

**Elemen Penting:**

- `Subject:` `[FAKTA]` jangkar dengan beberapa detail pembeda agar identitas tetap konsisten.
- `Action:` `[FAKTA]` tulis dalam beats atau counts; satu aksi utama per shot lebih stabil.
- `Environment:` `[FAKTA]` deskripsikan scenery, props, weather, time-of-day jika penting.
- `Camera:` `[FAKTA]` shot size, angle, depth of field, lens, camera move.
- `Style:` `[FAKTA]` style/look sangat efektif bila ditetapkan sejak awal; istilah produksi profesional didukung.
- `Lighting:` `[FAKTA]` jelaskan quality of light dan palette; OpenAI mencontohkan penggunaan anchor warna.
- `Motion:` `[FAKTA]` satu camera move + satu subject action paling mudah diikuti.

**Batasan Teknis:**

- `[FAKTA]` `seconds` yang didokumentasikan di prompt guide: `4`, `8`, `12`, `16`, `20`.
- `[FAKTA]` Resolusi tergantung model; `sora-2-pro` mendukung opsi lebih tinggi daripada `sora-2`.
- `[FAKTA]` `input_reference` harus cocok dengan resolusi target video.
- `[FAKTA]` Character source video terbaik pada `2-4 detik`, `720p-1080p`, rasio `16:9` atau `9:16`, dan maksimal `2` character per generation.
- `[FAKTA]` Video extension hingga `20 detik` per extend, total `120 detik`.
- `[FAKTA]` Dokumen yang ditinjau tidak menyebut token limit atau prompt max length publik.
- `[INFERENSI]` Tidak ada bukti truncation behavior publik; trade-off utamanya adalah semakin panjang prompt, semakin tinggi risiko konflik internal.

**Template / Pola Resmi:**

```text
[Prose scene description]

Cinematography:
Camera shot: [framing/angle]
Mood: [tone]

Actions:
- [Action beat 1]
- [Action beat 2]
- [Action beat 3]

Dialogue:
[short lines if needed]
```

**Anti-Pattern:**

- `[FAKTA]` Dialog panjang yang tidak muat dalam durasi klip.
- `[FAKTA]` Edit prompt yang meminta banyak perubahan sekaligus; OpenAI menyarankan satu perubahan jelas per edit.
- `[FAKTA]` Shot yang gagal lalu tetap dipaksa kompleks; panduan resmi menyarankan freeze camera, sederhanakan action, bersihkan background, lalu tambah kompleksitas bertahap.
- `[INFERENSI]` Banyak shot tanpa pemisahan blok akan menurunkan continuity dan adherence.

**Urutan kata:**

- `[INFERENSI]` Pengaruh urutan kata tampaknya menengah-rendah; yang lebih penting adalah pemisahan blok shot dan kelengkapan elemen visual.

**Detail vs ringkasan:**

- `[FAKTA]` OpenAI menyatakan prompt pendek memberi model lebih banyak creative freedom, sedangkan prompt lebih detail memberi kontrol lebih besar tetapi tidak selalu diikuti dengan andal.

**Karakteristik Khusus:**

- `[FAKTA]` `input_reference` untuk first-frame anchoring.
- `[FAKTA]` `characters` untuk subject consistency lintas shot; nama character harus disebut verbatim di prompt.
- `[FAKTA]` `edits` lebih efektif untuk perubahan kecil terarah.
- `[FAKTA]` `extensions` memakai full source clip sebagai context.
- `[FAKTA]` Dalam sumber yang ditinjau, tidak ada fitur negative prompt atau seed yang didokumentasikan.

---

### Google Veo

**Sumber:**

- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/best-practice
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/turn-the-prompt-rewriter-off

**Cara Model Memahami Prompt:**

- `[FAKTA]` Google memecah prompt Veo ke anatomy yang jelas: `subject`, `action`, `scene/context`, `camera`, `lens/optics`, `visual style`, `temporal elements`, `audio`, dan `negative prompts`.
- `[FAKTA]` Veo memiliki `LLM-based prompt enhancement / prompt rewriter` yang dapat menambah deskripsi video, camera motion, transcription, dan sound effects.
- `[FAKTA]` Prompt enhancement default aktif di `veo-2.0-generate-001`, dan tidak bisa dimatikan pada `Veo 3` dan `Veo 3.1`.
- `[INFERENSI]` Veo bersifat paling `rewrite-assisted`: model tidak hanya membaca prompt, tetapi bisa memperluasnya secara sistematis sebelum generasi.

**Struktur Prompt:**

- `[FAKTA]` Tidak ada satu formula tunggal, tetapi Google merekomendasikan memecah ide ke komponen inti prompt.
- `[FAKTA]` Contoh best practice konsisten memakai pola: `camera/shot + subject + visible emotion/action + scene lighting/mood`.
- `[INFERENSI]` Saat prompt enhancement aktif, struktur semantik lebih penting daripada urutan literal kata.

**Elemen Penting:**

- `Subject:` `[FAKTA]` specificity helps avoid generic outputs.
- `Action:` `[FAKTA]` action adalah verb dari video; bisa movement, interaction, subtle expression.
- `Environment:` `[FAKTA]` scene/context termasuk lokasi, periode, dan atmospheric details.
- `Camera:` `[FAKTA]` Veo mendokumentasikan angle, movement, lens, optical effects secara eksplisit.
- `Style:` `[FAKTA]` style mencakup tone/mood, artistic style, ambiance.
- `Lighting:` `[FAKTA]` lighting adalah subbagian eksplisit dari visual style.
- `Motion:` `[FAKTA]` temporal elements dan direct camera movement didukung; Google juga membedakan camera motion, subject animation, environmental animation.

**Batasan Teknis:**

- `[FAKTA]` Prompt rewriter mengembalikan rewritten prompt di API response hanya bila prompt asli `< 30 kata`.
- `[FAKTA]` Pada doc REST yang ditinjau untuk `veo-2.0-generate-001`, durasi yang diterima adalah `5-8 detik`.
- `[FAKTA]` Optional parameters yang didokumentasikan: `aspectRatio`, `negativePrompt`, `personGeneration`, `resolution` (Veo 3 only), `sampleCount`, `seed`.
- `[FAKTA]` `seed` mendukung generasi deterministik; range `0-4294967295`.
- `[FAKTA]` Dokumen yang ditinjau tidak mempublikasikan token limit/prompt max universal lintas semua versi Veo.
- `[INFERENSI]` Karena ada prompt enhancement, perilaku compression/truncation publik kurang transparan dibanding platform lain.

**Template / Pola Resmi:**

- `[FAKTA]` Google tidak memberi template blok formal, tetapi anatomy resminya setara dengan:

```text
[Camera/shot] of [subject] [action] in [scene/context].
[Lens/optical cues if needed].
[Lighting + mood + artistic style + ambiance].
[Temporal behavior].
[Audio in separate sentence if needed].
```

**Anti-Pattern:**

- `[FAKTA]` Bahasa samar dan filler.
- `[FAKTA]` Menggunakan tanda kutip untuk dialog; Google menyarankan format `Speaker says: text` tanpa quotation marks agar teks tidak dirender di video.
- `[FAKTA]` Multi-event chain untuk video pendek.
- `[FAKTA]` Negative prompt berbentuk perintah seperti `no` atau `don't`; Google menyarankan daftar objek yang tidak diinginkan.

**Urutan kata:**

- `[INFERENSI]` Pengaruh urutan kata lebih rendah daripada coverage komponen prompt, terutama saat prompt enhancement aktif.

**Detail vs ringkasan:**

- `[FAKTA]` Google berulang kali meminta prompt yang clear dan specific.
- `[INFERENSI]` Prompt singkat masih dapat bekerja di Veo, tetapi hasil paling deterministik datang dari prompt yang mengisi anatomy secara lengkap.

**Karakteristik Khusus:**

- `[FAKTA]` `negativePrompt` didukung resmi.
- `[FAKTA]` `seed` didukung resmi.
- `[FAKTA]` `prompt enhancement / rewriter` adalah fitur inti.
- `[FAKTA]` `personGeneration` memengaruhi generation people/faces.
- `[FAKTA]` Audio prompting didukung pada `veo-3.0-generate-001` dan direkomendasikan ditulis dalam kalimat terpisah.

---

### Runway

**Sumber:**

- https://help.runwayml.com/hc/en-us/articles/42460036199443-Text-to-Video-Prompting-Guide
- https://help.runwayml.com/hc/en-us/articles/47313698911891-Introduction-to-Prompting
- https://help.runwayml.com/hc/en-us/articles/30586818553107-Gen-3-Alpha-Prompting-Guide
- https://help.runwayml.com/hc/en-us/articles/30266515017875-Creating-with-Gen-3-Alpha-and-Gen-3-Alpha-Turbo

**Cara Model Memahami Prompt:**

- `[FAKTA]` Runway memecah prompt menjadi dua lapisan inti: `visual descriptions` dan `motion descriptions`.
- `[FAKTA]` Natural language biasanya memberi kontrol lebih baik daripada keyword-only prompts.
- `[FAKTA]` Model membaca secara visual-literal; Runway secara eksplisit melarang gaya conversational dan command-based.
- `[INFERENSI]` Runway adalah engine yang paling jelas memisahkan `apa yang terlihat` vs `bagaimana shot bergerak`.

**Struktur Prompt:**

- `[FAKTA]` Struktur starter resmi untuk text-to-video:

```text
[Camera] shot of [a subject/object] [action] in [environment]. [Supporting component descriptions]
```

- `[FAKTA]` Runway menyatakan urutan dan struktur jauh kurang penting dibanding kejelasan ide.
- `[FAKTA]` Untuk Gen-3 Alpha text-only, struktur legacy yang disarankan:

```text
[camera movement]: [establishing scene]. [additional details]
```

**Elemen Penting:**

- `Subject:` `[FAKTA]` subject appearance adalah komponen visual inti.
- `Action:` `[FAKTA]` subject action adalah komponen motion inti.
- `Environment:` `[FAKTA]` environment adalah komponen visual inti.
- `Camera:` `[FAKTA]` composition/framing dan camera motion adalah komponen eksplisit.
- `Style:` `[FAKTA]` style adalah komponen visual inti; keyword style boleh dipakai jika relevan.
- `Lighting:` `[FAKTA]` lighting adalah komponen visual inti.
- `Motion:` `[FAKTA]` motion style, timing, direction, speed adalah komponen eksplisit; timestamp prompting juga tersedia.

**Batasan Teknis:**

- `[FAKTA]` Runway menyatakan tidak ada panjang prompt ideal; fokus pada clarity, bukan word count.
- `[FAKTA]` Runway menyatakan awal prompt tidak diprioritaskan; order elemen tidak penting.
- `[FAKTA]` Pada halaman `Gen-3 Alpha`, batas text prompt adalah `1000 characters`.
- `[FAKTA]` Pada image+text prompting, prompt sebaiknya fokus pada movement dan tidak perlu mendeskripsikan isi input image.
- `[INFERENSI]` Untuk model Gen-4.5, docs yang ditinjau tidak mempublikasikan char/token limit baru; limit eksplisit yang tersedia adalah legacy Gen-3.

**Template / Pola Resmi:**

```text
[Camera] shot of [subject] [action] in [environment]. [Lighting/style/composition/motion details]
```

- `[FAKTA]` Timestamp prompting dapat ditambahkan setelah deskripsi natural language untuk mengarahkan urutan aksi.

**Anti-Pattern:**

- `[FAKTA]` Conversational prompts.
- `[FAKTA]` Command-based prompts.
- `[FAKTA]` Negative phrasing; Gen-3 Alpha secara eksplisit menyebut negative prompts tidak didukung.
- `[FAKTA]` Ambiguous/conceptual language.
- `[FAKTA]` Conflicting instructions.
- `[FAKTA]` Extremely complex multi-paragraph prompts yang over-constrained.
- `[FAKTA]` JSON formatting dianggap placebo; yang penting adalah detail prompt, bukan format JSON-nya.

**Urutan kata:**

- `[FAKTA]` Runway menyatakan order elemen tidak penting; beginning of prompt tidak diprioritaskan.

**Detail vs ringkasan:**

- `[FAKTA]` Runway menyarankan mulai sederhana dan menambah detail bertahap.
- `[FAKTA]` Prompt terlalu panjang dapat menciptakan konflik internal dan mengurangi creative freedom.

**Karakteristik Khusus:**

- `[FAKTA]` `timestamp prompting` untuk timing sequence.
- `[FAKTA]` Camera control/camera terms sangat penting di ekosistem Runway.
- `[FAKTA]` Image-to-video membutuhkan pendekatan prompt berbeda: fokus pada motion.
- `[FAKTA]` Dalam sumber yang ditinjau, negative prompt resmi hanya disebut `tidak didukung` pada Gen-3 Alpha; tidak ada seed control yang didokumentasikan pada halaman prompt yang ditinjau.

---

### Adobe Firefly

**Sumber:**

- https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/writing-effective-text-prompts-for-video-generation.html
- https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-text-prompts.html
- https://helpx.adobe.com/firefly/work-with-audio-and-video/work-with-video/about-generate-video.html

**Cara Model Memahami Prompt:**

- `[FAKTA]` Adobe menyarankan penggunaan kata sebanyak mungkin untuk spesifik pada `lighting, cinematography, color grade, mood, aesthetic style`, tetapi prompt tetap harus terstruktur dan concise.
- `[FAKTA]` Struktur prompt resmi Firefly adalah `Shot Type Description + Character + Action + Location + Aesthetic`.
- `[FAKTA]` Firefly juga memberi kontrol UI untuk shot size, camera angle, camera motion, style preset, seed, dan composition reference.
- `[INFERENSI]` Firefly adalah engine yang paling `hybrid`: prompt tekstual penting, tetapi banyak hasil final sangat dipengaruhi kontrol UI terpisah.

**Struktur Prompt:**

```text
Shot Type Description + Character + Action + Location + Aesthetic
```

- `[FAKTA]` `Shot Type Description` mencakup perspective dan camera movement.
- `[FAKTA]` `Aesthetic` mencakup ambience dan depth of field.

**Elemen Penting:**

- `Subject:` `[FAKTA]` Firefly menyebutnya `Character Description`: identitas, penampilan, pakaian, emosi.
- `Action:` `[FAKTA]` gunakan verbs dan adverbs yang spesifik untuk pacing/rhythm.
- `Environment:` `[FAKTA]` location, weather, terrain, context story.
- `Camera:` `[FAKTA]` shot type, camera angle, camera motion dapat ditulis di prompt atau dipilih di UI.
- `Style:` `[FAKTA]` visual tone seperti realistic, cinematic, animated, surreal.
- `Lighting:` `[FAKTA]` lighting, color grade, time of day, weather memengaruhi mood.
- `Motion:` `[FAKTA]` camera motion bisa eksplisit di prompt; default tidak ada prescribed camera motion jika tidak dipilih atau dideskripsikan.

**Batasan Teknis:**

- `[FAKTA]` `Generate Video FAQ` yang di-update `Sep 4, 2025` menyebut prompt harus minimal `8 words` dan maksimal `1800 characters`.
- `[FAKTA]` Halaman `Writing effective text prompts...` menyebut maksimum `1800 words`.
- `[FAKTA]` Firefly video UI mendokumentasikan resolusi `540p`, `720p`, `1080p`.
- `[FAKTA]` Aspect ratio: `16:9`, `9:16`, `1:1`.
- `[FAKTA]` Frame rate default `24 FPS`.
- `[FAKTA]` Lebih dari `4` subject sering membingungkan Firefly.
- `[INFERENSI]` Karena dua dokumen resmi Adobe tidak konsisten (`1800 characters` vs `1800 words`), aturan sistem yang aman adalah memakai batas yang lebih ketat: `>= 8 words` dan `<= 1800 characters`.
- `[INFERENSI]` Karena camera/style juga bisa dikendalikan lewat UI, truncation prompt bukan satu-satunya sumber kegagalan; konflik prompt-vs-control juga relevan.

**Template / Pola Resmi:**

```text
[Shot Type Description] + [Character] + [Action] + [Location] + [Aesthetic]
```

**Anti-Pattern:**

- `[FAKTA]` Ambiguitas visual.
- `[FAKTA]` Terlalu banyak subject.
- `[FAKTA]` Mengandalkan camera motion yang tersirat; Firefly menyebut default-nya tidak ada prescribed camera motion.
- `[INFERENSI]` Menumpuk prompt panjang tanpa memanfaatkan shot/style/camera UI akan membuang kontrol yang sudah tersedia.

**Urutan kata:**

- `[INFERENSI]` Urutan kata tampaknya cukup penting pada tahap authoring karena Adobe mengajarkan struktur tetap `Shot + Character + Action + Location + Aesthetic`, tetapi sebagian kontrol juga bisa dipindah ke UI.

**Detail vs ringkasan:**

- `[FAKTA]` Adobe mendorong prompt yang spesifik pada camera, lighting, color grade, mood, dan style.
- `[INFERENSI]` Sweet spot Firefly adalah prompt padat-terstruktur, bukan paragraf panjang bebas.

**Karakteristik Khusus:**

- `[FAKTA]` `Enhance prompt`.
- `[FAKTA]` `Style presets`.
- `[FAKTA]` `Seed`.
- `[FAKTA]` `Composition reference video`.
- `[FAKTA]` `Shot size`, `camera angle`, dan `camera motion` tersedia sebagai kontrol UI.
- `[FAKTA]` Untuk menampilkan teks di video, Adobe menyarankan meletakkan teks di dalam tanda kutip ganda.
- `[FAKTA]` Dalam sumber yang ditinjau, tidak ada negative prompt resmi yang didokumentasikan.

---

### Luma Dream Machine

**Sumber:**

- https://lumalabs.ai/learning-hub/best-practices
- https://docs.lumalabs.ai/docs/faq
- https://docs.lumalabs.ai/docs/errors
- https://lumalabs.ai/learning-hub/how-to-use-camera-motion
- https://lumalabs.ai/learning-hub/how-to-use-extend

**Cara Model Memahami Prompt:**

- `[FAKTA]` Luma menyarankan prompt berbentuk natural, detailed language.
- `[FAKTA]` Style, mood, lighting, dan descriptive adjectives meningkatkan akurasi hasil.
- `[FAKTA]` Dream Machine menyimpan `context within a board`, sehingga generasi sebelumnya memengaruhi workflow iteratif.
- `[FAKTA]` Camera dikontrol oleh language; API bahkan menyediakan endpoint daftar supported camera motion strings.
- `[INFERENSI]` Dibanding platform lain, Luma paling context-sensitive pada workflow sesi/board, bukan hanya satu prompt tunggal.

**Struktur Prompt:**

- `[FAKTA]` Tidak ada template resmi kaku.
- `[FAKTA]` Luma merekomendasikan natural language yang menjelaskan apa yang diinginkan dengan detail visual.
- `[INFERENSI]` Struktur paling aman untuk Luma adalah kalimat natural yang memuat `subject + action + style/mood + lighting + camera`, lalu ditambah reference/tool bila perlu.

**Elemen Penting:**

- `Subject:` `[FAKTA]` harus cukup spesifik; Luma mendorong penambahan elemen visual dan adjectives.
- `Action:` `[FAKTA]` Modify/Reply/Extend semua bekerja lewat arahan perubahan atau perkembangan adegan.
- `Environment:` `[FAKTA]` dijelaskan lewat elemen scene dan context retained di board.
- `Camera:` `[FAKTA]` bisa dikontrol lewat language; supported motions termasuk `Pan`, `Orbit`, `Crane`, `Move`, `Push In/Pull Out`.
- `Style:` `[FAKTA]` ada preset `Styles` seperti `Anime` atau `Cinematic`, plus reusable aesthetic keywords.
- `Lighting:` `[FAKTA]` docs resmi mendorong menyebut lighting dan mood secara eksplisit.
- `Motion:` `[FAKTA]` camera motion sangat sentral; extend juga bisa natural continuation atau directed continuation.

**Batasan Teknis:**

- `[FAKTA]` Jika tidak ada keyframe image, prompt wajib.
- `[FAKTA]` Prompt minimum `3 characters`.
- `[FAKTA]` Prompt maximum `5000 characters`.
- `[FAKTA]` Dokumen yang ditinjau tidak mendokumentasikan token limit publik.
- `[FAKTA]` Exact camera motion strings didukung; frasa mirip juga bisa bekerja tetapi dapat mismatch.
- `[INFERENSI]` Karena board context retained, kebutuhan detail prompt bisa turun pada iterasi lanjutan.

**Template / Pola Resmi:**

- `[FAKTA]` Tidak ada template blok formal.
- `[INFERENSI]` Pola praktis yang sesuai docs:

```text
[Natural scene sentence]. [Style/mood]. [Lighting]. [Camera motion if needed].
```

**Anti-Pattern:**

- `[FAKTA]` Prompt terlalu pendek atau terlalu vague.
- `[FAKTA]` Mengandalkan frasa camera yang longgar saat membutuhkan gerak presisi; docs mengakui frasa mirip bisa mismatch.
- `[INFERENSI]` Mengabaikan board context dapat menyebabkan prompt terlalu redundant atau melawan konteks generasi sebelumnya.

**Urutan kata:**

- `[INFERENSI]` Urutan kata tampaknya relatif fleksibel selama natural language tetap jelas dan camera/style cues terbaca.

**Detail vs ringkasan:**

- `[FAKTA]` Luma mendorong detailed language dan descriptive adjectives.
- `[INFERENSI]` Pada iterasi lanjut, prompt bisa lebih ringkas karena board context sudah menyimpan konteks visual sebelumnya.

**Karakteristik Khusus:**

- `[FAKTA]` `Styles`.
- `[FAKTA]` `Character Reference` via `@character`.
- `[FAKTA]` `Visual Reference` via `@style`.
- `[FAKTA]` `Camera Motion`.
- `[FAKTA]` `Extend & Keyframes`.
- `[FAKTA]` `Loop`.
- `[FAKTA]` Pada Extend, prompt bisa dikosongkan untuk natural continuation.
- `[FAKTA]` Dalam sumber yang ditinjau, tidak ada negative prompt atau seed yang didokumentasikan.

---

## 3. Perbandingan Antar Platform

**Kesamaan:**

- `[FAKTA]` Semua platform menghargai prompt yang konkret, visual, dan bebas ambiguitas.
- `[FAKTA]` Semua platform menganggap `motion` sebagai lapisan penting yang membedakan video dari image prompting.
- `[FAKTA]` Semua platform memburuk ketika prompt menggabungkan terlalu banyak event atau instruksi yang saling bertentangan.
- `[FAKTA]` Semua platform punya bentuk kontrol non-prompt: parameter API, UI camera controls, references, atau edit/extend workflows.

**Perbedaan:**

- `[FAKTA]` `Veo` paling kuat pada anatomy formal + prompt rewriting + negative prompt + seed.
- `[FAKTA]` `Runway` paling eksplisit bahwa order tidak penting dan prompt harus dipahami sebagai deskripsi visual-movement, bukan percakapan.
- `[FAKTA]` `Sora` paling kaya untuk briefing sinematik detail, edit-by-delta, character reuse, dan shot-block composition.
- `[FAKTA]` `Firefly` paling UI-assisted dengan shot size/angle/motion/style preset/seed sebagai kontrol terpisah.
- `[FAKTA]` `Luma` paling context-retentive pada board workflow dan natural-language iteration.

**Implikasi:**

- `[INFERENSI]` Prompt Optimization System tidak boleh hanya menghasilkan satu string generik; sistem harus memetakan prompt ke `engine surface area`.
- `[INFERENSI]` Render terbaik diperoleh bila detail prompt dipisahkan dari `parameterizable controls`.
- `[INFERENSI]` Engine dengan prompt enhancement kuat membutuhkan strategi berbeda dari engine yang lebih literal.

---

## 4. Universal Prompt Structure

**Struktur ideal:**

- `[INFERENSI]`

```text
[Shot/framing + camera angle]
[Primary subject + 2-4 anchor traits]
[Single main action + timing beats]
[Environment/location + time/weather]
[Camera motion]
[Style/look]
[Lighting + palette]
[Secondary environmental motion or audio cue if needed]
```

**Prioritas elemen:**

1. `[INFERENSI]` `Subject + action` karena ini inti semantic shot.
2. `[INFERENSI]` `Camera + environment` karena ini membentuk komposisi dan readable motion.
3. `[INFERENSI]` `Style + lighting` karena ini menambah tone tanpa merusak semantic core.
4. `[INFERENSI]` `Texture/detail micro` hanya setelah tiga level di atas jelas.

---

## 5. Engine-Specific Strategy

### OpenAI Sora

- `Strategi optimasi:` `[INFERENSI]` tulis seperti brief sinematografi; pisahkan shot block; gunakan edits/extensions untuk refinemen bertahap.
- `Fokus utama:` `[FAKTA]` framing, action beats, lighting, palette, continuity.
- `Hal kritis:` `[FAKTA]` jangan memaksa durasi/resolusi lewat prose; gunakan parameter API.

---

### Google Veo

- `Strategi optimasi:` `[INFERENSI]` bangun prompt dari anatomy komponen; manfaatkan prompt enhancement bila ingin ekspansi otomatis; gunakan negative prompt dan seed saat perlu kontrol.
- `Fokus utama:` `[FAKTA]` clarity, single scene, camera/lens/style grammar.
- `Hal kritis:` `[FAKTA]` jangan pakai quotation marks untuk speech; negative prompt harus berupa daftar elemen, bukan kalimat larangan.

---

### Runway

- `Strategi optimasi:` `[INFERENSI]` mulai dari visual + motion core; tambah detail bertahap; gunakan timestamps untuk urutan aksi.
- `Fokus utama:` `[FAKTA]` deskripsi visual literal dan deskripsi gerak.
- `Hal kritis:` `[FAKTA]` hindari prompt percakapan, command-based, negative phrasing, dan detail yang saling konflik.

---

### Adobe Firefly

- `Strategi optimasi:` `[INFERENSI]` gunakan prompt untuk scene semantics, lalu delegasikan shot/angle/motion/style/seed ke UI/control field jika tersedia.
- `Fokus utama:` `[FAKTA]` format `Shot + Character + Action + Location + Aesthetic`.
- `Hal kritis:` `[FAKTA]` lebih dari empat subjek sering membingungkan model.

---

### Luma Dream Machine

- `Strategi optimasi:` `[INFERENSI]` pakai natural language singkat tapi spesifik, eksploit board context, styles, references, dan exact camera motion strings.
- `Fokus utama:` `[FAKTA]` style/mood/lighting + camera language.
- `Hal kritis:` `[FAKTA]` saat butuh motion presisi, gunakan camera motions yang didukung; prompt terlalu vague mudah drift.

---

## 6. Insight untuk Prompt Optimization System

**Prompt Auditor:**

- `[INFERENSI]` Checklist validasi:
  - Ada satu subject utama?
  - Ada satu aksi utama yang realistis untuk durasi klip?
  - Ada lokasi/waktu/cuaca atau ambience?
  - Ada pembedaan jelas antara `subject motion` dan `camera motion`?
  - Ada style/look dan lighting yang konkret?
  - Ada konflik internal antar detail?
  - Ada terlalu banyak event dalam satu clip?
  - Ada atribut yang seharusnya dipindah ke params/UI?
  - Ada negative phrasing yang perlu dikonversi?
  - Untuk Firefly: subject > 4?

**Prompt Optimizer:**

- `[INFERENSI]` Aturan kompresi:
  - hapus filler, politeness, dan kalimat percakapan
  - hapus sinonim berulang yang tidak menambah constraint
  - ubah abstraksi menjadi visual descriptors
  - pisahkan multi-event menjadi shot list
  - pindahkan resolution/duration/seed/aspect ratio ke parameter
- `[INFERENSI]` Aturan prioritas:
  - pertahankan `subject/action` terlebih dahulu
  - lalu `camera/environment`
  - lalu `style/lighting`
  - detail tekstur dan ornamen terakhir
  - konversi negative request menjadi positive phrasing kecuali engine mendukung negative prompt eksplisit

**Prompt Generator:**

- `[INFERENSI]` Template dasar lintas engine:

```text
[Shot type/angle] of [subject with anchor traits] [doing one main action] in [location + time/weather].
[Camera motion].
[Style/look].
[Lighting + palette].
[Optional environmental motion/audio cue].
```

- `[INFERENSI]` Sistem internal sebaiknya menyimpan prompt dalam bentuk terstruktur:
  - `subject`
  - `action`
  - `environment`
  - `camera_shot`
  - `camera_motion`
  - `style`
  - `lighting`
  - `temporal`
  - `audio`
  - `negative`
  - `params`
- `[INFERENSI]` Lalu renderer engine-specific mengubah struktur itu menjadi surface form per platform.

---

## 7. Prompt Failure Analysis

- `[INFERENSI]` Penyebab utama kegagalan prompt:
  - semantic core lemah: subject/action tidak jelas
  - prompt mencoba terlalu banyak hal dalam klip pendek
  - style dan lighting bertentangan
  - prompt menyuruh model "jangan" tanpa dukungan negative prompt resmi
  - camera motion tidak dibedakan dari action subjek
  - durasi/seed/aspect ratio diminta lewat prose, bukan parameter
  - terlalu banyak subject atau perubahan identitas karakter

- `[INFERENSI]` Jenis kesalahan paling mahal:
  - generate resolusi/durasi tinggi sebelum validasi ide dasar
  - multi-shot prompt yang seharusnya dipecah menjadi beberapa clip
  - terus melakukan full rerender untuk perubahan kecil padahal engine punya edit/extend/reference workflow
  - tidak menggunakan seed/negative prompt/reference ketika engine mendukungnya

- `[INFERENSI]` Dampak panjang prompt terhadap hasil:
  - terlalu pendek: output kreatif tetapi drift tinggi
  - moderat dan terstruktur: sweet spot terbaik
  - terlalu panjang: risiko konflik, adherence parsial, dan motion menjadi tidak fokus
  - berbeda per engine:
    - `Sora`: detail tinggi berguna, tetapi bisa mengurangi reliabilitas jika over-specified
    - `Veo`: prompt enhancement dapat membantu prompt pendek
    - `Runway`: prompt terlalu panjang mudah menciptakan conflict
    - `Firefly`: detail membantu, tetapi sebaiknya sebagian kontrol dipindah ke UI
    - `Luma`: prompt panjang dimungkinkan, tetapi iterasi berbasis context sering lebih efisien
