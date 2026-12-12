from __future__ import annotations

import asyncio
import json
import time

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LatencyTracker,
    make_latency_observer,
    percentile,
    read_latencies,
    summarize,
)
from voice_agent.transcript import TranscriptLogger


def test_tracker_pairs_user_stop_with_next_bot_start():
    tracker = LatencyTracker()
    assert tracker.bot_started(5.0) is None  # câu chào: không có lượt người dùng trước
    tracker.user_stopped(10.0)
    assert tracker.bot_started(11.25) == pytest.approx(1.25)
    assert tracker.bot_started(12.0) is None  # đã ghép cặp, không tính hai lần


def test_tracker_uses_last_user_stop():
    tracker = LatencyTracker()
    tracker.user_stopped(10.0)
    tracker.user_stopped(12.0)  # người dùng nói tiếp trước khi bot trả lời
    assert tracker.bot_started(13.0) == pytest.approx(1.0)


def test_percentile_nearest_rank_and_summary():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert percentile(values, 90) == 9.0
    assert percentile(values, 50) == 5.0
    stats = summarize([1.0, 2.0, 3.0])
    assert stats["count"] == 3 and stats["mean"] == pytest.approx(2.0) and stats["max"] == 3.0
    with pytest.raises(ValueError):
        percentile([], 90)


def test_read_latencies_ignores_other_roles(tmp_path):
    logger = TranscriptLogger("abc", log_dir=tmp_path)
    logger.write("user", "sao hỏa màu gì")
    logger.write("latency", "1.200", latency_s=1.2)
    logger.write("assistant", "Sao Hỏa màu đỏ.")
    logger.write("latency", "0.800", latency_s=0.8)
    assert read_latencies([logger.path]) == [1.2, 0.8]


def test_latency_cli_prints_mean_and_p90(tmp_path, capsys):
    path = tmp_path / "transcript-x.jsonl"
    rows = [{"role": "latency", "latency_s": v} for v in (1.0, 2.0, 3.0)]
    path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    assert main(["latency", str(path)]) == 0
    out = capsys.readouterr().out
    assert "TB: 2.00s" in out and "p90: 3.00s" in out


def test_latency_cli_without_data_fails(tmp_path):
    path = tmp_path / "transcript-empty.jsonl"
    path.write_text(json.dumps({"role": "user", "text": "xin chào"}), encoding="utf-8")
    assert main(["latency", str(path)]) == 1


def test_observer_measures_from_real_silence_start():
    """Latency tính từ lúc ngừng nói thật = timestamp VAD - stop_secs."""
    from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    seen: list[float] = []
    observer = make_latency_observer(seen.append)

    def pushed(frame):
        return FramePushed(
            source=None,
            destination=None,
            frame=frame,
            direction=FrameDirection.DOWNSTREAM,
            timestamp=0,
        )

    async def scenario():
        await observer.on_push_frame(pushed(BotStartedSpeakingFrame()))  # câu chào
        stop = VADUserStoppedSpeakingFrame(stop_secs=0.5, timestamp=time.time() - 1.0)
        await observer.on_push_frame(pushed(stop))
        await observer.on_push_frame(pushed(BotStartedSpeakingFrame()))

    asyncio.run(scenario())
    assert len(seen) == 1
    assert seen[0] == pytest.approx(1.5, abs=0.2)
