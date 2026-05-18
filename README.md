# Video Transcribe and Translate (English → Nepali)

A Python CLI tool that extracts audio from a video, transcribes it with OpenAI Whisper, and translates the result to Nepali using Claude.

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/download.html) installed and on your `PATH`
- An OpenAI API key (for Whisper transcription)
- An Anthropic API key (for Nepali translation)

## Setup

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd Video-transcribe-and-translate-
   ```

2. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API keys**

   Copy the example env file and fill in your keys:

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:

   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   ```

4. **Install ffmpeg** (if not already installed)

   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`
   - Windows: download from https://ffmpeg.org/download.html and add to PATH

## Usage

```bash
python translate.py path/to/myvideo.mp4
```

### Example

```bash
python translate.py recordings/child_story.mp4
```

**Terminal output:**

```
Processing: /home/user/recordings/child_story.mp4

[1/3] Extracting audio from 'child_story.mp4'...
    Audio saved to 'child_story.wav'.
[2/3] Transcribing audio with OpenAI Whisper...
    Transcription complete (342 characters).
[3/3] Translating to Nepali with Claude...
    Translation complete (289 characters).

Done! Transcript saved to: /home/user/recordings/child_story_transcript.txt
```

**Output file** (`child_story_transcript.txt`):

```
=== ENGLISH TRANSCRIPT ===

Once upon a time there was a little bunny who lived in a big forest...

=== NEPALI TRANSLATION (नेपाली अनुवाद) ===

एक पटक एउटा सानो खरायो थियो जो एउटा ठूलो जंगलमा बस्थ्यो...
```

## Notes

- The tool is optimised for a **child aged 5–10 speaking English**. Whisper receives a prompt hint to improve accuracy for younger voices.
- Audio is extracted as mono 16 kHz WAV — the format that gives Whisper the best results.
- The temporary WAV file is automatically deleted after transcription.
- The output `.txt` file is saved in the **same directory as the input video**.

## Extending to a Web Backend

The three core functions in `translate.py` are designed to be imported directly into a FastAPI app:

```python
from translate import extract_audio, transcribe_audio, translate_to_nepali
```

Each function has a clear input/output contract and no CLI-specific side effects.
