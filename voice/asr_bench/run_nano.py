"""Cohere Transcribe 2.0 Nano で wav を書き取る（voice/asr_bench.py から .venv-asr の Python で呼ぶ）。

  run_nano.py --device gpu 一覧.txt     # 一覧の wav を 1 本ずつ書き取り、「wav<TAB>書き取り」を出す

モデルカードの transformers の書き方どおり。日本語を指定し、逐語（verbatim、既定）、貪欲復号。
ほかのモデルとそろえるため、まとめて（バッチで）は流さない。
"""
import argparse
from pathlib import Path

import soundfile as sf
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

MODEL = "CohereLabs/cohere-transcribe-2.0-nano"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="gpu")
    ap.add_argument("list")
    args = ap.parse_args()

    device = "cuda" if args.device == "gpu" else "cpu"
    processor = AutoProcessor.from_pretrained(MODEL)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(MODEL, device_map=device)
    for wav in Path(args.list).read_text().split():
        audio, rate = sf.read(wav, dtype="float32")
        assert rate == 16000 and audio.ndim == 1, wav
        inputs = processor.apply_transcription_request(audio, language="ja").to(model.device, dtype=model.dtype)
        with torch.inference_mode():
            outputs = model.generate(**inputs)
        text = processor.decode(outputs, skip_special_tokens=True, audio_chunk_index=inputs["audio_chunk_index"])[0]
        print(f"{wav}\t{' '.join(text.split())}", flush=True)


if __name__ == "__main__":
    main()
