"""Đo latency tự động mỗi lượt (bài nâng cao C).

Latency = từ lúc người dùng THỰC SỰ ngừng nói đến lúc bot bắt đầu phát âm thanh.
VAD chỉ báo "đã ngừng nói" sau ``stop_secs`` giây im lặng, nên thời điểm ngừng nói thật là
``VADUserStoppedSpeakingFrame.timestamp - stop_secs``. Nhờ vậy latency đo được có tính cả thời
gian chờ VAD, và thay đổi ``VAD_STOP_SECS`` hiện rõ trong số liệu.

Phần logic (``LatencyTracker``, ``summarize``, ``read_latencies``) là Python thuần, không import
Pipecat, để test offline. ``make_latency_observer`` mới import Pipecat.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Iterable
from pathlib import Path


class LatencyTracker:
    """Ghép cặp "người dùng ngừng nói" với "bot bắt đầu nói" kế tiếp."""

    def __init__(self) -> None:
        self._user_stopped_at: float | None = None

    def user_stopped(self, at: float) -> None:
        # Người dùng nói nhiều đoạn trước khi bot kịp trả lời: lấy lần ngừng cuối cùng.
        self._user_stopped_at = at

    def bot_started(self, at: float) -> float | None:
        """Trả về latency (giây) nếu có lượt người dùng đang chờ, ngược lại ``None``.

        Câu chào đầu phiên không có lượt người dùng trước nên không tính.
        """
        if self._user_stopped_at is None:
            return None
        latency = max(0.0, at - self._user_stopped_at)
        self._user_stopped_at = None
        return latency


def percentile(values: list[float], pct: float) -> float:
    """Percentile kiểu nearest-rank (p90 của 10 giá trị = giá trị lớn thứ 9)."""
    if not values:
        raise ValueError("Không có giá trị latency nào")
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(values: list[float]) -> dict[str, float]:
    return {
        "count": len(values),
        "mean": sum(values) / len(values),
        "p50": percentile(values, 50),
        "p90": percentile(values, 90),
        "max": max(values),
    }


def read_latencies(paths: Iterable[Path]) -> list[float]:
    """Đọc các dòng ``{"role": "latency", "latency_s": ...}`` từ transcript JSONL."""
    values: list[float] = []
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("role") == "latency" and "latency_s" in record:
                values.append(float(record["latency_s"]))
    return values


def make_latency_observer(on_latency: Callable[[float], None]):
    """Tạo observer Pipecat gọi ``on_latency(giây)`` mỗi khi bot bắt đầu trả lời một lượt."""
    import time

    from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class LatencyObserver(BaseObserver):
        def __init__(self) -> None:
            super().__init__(observe_every_push=False)
            self.tracker = LatencyTracker()

        async def on_push_frame(self, data: FramePushed) -> None:
            frame = data.frame
            if isinstance(frame, VADUserStoppedSpeakingFrame):
                self.tracker.user_stopped(frame.timestamp - frame.stop_secs)
            elif isinstance(frame, BotStartedSpeakingFrame):
                latency = self.tracker.bot_started(time.time())
                if latency is not None:
                    on_latency(latency)

    return LatencyObserver()
