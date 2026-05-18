#!/usr/bin/env python3
"""
Video transcription and translation CLI tool.
Extracts audio from a video, transcribes it via OpenAI Whisper,
and translates the result to Nepali via the Anthropic API.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv
import openai
import anthropic

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")


def extract_audio(video_path: Path, output_wav: Path) -> None:
    """Extract mono 16 kHz WAV audio from a video file using ffmpeg."""
    print(f"[1/3] Extracting audio from '{video_path.name}'...")
    cmd = [
        "ffmpeg",
        "-y",               # overwrite output without asking
        "-i", str(video_path),
        "-vn",              # no video
        "-ac", "1",         # mono
        "-ar", "16000",     # 16 kHz — optimal for Whisper
        "-f", "wav",
        str(output_wav),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("ffmpeg error:", result.stderr, file=sys.stderr)
        raise RuntimeError("Audio extraction failed.")
    print(f"    Audio saved to '{output_wav.name}'.")


def transcribe_audio(audio_path: Path) -> str:
    """Transcribe audio using the OpenAI Whisper API (whisper-1 model)."""
    print("[2/3] Transcribing audio with OpenAI Whisper...")
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set in the environment.")
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language="en",
            prompt=(
                "A child aged 5 to 10 years old is speaking English clearly. "
                "Transcribe every word accurately."
            ),
        )
    transcript = response.text.strip()
    print(f"    Transcription complete ({len(transcript)} characters).")
    return transcript


def translate_to_nepali(english_text: str) -> str:
    """Translate English text to Nepali using the Anthropic API."""
    print("[3/3] Translating to Nepali with Claude...")
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not set in the environment.")
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=(
            "You are an expert translator specialising in translating English into Nepali. "
            "Translate the provided English text into natural, fluent, and accurate Nepali. "
            "Preserve the meaning and tone of the original text. "
            "Output only the Nepali translation — no explanations, no English, no extra commentary."
        ),
        messages=[
            {"role": "user", "content": english_text},
        ],
    )
    nepali_text = message.content[0].text.strip()
    print(f"    Translation complete ({len(nepali_text)} characters).")
    return nepali_text


def save_output(video_path: Path, english: str, nepali: str) -> Path:
    """Save both transcripts to a .txt file next to the video."""
    stem = video_path.stem
    output_path = video_path.parent / f"{stem}_transcript.txt"
    content = (
        "=== ENGLISH TRANSCRIPT ===\n\n"
        f"{english}\n\n"
        "=== NEPALI TRANSLATION (नेपाली अनुवाद) ===\n\n"
        f"{nepali}\n"
    )
    output_path.write_text(content, encoding="utf-8")
    return output_path


def process_video(video_path: Path) -> Path:
    """Full pipeline: extract → transcribe → translate → save."""
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    with tempfile.TemporaryDirectory() as tmp_dir:
        audio_path = Path(tmp_dir) / f"{video_path.stem}.wav"

        extract_audio(video_path, audio_path)
        english_transcript = transcribe_audio(audio_path)
        nepali_translation = translate_to_nepali(english_transcript)

    output_path = save_output(video_path, english_transcript, nepali_translation)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transcribe a video and translate the transcript to Nepali."
    )
    parser.add_argument("video", help="Path to the input video file (e.g. myvideo.mp4)")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    print(f"\nProcessing: {video_path}\n")

    try:
        output_path = process_video(video_path)
        print(f"\nDone! Transcript saved to: {output_path}\n")
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
