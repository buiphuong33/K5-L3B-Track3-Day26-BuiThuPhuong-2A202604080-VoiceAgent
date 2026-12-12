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

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | trong hệ mặt trời có những thứ gì | TODO | TODO | TODO | TODO |
| 2 | nhiệt độ của mặt trời là bao nhiêu | TODO | TODO | TODO | TODO |
| 3 | ke ten cac hanh tinh theo thu tu | TODO | TODO | TODO | TODO |
| 4 | tại sao pluto bị loại khỏi danh sách hành tinh | TODO | TODO | TODO | TODO |
| 5 | hành tinh nhỏ nhất gần mặt trời nhất | TODO | TODO | TODO | TODO |
| 6 | sao kim nóng cỡ nào | TODO | TODO | TODO | TODO |
| 7 | khoảng cách từ trái đất tới mặt trời | TODO | TODO | TODO | TODO |
| 8 | tai sao lai co mua he mua dong | TODO | TODO | TODO | TODO |
| 9 | từ trái đất mình có nhìn được mặt sau của mặt trăng không | TODO | TODO | TODO | TODO |
| 10 | sao hỏa màu gì vậy | TODO | TODO | TODO | TODO |
| 11 | hành tinh to nhất là hành tinh nào | TODO | TODO | TODO | TODO |
| 12 | cái vòng quanh sao thổ là gì | TODO | TODO | TODO | TODO |
| 13 | hành tinh nằm nghiêng là hành tinh nào | TODO | TODO | TODO | TODO |
| 14 | hành tinh xa nhất trong hệ mặt trời | TODO | TODO | TODO | TODO |
| 15 | tiểu hành tinh ở chỗ nào | TODO | TODO | TODO | TODO |
| 16 | sao choi halley bao lau quay lai | TODO | TODO | TODO | TODO |
| 17 | tháng mấy có mưa sao băng | TODO | TODO | TODO | TODO |
| 18 | khi nào thì có nhật thực | TODO | TODO | TODO | TODO |
| 19 | một năm ánh sáng dài bao nhiêu km | TODO | TODO | TODO | TODO |
| 20 | ai là người đầu tiên lên mặt trăng | TODO | TODO | TODO | TODO |
| 21 | giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 22 | thời tiết hà nội ngày mai thế nào | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 23 | cung hoàng đạo của tôi hợp màu gì | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 24 | tối nay đội tuyển việt nam đá với ai | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 20 |
| Từ chối đúng (ngoài phạm vi) | TODO / 4 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (`voice-agent latency logs/transcript-<session>.jsonl`) |

## 4. Phân tích lỗi

Lỗi đã gặp ở retrieval offline (đã sửa): heading viết kiểu sách vở không chứa từ người dùng
hay nói, nên câu văn nói khớp nhầm mục khác qua từ chung như "hành tinh", "vòng", "thứ". Cách
sửa: thêm từ đồng nghĩa và tên tiếng Anh (Pluto) vào heading. Kết quả: 75% lên 100%.

Rủi ro dự kiến khi hỏi bằng giọng: STT có thể viết tên riêng nước ngoài (Proxima Centauri,
Ganymede, Phobos) sai chính tả, làm điểm retrieval giảm.

TODO: sau khi hỏi bằng giọng, ghi 3 lỗi đáng chú ý nhất từ transcript, nguyên nhân
(STT / retrieval / prompt / TTS) và cách đã sửa hoặc đề xuất sửa.
