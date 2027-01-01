#!/usr/bin/env python3
"""Generate spoken form-check cue audio clips for PortaRehab.

Extracts all spoken cue strings from index.html and generates trimmed,
loudness-normalized MP3 files in audio/. Defaults to Edge TTS (free, natural
neural voice, no API key required), and also supports OpenAI TTS.

Usage:
  python3 tools/gen_voice_cues.py
  python3 tools/gen_voice_cues.py --trim-only
  python3 tools/gen_voice_cues.py --voice en-US-AndrewMultilingualNeural
  OPENAI_API_KEY=... python3 tools/gen_voice_cues.py --provider openai --voice nova
"""

from __future__ import annotations

import argparse
import array
import asyncio
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
AUDIO_DIR = ROOT / "audio"
SAMPLE_RATE = 24000


def cue_slug(text: str) -> str:
    s = text.lower().replace("'", "").replace("\u2019", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def extract_cues(html_path: Path) -> list[str]:
    html = html_path.read_text(encoding="utf-8")
    cues: set[str] = {"Good"}

    fx_match = re.search(r"const FX=\{[\s\S]*?\n\};", html)
    if not fx_match:
        raise RuntimeError("Could not find FX cue definitions in index.html")

    for line in fx_match.group(0).splitlines():
        if "live:" in line or "rep:" in line:
            for m in re.finditer(r"\[(?:'[^']+'|\"[^\"]+\"),\s*(?:'([^']+)'|\"([^\"]+)\")", line):
                cues.add(m.group(1) or m.group(2))

    for m in re.finditer(r"E\.cb\.cue\('([^']+)'", html):
        cues.add(m.group(1))

    return sorted(cues)


def trim_and_normalize(mp3_path: Path) -> bool:
    try:
        import av
    except ImportError:
        print("  [warn] PyAV (av) not installed; skipping trim/normalize.", file=sys.stderr)
        return False

    resampler = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)
    pcm = array.array("h")
    with av.open(str(mp3_path)) as inp:
        for frame in inp.decode(audio=0):
            for rf in resampler.resample(frame):
                pcm.frombytes(bytes(rf.planes[0]))
        for rf in resampler.resample(None):
            pcm.frombytes(bytes(rf.planes[0]))

    n = len(pcm)
    if n == 0:
        return True
    peak = max(abs(x) for x in pcm)
    if peak == 0:
        return True

    thr = max(int(peak * 0.02), 150)
    first = next((i for i, x in enumerate(pcm) if abs(x) > thr), 0)
    last = n - 1 - next((i for i, x in enumerate(reversed(pcm)) if abs(x) > thr), 0)

    lead = int(0.015 * SAMPLE_RATE)
    tail = int(0.045 * SAMPLE_RATE)
    start = max(0, first - lead)
    end = min(n, last + tail + 1)
    sliced = pcm[start:end]
    m = len(sliced)

    gain = min((0.85 * 32767) / peak, 2.2)
    fade_in = min(int(0.005 * SAMPLE_RATE), m)
    fade_out = min(int(0.020 * SAMPLE_RATE), m)

    out_pcm = array.array("h", [0] * m)
    for i, s in enumerate(sliced):
        v = s * gain
        if i < fade_in and fade_in > 0:
            v *= i / fade_in
        if i >= m - fade_out and fade_out > 0:
            v *= (m - 1 - i) / max(fade_out - 1, 1)
        out_pcm[i] = max(-32768, min(32767, int(round(v))))

    tmp = mp3_path.with_suffix(".tmp.mp3")
    try:
        with av.open(str(tmp), "w", format="mp3") as out:
            stream = out.add_stream("libmp3lame", rate=SAMPLE_RATE)
            stream.bit_rate = 48000
            stream.layout = "mono"

            chunk = 1152
            pts = 0
            raw_bytes = out_pcm.tobytes()
            for off in range(0, m, chunk):
                samples = min(chunk, m - off)
                frame = av.AudioFrame(format="s16", layout="mono", samples=samples)
                frame.sample_rate = SAMPLE_RATE
                frame.pts = pts
                frame.planes[0].update(raw_bytes[off * 2 : (off + samples) * 2])
                pts += samples
                for pkt in stream.encode(frame):
                    out.mux(pkt)
            for pkt in stream.encode(None):
                out.mux(pkt)
        os.replace(tmp, mp3_path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return True


async def gen_edge_tts(cues: list[str], voice: str, rate: str) -> None:
    import edge_tts

    for text in cues:
        out = AUDIO_DIR / f"{cue_slug(text)}.mp3"
        comm = edge_tts.Communicate(text, voice=voice, rate=rate)
        await comm.save(str(out))
        print(f"  [edge] {text!r} -> {out.name} ({out.stat().st_size} B)")


def gen_openai_tts(cues: list[str], voice: str, model: str) -> None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("OPENAI_API_KEY environment variable is required for --provider openai")

    for text in cues:
        out = AUDIO_DIR / f"{cue_slug(text)}.mp3"
        body = json.dumps({
            "model": model,
            "voice": voice,
            "input": text,
            "response_format": "mp3",
            "instructions": "Calm, warm, encouraging physical therapist giving a short exercise form cue.",
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.openai.com/v1/audio/speech",
            data=body,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req) as resp:
            out.write_bytes(resp.read())
        print(f"  [openai] {text!r} -> {out.name} ({out.stat().st_size} B)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate PortaRehab spoken cue MP3s")
    parser.add_argument("--provider", choices=["edge", "openai"], default="edge")
    parser.add_argument("--voice", default=None, help="Voice name (e.g. en-US-AvaMultilingualNeural or nova)")
    parser.add_argument("--rate", default="+5%", help="Speaking rate for edge-tts (default: +5%%)")
    parser.add_argument("--model", default="gpt-4o-mini-tts", help="Model for OpenAI TTS")
    parser.add_argument("--trim-only", action="store_true", help="Trim and normalize existing audio/*.mp3 without calling TTS")
    parser.add_argument("--no-trim", action="store_true", help="Skip silence trimming and normalization")
    args = parser.parse_args()

    cues = extract_cues(INDEX_HTML)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    valid_stems = {cue_slug(c) for c in cues}
    print(f"Found {len(cues)} unique spoken cues in {INDEX_HTML.name}")

    if not args.trim_only:
        if args.provider == "edge":
            voice = args.voice or "en-US-AvaMultilingualNeural"
            print(f"Generating with Edge TTS ({voice}, rate={args.rate})...")
            asyncio.run(gen_edge_tts(cues, voice, args.rate))
        elif args.provider == "openai":
            voice = args.voice or "nova"
            print(f"Generating with OpenAI TTS ({args.model}, voice={voice})...")
            gen_openai_tts(cues, voice, args.model)

    if not args.no_trim:
        print("Trimming silence and normalizing loudness...")
        for text in cues:
            mp3_path = AUDIO_DIR / f"{cue_slug(text)}.mp3"
            if not mp3_path.exists():
                continue
            before = mp3_path.stat().st_size
            ok = trim_and_normalize(mp3_path)
            if not ok:
                break
            after = mp3_path.stat().st_size
            print(f"  [trim] {mp3_path.name}: {before} B -> {after} B")

    pruned = 0
    for p in sorted(AUDIO_DIR.glob("*.mp3")):
        if p.stem not in valid_stems:
            p.unlink()
            pruned += 1
            print(f"  [prune] removed stale {p.name}")

    files = list(AUDIO_DIR.glob("*.mp3"))
    total_kb = sum(p.stat().st_size for p in files) / 1024
    print(f"Done. {len(files)} clips in {AUDIO_DIR} ({total_kb:.1f} KB total, {pruned} pruned).")


if __name__ == "__main__":
    main()
