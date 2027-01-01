#!/usr/bin/env python3
"""Generate spoken form-check cue audio clips for PortaRehab.

Extracts all spoken cue strings from index.html and generates MP3 files in audio/.
Defaults to Edge TTS (free, natural neural voice, no API key required), and also
supports OpenAI TTS or ElevenLabs if you want to regenerate with another voice.

Usage:
  python3 tools/gen_voice_cues.py
  python3 tools/gen_voice_cues.py --voice en-US-AndrewMultilingualNeural
  OPENAI_API_KEY=... python3 tools/gen_voice_cues.py --provider openai --voice nova
"""

from __future__ import annotations

import argparse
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
    args = parser.parse_args()

    cues = extract_cues(INDEX_HTML)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Found {len(cues)} unique spoken cues in {INDEX_HTML.name}")

    if args.provider == "edge":
        voice = args.voice or "en-US-AvaMultilingualNeural"
        print(f"Generating with Edge TTS ({voice}, rate={args.rate})...")
        asyncio.run(gen_edge_tts(cues, voice, args.rate))
    elif args.provider == "openai":
        voice = args.voice or "nova"
        print(f"Generating with OpenAI TTS ({args.model}, voice={voice})...")
        gen_openai_tts(cues, voice, args.model)

    total_kb = sum(p.stat().st_size for p in AUDIO_DIR.glob("*.mp3")) / 1024
    print(f"Done. {len(cues)} clips in {AUDIO_DIR} ({total_kb:.1f} KB total).")


if __name__ == "__main__":
    main()
