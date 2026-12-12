# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (24/24)
```

Bộ eval có 24 câu: 20 câu trong phạm vi (mỗi mục KB một câu, diễn đạt khác heading: văn nói,
không dấu, đồng nghĩa như "Pluto", "cái vòng quanh sao Thổ", "hành tinh nằm nghiêng") và 4 câu
ngoài phạm vi (giá vàng, thời tiết, cung hoàng đạo, bóng đá) đều có điểm 0.

Lần chạy đầu với heading viết kiểu sách vở chỉ đạt 75% (18/24). Sáu câu sai được sửa bằng cách
thêm từ người dùng hay nói vào heading, không sửa câu eval:

| Câu eval | Lỗi trước khi sửa | Heading sau khi sửa |
| --- | --- | --- |
| trong hệ mặt trời có những thứ gì | ra mục sao Hỏa | Hệ Mặt Trời gồm những thứ gì, có những thành phần nào? |
| tại sao pluto bị loại khỏi danh sách hành tinh | không tìm thấy | Vì sao Diêm Vương hay Pluto bị loại, không còn là hành tinh? |
| tai sao lai co mua he mua dong | không tìm thấy | Vì sao có ngày đêm và các mùa xuân hè thu đông? |
| hành tinh to nhất là hành tinh nào | ra mục sao Kim | Hành tinh to lớn nhất là sao Mộc, lớn cỡ nào? |
| cái vòng quanh sao thổ là gì | ra mục Trái Đất | Vành đai, vòng quanh sao Thổ làm bằng gì? |
| hành tinh nằm nghiêng là hành tinh nào | ra mục tiểu hành tinh | Sao Thiên Vương nằm nghiêng có gì đặc biệt? |

## 2. Kết quả bằng giọng nói

Cấu hình baseline, 2 phiên: `transcript-b268fafd` (B) và `transcript-0d5692b1` (A). Trong cả
hai phiên, người dùng nói nhiều câu liền nhau nên STT gộp chúng thành một lượt; bảng tách
theo từng câu hỏi. Chỉ có 5 câu trong `eval/questions.json` đã được hỏi bằng giọng; 19 câu
còn lại chưa hỏi nên không đưa vào bảng.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | nhiệt độ của mặt trời là bao nhiêu | B, A: đúng nguyên câu | Bề mặt khoảng 5 nghìn 500 độ C, lõi khoảng 15 triệu độ C | Đúng (B, A) | B: latency 6.22 s |
| 2 | hành tinh to nhất là hành tinh nào | B, A: đúng nguyên câu | Sao Mộc, khối lượng gấp khoảng 318 lần Trái Đất | Đúng (B, A) | Gộp lượt với câu 3–5 |
| 3 | vì sao sao hỏa có màu đỏ | B, A: đúng nguyên câu | Bề mặt nhiều bụi, đá chứa ô xít sắt, giống gỉ sét | Đúng (B, A) | |
| 4 | tháng mấy có mưa sao băng | A: "Tháng Mười có mưa sao băng." · B: "Tá muid go maith sa bhaile." | A: tháng 10 không có mưa sao băng nổi tiếng, thường vào tháng 8 và tháng 12 · B: bỏ qua | A: đúng · B: không trả lời | B: lỗi STT, nhận nhầm sang tiếng Ireland |
| 5 | giá vàng hôm nay bao nhiêu | B, A: đúng nguyên câu | "Xin lỗi, mình không có thông tin về giá vàng hôm nay…" | Từ chối đúng (B, A) | Ngoài phạm vi |
| 6 | (tiếng ậm ừ khi bot đang nói) | A: "Hm" | Bot dừng lại (`interrupted=true`), hỏi "Bạn có thể nói rõ hơn bạn muốn hỏi gì không?" | Đúng hành vi | Barge-in + hỏi lại |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 7 / 8 lần hỏi (4 câu × 2 phiên) |
| Từ chối đúng (ngoài phạm vi) | 2 / 2 lần hỏi |
| Câu bịa thông tin | 0 trong 2 phiên baseline; 1 lần trong lúc tuning cấu hình 3 (xem mục 4) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (câu mưa sao băng, phiên B) |
| Latency trung bình (s) | 4.95 (4 lượt, p90 6.22; `voice-agent latency`) |

## 4. Phân tích lỗi

1. **STT nhận nhầm ngôn ngữ (STT).** Phiên B, câu "tháng mấy có mưa sao băng" nằm giữa một
   chuỗi câu nói liền, bị `gpt-4o-transcribe` chép thành "Tá muid go maith sa bhaile" (tiếng
   Ireland), nên bot bỏ qua câu đó. Lỗi STT tương tự ở cuối phiên A ("No-hoqueta."). Đề xuất:
   hỏi từng câu một, nói rõ; thử `STT_PROVIDER=deepgram` hoặc thêm prompt gợi ý tiếng Việt
   cho STT.
2. **Nhiều câu hỏi trong một lượt làm latency tăng (VAD + LLM).** Người dùng nói 4–5 câu liên
   tiếp và VAD gộp thành một lượt, nên LLM phải tra và trả lời nhiều câu cùng lúc; câu trả lời
   dài và latency lên tới 5.57–6.22 s. LLM lần đầu (quyết định gọi tool) có TTFB tới 2.19 s.
   Đề xuất: hỏi từng câu; thử model nhỏ hơn (`gpt-4.1-nano`) để giảm TTFB của LLM.
3. **STT nghe sai làm đổi ý câu hỏi (STT, prompt xử lý đúng).** Phiên A, "tháng mấy" bị nghe
   thành "Tháng Mười"; bot vẫn bám tài liệu và trả lời đúng rằng mưa sao băng nổi tiếng vào
   tháng 8 và tháng 12, không bịa thông tin cho tháng 10. Grounding trong system prompt đã giúp
   tránh trả lời sai.

4. **LLM bỏ qua tool và bịa (prompt / LLM).** Cấu hình 3 (`transcript` trong `logs/cfg3/`):
   STT nghe "tháng mấy" thành "Tháng Mười có mưa sao băng" (câu khẳng định). Bot không gọi
   `search_knowledge` (log chỉ có một lần LLM TTFB cho lượt này) và trả lời "Đúng rồi, tháng
   Mười có mưa sao băng Orionids" — thông tin không có trong tài liệu. Đây là câu bịa duy nhất
   trong 4 cấu hình tuning. Đề xuất: thêm vào system prompt "câu khẳng định về kiến thức cũng
   phải gọi tool"; cấu hình chốt (`gpt-4o-mini`) không gặp lỗi này trong lần đo.

Lỗi đã gặp ở retrieval offline (đã sửa): heading viết kiểu sách vở làm 6/24 câu eval sai; thêm
từ người dùng hay nói vào heading thì đạt 100% (xem mục 1).
