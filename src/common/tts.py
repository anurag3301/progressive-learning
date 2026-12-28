"""Piper narration: one wav per sentence, cached by MD5 of the speed + spoken text.

Run from the video dir (or pass it as argv[1]) with the venv that has piper-tts:
    ~/.venvs/video/Scripts/python ../../common/tts.py
Writes $BUILD_DIR/audio/<md5>.wav and $BUILD_DIR/durations.json:
    {scene_id: [{"file": abs_wav, "dur": seconds, "text": original}, ...]}
"""
import hashlib
import json
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import VOICE, build_dir, load_script, video_dir  # noqa: E402
from pace import LENGTH_SCALE, summary  # noqa: E402
from words import speakable  # noqa: E402


def synth(voice, text, path):
    with wave.open(str(path), "wb") as wf:
        if hasattr(voice, "synthesize_wav"):      # piper-tts >= 1.3
            from piper import SynthesisConfig
            voice.synthesize_wav(text, wf, syn_config=SynthesisConfig(length_scale=LENGTH_SCALE))
        else:                                     # piper-tts 1.2
            voice.synthesize(text, wf, length_scale=LENGTH_SCALE)


def main():
    vdir = video_dir(sys.argv[1] if len(sys.argv) > 1 else None)
    bdir = build_dir(vdir)
    adir = bdir / "audio"
    adir.mkdir(exist_ok=True)
    if not VOICE.exists():
        sys.exit(f"missing voice model {VOICE} (see SKILL.md setup)")
    voice = None
    out, total, made = {}, 0.0, 0
    # optional per-video pronunciation rules (words_extra.py: EXTRA = [(regex, repl)]),
    # applied before the shared WORDS so videos never need to edit src/common/words.py
    extra = []
    ef = vdir / "words_extra.py"
    if ef.exists():
        ns = {}
        exec(ef.read_text(encoding="utf-8"), ns)
        extra = ns.get("EXTRA", [])

    def say(text):
        import re
        for pat, rep in extra:
            text = re.sub(pat, rep, text)
        return speakable(text)

    for sid, sents in load_script(vdir):
        out[sid] = []
        for i, s in enumerate(sents):
            spoken = say(s)
            wav = adir / (hashlib.md5(f"{LENGTH_SCALE}|{spoken}".encode()).hexdigest() + ".wav")
            if not wav.exists():
                if voice is None:
                    from piper import PiperVoice
                    voice = PiperVoice.load(str(VOICE))
                synth(voice, spoken, wav)
                made += 1
            with wave.open(str(wav)) as w:
                dur = w.getnframes() / w.getframerate()
            out[sid].append({"file": str(wav), "dur": round(dur, 3), "text": s})
            total += dur
            print(f"{sid}[{i}] {dur:5.2f}s  {s[:70]}")
    dj, text = bdir / "durations.json", json.dumps(out, indent=1)
    # rewrite only on change: its mtime tells the build which scene renders are stale
    if not dj.exists() or dj.read_text(encoding="utf-8") != text:
        dj.write_text(text, encoding="utf-8")
    print(f"total narration {total/60:.1f} min, {made} new wavs")
    print(summary(out))


if __name__ == "__main__":
    main()
