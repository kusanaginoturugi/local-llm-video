"""Kanaria v1.0 で wav を書き取る（voice/asr_bench.py から .venv-asr の Python で呼ぶ）。

  run_kanaria.py --device cpu 一覧.txt     # 一覧の wav を順に書き取り、「wav<TAB>書き取り」を出す

配布元の examples/v1_0/python/recognize.py と同じ手順（Kaldi の fbank → エンコーダ → RNN-T の貪欲復号）で、
モデルを 1 回だけ読み込む。配布元が CPU 向けなので、--device gpu でも CPU で動かす。q8 のエンコーダを使う（KANARIA_ENCODER=fp32 で FP32）。
"""
import argparse
import os
from pathlib import Path

import kaldi_native_fbank as knf
import numpy as np
import onnxruntime as ort
import soundfile as sf

MODEL_DIR = Path(__file__).parent / "out" / "models" / "kanaria" / "onnx" / "v1_0"


def features(path):
    samples, rate = sf.read(path, dtype="float32")
    assert rate == 16000 and samples.ndim == 1, path
    o = knf.FbankOptions()
    o.frame_opts.samp_freq = 16000
    o.frame_opts.frame_length_ms = 25
    o.frame_opts.frame_shift_ms = 10
    o.frame_opts.dither = 0
    o.frame_opts.snip_edges = False
    o.frame_opts.window_type = "povey"
    o.frame_opts.preemph_coeff = 0.97
    o.mel_opts.num_bins = 80
    o.mel_opts.low_freq = 20
    o.mel_opts.high_freq = 7600
    fbank = knf.OnlineFbank(o)
    fbank.accept_waveform(16000, samples.tolist())
    fbank.input_finished()
    return np.asarray([fbank.get_frame(i) for i in range(fbank.num_frames_ready)], dtype=np.float32)


def session(path, threads):
    o = ort.SessionOptions()
    o.intra_op_num_threads = threads
    return ort.InferenceSession(str(path), o, providers=["CPUExecutionProvider"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="cpu")
    ap.add_argument("list")
    args = ap.parse_args()

    enc_file = "encoder.onnx" if os.environ.get("KANARIA_ENCODER") == "fp32" else "encoder.q8.onnx"
    encoder = session(MODEL_DIR / enc_file, threads=4)  # 配布元と同じスレッド数
    decoder = session(MODEL_DIR / "decoder.onnx", threads=1)
    joiner = session(MODEL_DIR / "joiner.onnx", threads=1)
    tokens = {}
    for line in (MODEL_DIR / "tokens.txt").read_text(encoding="utf-8").splitlines():
        tok, idx = line.rsplit(" ", 1)
        tokens[int(idx)] = tok

    for wav in Path(args.list).read_text().split():
        feats = features(wav)
        frames, lengths = encoder.run(["encoder_out", "encoder_out_lens"],
                                      {"x": feats[None], "x_lens": np.array([len(feats)], dtype=np.int64)})
        context = np.array([[-1, 0]], dtype=np.int64)  # -1 は空き、0 は blank
        dec = decoder.run(["decoder_out"], {"y": context})[0]
        out = []
        for i in range(int(lengths[0])):
            token = int(joiner.run(["logit"], {"encoder_out": frames[0, i:i + 1], "decoder_out": dec})[0].argmax())
            if token != 0:
                out.append(tokens[token])
                context[0] = [context[0, 1], token]
                dec = decoder.run(["decoder_out"], {"y": context})[0]
        print(f"{wav}\t{''.join(out).replace('▁', ' ').strip()}", flush=True)


if __name__ == "__main__":
    main()
