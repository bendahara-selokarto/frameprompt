# Video Prompt Scoring Rubric

Tujuan:

- menilai kualitas prompt video sebelum render
- memprioritaskan perbaikan yang paling berdampak
- menyesuaikan evaluasi dengan perilaku engine

Skala utama:

- nilai per dimensi: `0-5`
- skor akhir: `0-100`
- status: `fail`, `needs_revision`, `good`, `strong`, `production_ready`

## 1. Cara Hitung

Formula dasar:

```text
weighted_score = sum(dimension_score / 5 * dimension_weight)
final_score = clamp(weighted_score - penalties + bonuses, 0, 100)
```

Konversi status:

- `0-49` = `fail`
- `50-69` = `needs_revision`
- `70-84` = `good`
- `85-92` = `strong`
- `93-100` = `production_ready`

Aturan gating:

- jika `subject_clarity <= 1` maka status maksimal `needs_revision`
- jika `action_clarity <= 1` maka status maksimal `needs_revision`
- jika `internal_consistency <= 1` maka status `fail`
- jika `durational_fit <= 1` maka status maksimal `needs_revision`

## 2. Dimensi dan Bobot

### Core Semantic Layer

| Dimension | Weight | Yang Dinilai |
|---|---:|---|
| `subject_clarity` | 14 | Apakah subjek utama jelas, spesifik, dan punya anchor traits |
| `action_clarity` | 14 | Apakah ada satu aksi dominan yang bisa divisualisasikan |
| `environment_context` | 8 | Apakah lokasi, waktu, cuaca, atau ambience cukup jelas |
| `durational_fit` | 10 | Apakah aksi realistis untuk durasi klip |

### Cinematic Control Layer

| Dimension | Weight | Yang Dinilai |
|---|---:|---|
| `camera_definition` | 10 | Shot type, angle, lens, framing, atau camera move |
| `motion_definition` | 10 | Pembedaan antara motion subjek, kamera, dan environment |
| `style_definition` | 8 | Look, medium, aesthetic, grade, realism level |
| `lighting_definition` | 6 | Quality of light, direction, palette, time-of-day |

### Reliability Layer

| Dimension | Weight | Yang Dinilai |
|---|---:|---|
| `internal_consistency` | 10 | Tidak ada kontradiksi antar detail |
| `parameter_hygiene` | 4 | Hal yang seharusnya jadi param/UI tidak dipaksa ke prose |
| `engine_fit` | 6 | Prompt cocok dengan perilaku engine target |

Total bobot = `100`

## 3. Rubrik Skor per Dimensi

### `subject_clarity`

- `0` tidak ada subjek yang jelas
- `1` subjek ada tetapi generik atau ambigu
- `2` subjek jelas namun tanpa anchor traits
- `3` subjek jelas dan punya 1-2 traits pembeda
- `4` subjek kuat, identitas stabil, mudah divisualisasikan
- `5` subjek sangat jelas, spesifik, dan siap dipakai lintas iterasi/edit

### `action_clarity`

- `0` tidak ada aksi
- `1` aksi abstrak atau tidak visual
- `2` aksi visual tetapi terlalu umum
- `3` satu aksi utama jelas
- `4` aksi jelas dengan pacing/beat yang masuk akal
- `5` aksi sangat terarah, temporal, dan tepat untuk klip pendek

### `environment_context`

- `0` tidak ada konteks scene
- `1` konteks sangat umum
- `2` ada lokasi tetapi ambience lemah
- `3` lokasi + ambience cukup jelas
- `4` lokasi, waktu, dan atmosfer saling mendukung
- `5` environment sangat spesifik dan memperkuat shot

### `durational_fit`

- `0` mustahil untuk durasi target
- `1` terlalu padat untuk satu klip
- `2` borderline, mungkin butuh split shot
- `3` cukup realistis
- `4` realistis dan efisien
- `5` sangat selaras dengan ritme klip dan beban model

### `camera_definition`

- `0` tidak ada framing/camera cue
- `1` hanya label samar seperti "cinematic"
- `2` ada shot atau angle tapi belum cukup
- `3` framing atau camera move jelas
- `4` framing, angle, atau move saling mendukung
- `5` grammar kamera presisi dan relevan

### `motion_definition`

- `0` motion tidak jelas
- `1` motion campur aduk
- `2` ada motion tetapi tidak dibedakan
- `3` subject motion jelas
- `4` subject motion dan camera motion jelas dibedakan
- `5` seluruh temporal behavior jelas dan terkendali

### `style_definition`

- `0` tidak ada style cue
- `1` style sangat generik
- `2` style ada tapi tidak actionable
- `3` look cukup jelas
- `4` style konkret dan konsisten dengan scene
- `5` style sangat kuat tanpa mengganggu semantic core

### `lighting_definition`

- `0` tidak ada cue lighting
- `1` lighting samar
- `2` hanya time-of-day tanpa karakter cahaya
- `3` kualitas cahaya cukup jelas
- `4` lighting dan palette kuat
- `5` lighting mendukung mood, readability, dan style

### `internal_consistency`

- `0` prompt saling bertentangan
- `1` banyak konflik besar
- `2` ada beberapa konflik atau redundancy
- `3` sebagian besar konsisten
- `4` konsisten dengan sedikit noise
- `5` sangat koheren dan bebas konflik

### `parameter_hygiene`

- `0` banyak param teknis dicampur ke prose secara salah
- `1` beberapa atribut salah tempat
- `2` hygiene lemah
- `3` cukup rapi
- `4` sebagian besar atribut sudah ditempatkan benar
- `5` semua atribut teknis ada di channel kontrol yang tepat

### `engine_fit`

- `0` prompt melawan perilaku engine
- `1` banyak pola yang tidak cocok
- `2` beberapa mismatch penting
- `3` cukup cocok
- `4` cocok dan memanfaatkan strength engine
- `5` dioptimalkan jelas untuk engine target

## 4. Penalti

Penalti diterapkan setelah skor bobot dasar.

| Rule | Penalty |
|---|---:|
| lebih dari satu aksi utama tanpa pemisahan shot | `-8` |
| lebih dari tiga event temporal besar dalam satu klip | `-10` |
| prompt sangat ambigu atau abstrak | `-8` |
| style dan lighting bertentangan | `-6` |
| camera motion dan subject motion tidak dibedakan | `-6` |
| terlalu banyak subject utama | `-6` |
| negative phrasing pada engine yang tidak mendukung | `-6` |
| terlalu banyak detail ornamental yang tidak mengubah hasil | `-4` |
| durasi/resolusi/aspect ratio/seed diminta lewat prose padahal ada param | `-4` |
| prompt tampak seperti percakapan/perintah, bukan deskripsi visual | `-6` |

Penalti khusus:

- `Firefly`: jika subjek `> 4`, tambah `-8`
- `Runway`: jika prompt command-based atau conversational, tambah `-8`
- `Veo`: jika negative prompt memakai "don't/no" alih-alih daftar elemen, tambah `-4`
- `Sora`: jika multi-shot tidak dipisah block, tambah `-6`
- `Luma`: jika butuh camera motion presisi tetapi frasa motion tidak supported/terlalu longgar, tambah `-4`

## 5. Bonus

| Rule | Bonus |
|---|---:|
| subject punya anchor traits yang jelas | `+2` |
| aksi punya beat/pacing yang eksplisit | `+2` |
| camera grammar relevan dan tidak berlebihan | `+2` |
| prompt membedakan subject motion, camera motion, dan ambience motion | `+2` |
| prompt memanfaatkan fitur native engine dengan benar | `+2` |

Maksimum bonus yang disarankan: `+6`

## 6. Engine-Specific Weight Override

Gunakan bobot default jika engine belum diketahui. Jika engine diketahui, override berikut memberi hasil lebih akurat.

### OpenAI Sora

- naikkan `camera_definition` dari `10` ke `12`
- naikkan `motion_definition` dari `10` ke `11`
- naikkan `style_definition` dari `8` ke `9`
- turunkan `parameter_hygiene` dari `4` ke `3`
- turunkan `environment_context` dari `8` ke `7`

Fokus evaluasi:

- shot block
- action beats
- sinematografi detail
- suitability untuk edit/extend/reference workflow

### Google Veo

- naikkan `engine_fit` dari `6` ke `9`
- naikkan `camera_definition` dari `10` ke `11`
- turunkan `style_definition` dari `8` ke `7`

Fokus evaluasi:

- anatomy prompt lengkap
- kompatibilitas dengan prompt enhancement
- penggunaan `negativePrompt`, `seed`, audio cue bila relevan

### Runway

- naikkan `motion_definition` dari `10` ke `13`
- naikkan `internal_consistency` dari `10` ke `11`
- turunkan `camera_definition` dari `10` ke `9`

Fokus evaluasi:

- visual description vs motion description
- larangan conversational / command style
- simplicity before elaboration

### Adobe Firefly

- naikkan `parameter_hygiene` dari `4` ke `8`
- naikkan `camera_definition` dari `10` ke `11`
- turunkan `internal_consistency` dari `10` ke `8`

Fokus evaluasi:

- kepatuhan pada format `Shot + Character + Action + Location + Aesthetic`
- pemindahan kontrol ke UI bila tersedia
- subject count

### Luma Dream Machine

- naikkan `engine_fit` dari `6` ke `8`
- naikkan `style_definition` dari `8` ke `9`
- turunkan `parameter_hygiene` dari `4` ke `3`

Fokus evaluasi:

- natural language clarity
- board/context awareness
- exact camera motion phrasing bila diperlukan

## 7. Diagnosis Prioritas

Setelah skor dihitung, sistem harus mengeluarkan prioritas revisi.

### Prioritas 1

Jika salah satu terjadi:

- `subject_clarity <= 2`
- `action_clarity <= 2`
- `internal_consistency <= 2`
- `durational_fit <= 2`

Aksi:

- rewrite semantic core dulu
- kurangi event
- pilih satu subject utama
- split jadi beberapa shot bila perlu

### Prioritas 2

Jika salah satu terjadi:

- `camera_definition <= 2`
- `motion_definition <= 2`
- `environment_context <= 2`

Aksi:

- tambah framing
- bedakan gerak kamera vs subjek
- tambahkan lokasi/time/weather

### Prioritas 3

Jika salah satu terjadi:

- `style_definition <= 2`
- `lighting_definition <= 2`
- `parameter_hygiene <= 2`

Aksi:

- perjelas look
- perjelas kualitas cahaya
- pindahkan technical controls ke params/UI

## 8. Output yang Disarankan untuk Sistem

Contoh output evaluator:

```json
{
  "engine": "runway",
  "score": 74,
  "status": "good",
  "dimension_scores": {
    "subject_clarity": 4,
    "action_clarity": 3,
    "environment_context": 3,
    "durational_fit": 2,
    "camera_definition": 3,
    "motion_definition": 2,
    "style_definition": 4,
    "lighting_definition": 3,
    "internal_consistency": 4,
    "parameter_hygiene": 5,
    "engine_fit": 4
  },
  "penalties": [
    {
      "rule": "camera motion and subject motion not clearly separated",
      "value": -6
    }
  ],
  "bonuses": [
    {
      "rule": "subject has clear anchor traits",
      "value": 2
    }
  ],
  "priority_fixes": [
    "Separate subject motion from camera motion",
    "Reduce action density for clip duration"
  ],
  "rewrite_strategy": "simplify_then_rebuild_motion"
}
```

## 9. Aturan Implementasi yang Disarankan

- evaluator harus bekerja dari representasi prompt terstruktur, bukan raw text saja
- evaluator harus mendeteksi konflik, bukan hanya kelengkapan field
- evaluator harus mendukung `engine=generic` saat target belum dipilih
- penalti harus explainable agar optimizer tahu apa yang diperbaiki
- skor akhir tidak cukup; sistem juga harus mengeluarkan `priority_fixes`

## 10. Threshold Operasional

Gunakan threshold ini untuk pipeline:

- `< 50`: blok render
- `50-69`: izinkan hanya mode draft/low-cost
- `70-84`: aman untuk exploratory render
- `85-92`: aman untuk high-value render
- `93+`: aman untuk reference batch atau production candidate

Rekomendasi:

- untuk render mahal, minta `score >= 85`
- untuk ideasi cepat, cukup `score >= 70`
- untuk multi-shot sequence, nilai tiap shot secara terpisah lalu tambah skor sequence-level consistency
