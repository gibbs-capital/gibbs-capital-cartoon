#!/usr/bin/env python3
"""Local-only shot review evidence; no network or paid services."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("output_dir", type=Path)
    args = p.parse_args()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            p.error(f"Install free {tool} locally first")
    src = args.video.resolve(strict=True)
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)  # protect previous reviews
    probe = json.loads(run("ffprobe", "-v", "error", "-show_streams",
                           "-show_format", "-of", "json", str(src)).stdout)
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next((s for s in probe["streams"] if s["codec_type"] == "audio"), None)
    duration = float(video.get("duration") or probe["format"]["duration"])
    if duration <= 0:
        p.error("Video must have positive duration")
    rate_num, rate_den = map(int, video["avg_frame_rate"].split("/"))
    fps = rate_num / rate_den if rate_num and rate_den else 24
    last = max(0, duration - 1.5 / fps)
    times = [0, duration / 2, last]
    frames = {}
    for name, t in zip(("first", "middle", "last"), times):
        image = out / f"{name}.png"
        run("ffmpeg", "-v", "error", "-ss", f"{min(t,last):.6f}", "-i", str(src),
            "-map", "0:v:0", "-frames:v", "1", str(image))
        if not image.exists():
            raise RuntimeError(f"Frame extraction failed: {name}")
        frames[name] = {"time_seconds_requested": round(min(t,last), 6),
                        "file": image.name}
    run("ffmpeg", "-v", "error", *sum((["-i",str(out/f"{n}.png")] for n in frames), []),
        "-filter_complex", "[0:v]scale=640:-2[a];[1:v]scale=640:-2[b];[2:v]scale=640:-2[c];[a][b][c]hstack=inputs=3",
        "-frames:v", "1", str(out/"contact-sheet.png"))
    sound = {"present": bool(audio)}
    if audio:
        result = run("ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
                     "-map", "0:a:0", "-af", "loudnorm=I=-16:TP=-1:LRA=11:print_format=json",
                     "-f", "null", "-")
        start, end = result.stderr.rfind("{"), result.stderr.rfind("}")
        loudness = json.loads(result.stderr[start:end+1])
        sound.update({"codec": audio["codec_name"], "sample_rate": audio.get("sample_rate"),
                      "channels": audio.get("channels"), "measurement": loudness,
                      "review": "Listen for hiss, metallic haze, clipping, intelligibility, voice identity and lip sync; metrics alone cannot verify those."})
        run("ffmpeg", "-v", "error", "-i", str(src), "-map", "0:a:0",
            "-c:a", "pcm_s16le", str(out/"audio-review.wav"))
    report = {"source_filename": src.name, "sha256": hashlib.file_digest(src.open("rb"),"sha256").hexdigest(),
              "duration_seconds": duration, "fps": fps, "resolution": [video["width"], video["height"]],
              "frames": frames, "audio": sound, "status": "unreviewed",
              "limitations": "Frame samples are not whole-shot review; last sample is near the end, not guaranteed exact final frame. Loudness is a measurement, not audio cleanup or proof of voice quality. No automatic approval."}
    (out/"report.json").write_text(json.dumps(report, indent=2)+"\n")
    print("Review evidence created:", out)

if __name__ == "__main__":
    main()
