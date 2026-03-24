# Video Prompt System Flow

## Aktor

- `User`: memberi intent, target engine, constraint, dan keputusan render.
- `Codex`: orchestrator utama. Codex menormalisasi input, menjalankan audit, memilih strategi rewrite, memverifikasi hasil, lalu menyiapkan paket prompt final.
- `Ruleset Engine`: layer deterministik untuk scoring, penalti, prioritas revisi, dan adapter per engine.
- `MCP` `(opsional)`: penyedia konteks eksternal seperti docs terbaru, asset registry, render history, policy memory, atau sequence memory.

## Flow

1. `Intake`
   Codex memetakan request user menjadi `prompt`, `engine`, `params`, dan tujuan workflow.
2. `Context Enrichment` `(opsional)`
   Jika ada kebutuhan konteks eksternal, Codex meminta data dari MCP. Jika MCP tidak tersedia, flow tetap lanjut.
3. `Normalization`
   Codex menghapus noise percakapan, mengeksternalisasi param teknis, lalu mengekstrak slot prompt kanonik.
4. `Audit`
   Ruleset engine menghitung skor, penalti, status, dan `rewrite_strategy`.
5. `Decision`
   Codex memutuskan: blok, draft-only, optimize, atau handoff untuk render.
6. `Optimization`
   Codex menerapkan rewrite rules, compression rules, dan adapter spesifik engine.
7. `Verification`
   Ruleset engine mengaudit ulang hasil optimasi untuk membandingkan `before/after`.
8. `Handoff`
   Codex mengembalikan `optimized_prompt`, `params`, `warnings`, `priority_fixes`, dan rekomendasi next step.

## Peran Codex

- bertindak sebagai `controller`, bukan sekadar text rewriter
- memutuskan kapan rules lokal cukup dan kapan konteks eksternal diperlukan
- menjaga agar prompt tetap selaras dengan surface area tiap engine
- menjelaskan alasan perubahan agar optimizer tetap bisa diaudit

## Kapan MCP Dipakai

- saat perilaku engine perlu diverifikasi ke dokumentasi terbaru
- saat prompt memakai asset/character/style yang sudah ada
- saat perlu continuity lintas shot dari history render
- saat organisasi punya policy internal yang harus diterapkan

## Kapan MCP Tidak Wajib

- audit prompt lokal
- kompresi prompt
- rewrite deterministik
- adapter dasar per engine

## CLI

```bash
python video_prompt_system.py flow --engine runway
python video_prompt_system.py audit --engine veo --prompt "..."
python video_prompt_system.py optimize --engine sora --prompt "..."
```
