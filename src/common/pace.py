"""The calm-pace rules (user rule, 2026-12-28), in one place.

The videos felt like a documentation readout: ~2,100 words at ~175 words a minute with
almost no gap between sentences. A video should feel like a calm YouTube explainer.
tts.py, kit.py and sheet.py take their timing from here; `video.py lint` runs check().
"""
LENGTH_SCALE = 1.2         # Piper: > 1 speaks slower (1.0 was ~175 words a minute, this is ~145)
PAD = 0.7                  # silence after every sentence (was 0.35)
SCENE_PAD = 1.0            # extra beat at the end of every scene, before the next idea

MAX_WORDS = 1600           # whole narration
MAX_WPM = 145              # words per minute of finished video, pauses included
MAX_AVG_SENTENCE = 14      # words
MAX_SENTENCE = 22          # words
MAX_SCENE_WORDS = 120      # one idea per scene
MIN_MINUTES, MAX_MINUTES = 10, 15


def stats(durs):
    """durs = durations.json content: {scene_id: [{"dur": s, "text": str}, ...]}."""
    sents = [s for scene in durs.values() for s in scene]
    words = sum(len(s["text"].split()) for s in sents)
    secs = sum(s["dur"] + PAD for s in sents) + SCENE_PAD * len(durs)
    return {"words": words, "sentences": len(sents), "scenes": len(durs), "minutes": secs / 60,
            "wpm": words / (secs / 60) if secs else 0, "avg": words / len(sents) if sents else 0}


def summary(durs):
    s = stats(durs)
    return (f"pace: {s['minutes']:.1f} min video, {s['words']} words, {s['wpm']:.0f} words/min, "
            f"{s['avg']:.1f} words/sentence, {s['scenes']} scenes")


def check(durs):
    """List of pace problems, empty when the narration is calm enough."""
    s, out = stats(durs), []
    if s["words"] > MAX_WORDS:
        out.append(f"{s['words']} words, max {MAX_WORDS}: cut facts, do not compress them")
    if s["wpm"] > MAX_WPM:
        out.append(f"{s['wpm']:.0f} words/min, max {MAX_WPM}")
    if s["avg"] > MAX_AVG_SENTENCE:
        out.append(f"{s['avg']:.1f} words per sentence on average, max {MAX_AVG_SENTENCE}")
    if s["minutes"] > MAX_MINUTES:
        out.append(f"{s['minutes']:.1f} min, max {MAX_MINUTES}: cut a scene")
    if s["minutes"] < MIN_MINUTES:
        out.append(f"{s['minutes']:.1f} min, min {MIN_MINUTES}: spend longer on the main example, "
                   "do not add new facts")
    for sid, scene in durs.items():
        n = sum(len(x["text"].split()) for x in scene)
        if n > MAX_SCENE_WORDS:
            out.append(f"scene {sid}: {n} words, max {MAX_SCENE_WORDS}: split it or cut it")
        for i, x in enumerate(scene):
            k = len(x["text"].split())
            if k > MAX_SENTENCE:
                out.append(f"{sid}[{i}]: {k} words, max {MAX_SENTENCE}: '{x['text'][:50]}...'")
    return out
