"""Derive the smoke image's requirements from the pinned RunPod comfy lock.

Drops the three source-only distributions (argbind, openai-whisper, randomname).
They serve ComfyUI-Whisper / QwenTTS / HunyuanVideo-Foley, none of which the H3
graph uses, and building them would need an unhashed build backend. Every other
line, hash and URL pin is kept byte for byte. Usage: filter_lock.py IN OUT
"""
import sys

DROP = ("argbind @ ", "openai-whisper @ ", "randomname @ ")


def filter_lock(text: str) -> str:
    out, skipping = [], False
    for line in text.splitlines(keepends=True):
        if line[:1] not in (" ", "\t", "#", "\n", ""):
            skipping = line.startswith(DROP)
        if not skipping:
            out.append(line)
    return "".join(out)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as fh:
        text = fh.read()
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(filter_lock(text))
