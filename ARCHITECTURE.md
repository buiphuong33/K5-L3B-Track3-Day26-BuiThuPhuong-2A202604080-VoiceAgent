# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Âm thanh từ micro trình duyệt đi qua WebRTC (`localhost:7860/client`) vào pipeline Pipecat.
Silero VAD quyết định khi nào người dùng nói xong, STT chuyển đoạn âm thanh thành chữ, LLM gọi
tool `search_knowledge` để tra `knowledge/faq.md` rồi trả lời, TTS đọc câu trả lời và phát lại
qua WebRTC. Mỗi lượt được ghi vào `logs/transcript-<session>.jsonl` gồm câu người dùng, câu bot
(kèm cờ `interrupted`) và latency của lượt đó.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► user aggregator ─► LLM ◄──► search_knowledge ◄── knowledge/faq.md
                                                   │
Loa ◄── WebRTC ◄──────────────────────── TTS ◄─────┘
                                │
          LatencyObserver ──────┴──► logs/transcript-*.jsonl  (user / assistant / latency)
```

`LatencyObserver` ([`src/voice_agent/latency.py`](src/voice_agent/latency.py)) không nằm
trong pipeline mà quan sát frame: lấy `VADUserStoppedSpeakingFrame.timestamp − stop_secs` làm
lúc người dùng thật sự ngừng nói, ghép với `BotStartedSpeakingFrame` kế tiếp để ra latency.

**Domain:** Trợ lý Thiên văn — hỏi đáp kiến thức phổ thông về Hệ Mặt Trời (Mặt Trời, tám hành
tinh, Mặt Trăng, tiểu hành tinh, sao chổi, sao băng, nhật thực, năm ánh sáng, Apollo 11).

**Người dùng mục tiêu:** học sinh, sinh viên, khách tham quan cung thiên văn muốn hỏi nhanh bằng
giọng nói.

**Phạm vi:** chỉ 20 chủ đề trong `knowledge/faq.md`. Câu ngoài phạm vi (giá vàng, thời tiết,
chiêm tinh, bóng đá…) hoặc chi tiết thiên văn không có trong tài liệu thì bot từ chối.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tốt, dùng chung một key OpenAI |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Function calling ổn định, TTFB thấp; temperature thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini`, giọng `marin` | `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | Streaming, đọc tiếng Việt tự nhiên |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Mặc định của Pipecat; cho phép ngắt lời để demo barge-in |
| Knowledge base | 20 mục, tổng hợp từ NASA Solar System Exploration, IAU và SGK Địa lý / Vật lý | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval offline 100% (24/24); 4 câu ngoài phạm vi đều có điểm 0 |

Heading của KB được viết theo từ người dùng hay nói ("hành tinh to lớn nhất", "nằm nghiêng",
"Pluto", "mùa xuân hè thu đông"). Số liệu trong câu trả lời viết theo cách đọc ("150 triệu ki lô
mét", "5 nghìn 500 độ C") để TTS đọc rõ.

## 3. Grounding và an toàn

- **System prompt** ([`src/voice_agent/prompts.py`](src/voice_agent/prompts.py)): trả lời bằng
  tiếng Việt, tối đa 3 câu ngắn, không markdown/emoji/bảng; với mọi câu hỏi kiến thức **phải**
  gọi `search_knowledge` trước và chỉ dùng thông tin tool trả về, không bịa.
- **Khi nào gọi tool:** mọi câu hỏi kiến thức. Chào hỏi, cảm ơn, tạm biệt thì trả lời trực tiếp.
- **`found=false`:** khi không có mục nào đạt `KB_MIN_SCORE`, tool trả `found=false` và prompt
  bắt bot nói "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý chủ đề khác.
- **Tránh trả lời ngoài tài liệu:** tool chỉ trả tối đa `KB_TOP_K=3` mục có điểm ≥ 0.2; điểm IDF
  khiến từ không có trong tài liệu ("vàng", "thời tiết", "hoàng đạo") kéo điểm về 0.
  `LLM_TEMPERATURE=0.3` giảm việc diễn giải thêm.
- **Log:** transcript chỉ ghi text và latency, không ghi audio, không ghi API key. `.env` và
  `logs/*` nằm trong `.gitignore`; test `test_release_safety.py` quét secret trong repo.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot, do `LatencyObserver` ghi tự
động vào transcript; lấy trung bình bằng `voice-agent latency logs/transcript-<session>.jsonl`.
Mỗi cấu hình hỏi cùng 5 câu: (1) "nhiệt độ của mặt trời là bao nhiêu", (2) "hành tinh to nhất
là hành tinh nào", (3) "vì sao sao hỏa có màu đỏ", (4) "tháng mấy có mưa sao băng",
(5) "giá vàng hôm nay bao nhiêu".

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO / 5 | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO / 5 | TODO |
| 2 | `LLM_MODEL=gpt-4.1-nano` | TODO | TODO | TODO / 5 | TODO |
| 3 | `LLM_MAX_TOKENS=120`, `TTS_SPEED=1.15` | TODO | TODO | TODO / 5 | TODO |

Kết luận cấu hình chốt và trade-off: TODO (điền sau khi đo: cấu hình nào cân bằng latency, số
lần bị cắt lời và độ đúng; nếu đổi cấu hình chốt thì cập nhật bảng mục 2)

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Offline: 4/4 câu ngoài phạm vi trả `found=false` (`voice-agent eval`). Bằng giọng: TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 trong system prompt) | TODO |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`: bot dừng phát ngay, nghe câu mới; transcript ghi `interrupted=true` | TODO |
| Provider lỗi 401/429/timeout | Trước khi chạy: `voice-agent check --online` báo key sai / hết quota. Khi đang chạy: Pipecat ghi lỗi ra log terminal, chưa có retry riêng | `check --online`: TODO |
| Người dùng im lặng lâu | Bot im lặng chờ, không tự nói (chưa làm bài nâng cao D) | Có, theo code: không có handler idle trong `bot.py` |

## 6. Reproducibility

- Python 3.13.1 (Windows 11), `pipecat-ai` 1.18.0; CI dùng Python 3.12 trên Ubuntu.
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` (giọng `marin`).
- Lệnh:

```bash
python -m pip install -e ".[dev]"
cp .env.example .env          # điền OPENAI_API_KEY
voice-agent eval              # retrieval offline
voice-agent run               # mở http://localhost:7860/client
voice-agent latency           # latency TB / p90 từ logs/
```

- Phần cứng / mạng khi đo latency: TODO (CPU, RAM, loại mạng, có dùng tai nghe không)
