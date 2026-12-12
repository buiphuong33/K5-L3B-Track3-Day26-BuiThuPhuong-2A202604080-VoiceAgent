# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Bùi Thu Phương — 2A202604080
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ lý Thiên văn — hỏi đáp kiến thức phổ thông về Hệ Mặt Trời

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1LrEW529a_OF7AH3znmOiBSPkkc8Une63/view?usp=sharing

## Bài nâng cao đã làm

**C. Đo latency tự động.** Observer Pipecat trong
[`src/voice_agent/latency.py`](../src/voice_agent/latency.py) ghi latency mỗi lượt (từ lúc người
dùng thật sự ngừng nói đến lúc bot phát tiếng) vào transcript JSONL. Lệnh
`voice-agent latency [file...]` in latency trung bình, p50, p90, max. Test:
[`tests/test_latency.py`](../tests/test_latency.py) (7 test).

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Soạn nháp `knowledge/faq.md` và `eval/questions.json`; viết module đo latency `src/voice_agent/latency.py`, lệnh `voice-agent latency` và test; soạn khung `ARCHITECTURE.md`, `docs/EVALUATION.md`. Số liệu latency, transcript và kết quả nói do em tự đo, không do AI tạo. |
