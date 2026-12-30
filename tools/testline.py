"""Test the two channels without writing microphone samples to disk."""
import math
import re
import struct
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path


def tone(path, hz):
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, 44100, 0, "NONE", "NONE"))
        out.writeframes(b"".join(
            struct.pack("<h", int(900 * math.sin(2 * math.pi * hz * t / 44100)
                                  * min(1, t / 1500, (17640 - t) / 1500)))
            for t in range(17640)))


def run(directory):
    files = [directory / "740.wav", directory / "988.wav"]
    for path in files:
        tone(path, int(path.stem))
    print("拔掉耳机，启用内置扬声器。将播放两声短音，检测 8 秒，不保存录音。", flush=True)
    with subprocess.Popen([sys.argv[1]], stdout=subprocess.PIPE, text=True) as p:
        for line in p.stdout:
            if line.strip() == "READY":
                break
            print(line.strip())
        else:
            raise SystemExit({2: "没有找到内建线路输入。", 3: "请允许终端使用麦克风。",
                              5: "请检查扬声器输出和采样率。"}.get(p.wait(), "输入设备启动失败。"))
        start = time.monotonic()
        for delay, path in zip((2.3, 6.2), files):
            time.sleep(max(0, start + delay - time.monotonic()))
            subprocess.run(["/usr/bin/afplay", str(path)], check=True)
        result = p.stdout.read()
        if p.wait():
            raise SystemExit("采样异常，结果无效。")
    passed = 0
    for line in result.splitlines():
        if line.startswith("声道"):
            print(line)
            values = re.findall(r"Hz ([-.0-9]+) [(]背景 ([-.0-9]+)[)]", line)
            if len(values) == 2 and all(float(a) > -72 and float(a)-float(b) > 15 for a, b in values):
                passed += 1
    print(f"{passed}/2 个声道收到两声测试音。请另行确认人声和通话质量。")
    return 0 if passed == 2 else 1


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sys.exit(run(Path(tmp)))
