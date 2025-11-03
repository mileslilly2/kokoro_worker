#!/usr/bin/env python3
# Render background worker for Kokoro TTS
# Processes queued text files or JSON jobs, outputs audio files to /data

from kokoro import KPipeline
import soundfile as sf, numpy as np, os, io, time, json
from pathlib import Path

QUEUE_FILE = Path("queue.jsonl")      # simple job queue (JSON lines)
OUTPUT_DIR = Path("data_out")
OUTPUT_DIR.mkdir(exist_ok=True)

print(f"[{time.strftime('%H:%M:%S')}] 🔧 Loading Kokoro model (CPU mode)...")
pipe = KPipeline(lang_code='a')

def synthesize(text, voice="af_heart", outfile=None):
    """Generate a WAV file from text and save to disk."""
    audio, sr = pipe(text, voice=voice)
    if outfile:
        sf.write(outfile, audio, sr, format="WAV")
        print(f"[{time.strftime('%H:%M:%S')}] ✅ Saved: {outfile}")
    else:
        print(f"[{time.strftime('%H:%M:%S')}] ⚠️ No outfile specified.")

def process_queue():
    """Continuously watch queue.jsonl for jobs and process them sequentially."""
    while True:
        if not QUEUE_FILE.exists():
            time.sleep(5)
            continue
        lines = QUEUE_FILE.read_text().strip().splitlines()
        if not lines:
            time.sleep(5)
            continue

        job = json.loads(lines[0])
        text = job.get("text", "")
        voice = job.get("voice", "af_heart")
        title = job.get("title", f"job_{int(time.time())}")
        outfile = OUTPUT_DIR / f"{title}.wav"

        print(f"[{time.strftime('%H:%M:%S')}] 🎙 Processing: {title} ({len(text)} chars)")
        try:
            synthesize(text, voice, outfile)
            # remove processed job from queue
            Path(QUEUE_FILE).write_text("\n".join(lines[1:]) + "\n")
        except Exception as e:
            print(f"❌ Error processing {title}: {e}")
            time.sleep(10)

if __name__ == "__main__":
    print(f"[{time.strftime('%H:%M:%S')}] 🚀 Kokoro worker started")
    process_queue()
