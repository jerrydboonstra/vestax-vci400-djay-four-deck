"""Write a VCI-400 djay mapping where play, cue and the hot-cue pads follow the deck-select buttons.

v4 (2026-12-04). A listener recording of Jerry's controller showed the VCI-400 itself moves the
jog, jog touch, pitch, loops and roll pads to deck C's (or D's) MIDI channel when DECK C (D) is
pressed, and his Edit mapping already routes those by channel. v1 to v3 also routed them inside
djay and fought the hardware. Only these send the same message whatever deck is selected:
play (note 26) and cue (note 25) on the A/B channel, and the four hot-cue pads (notes 27-30) on
the C/D channel, all wired to deck A (B). This routes just those by a djay modifier
(vciLeftLayer, vciRightLayer: 0 = A/B, 1 = C/D) that the deck-select buttons set (note 34 = A/B,
35 = C/D, on the A/B channel), with the same value on press and release. Shift variants that
already carry a condition stay on deck A/B. Everything else is copied unchanged, the stem pad
(ch 4 note 7) included.

Usage: python3 make_four_deck.py <source.djayMidiMapping> <out.djayMidiMapping> [--drop-touch]
       [--stems=none|left2|four] [--uuid] [--no-logo]
"""
import copy, plistlib, sys

src, out = sys.argv[1], sys.argv[2]
with open(src, "rb") as f:
    d = plistlib.load(f)

SIDES = [  # (layer variable, channel of A/B, channel of C/D, deck when 0, deck when 1)
    ("vciLeftLayer", 2, 4, "turntable1", "turntable3"),
    ("vciRightLayer", 3, 5, "turntable2", "turntable4"),
]
NOTES_AB = {25, 26}            # cue, play: sent on the A/B channel in both layers
NOTES_CD = {27, 28, 29, 30}    # hot-cue pads: sent on the C/D channel in both layers

# v5 (2026-12-04): a recording with releases showed the controller sends "jog touched" (note 39,
# value 127) for the newly selected deck every time the A/C (B/D) switch moves, and no release
# until the switch moves back. djay then holds that deck in scratch mode, so it won't play:
# "deck A only plays when C is selected". The same symptom and a touch-sensor cause are in a
# 2012 DJ TechTools thread (vc-400-ege-issue). v5 drops the jog-touch mapping; the jog wheel
# still seeks and bends.
# v6 (2026-12-04): Jerry recalibrated the left jog's touch-sensitivity dial on the front panel
# (fully counter-clockwise, then up until the ring changes colour, then back a little) and touch
# works again (ring turns red, scratches), so jog touch is mapped again. Pass --drop-touch to get
# v5 back if a sensor sticks on.
TOUCH_NOTE = 39
dropped = []
if "--drop-touch" in sys.argv:
    dropped = [c for c in d["controls"] if c["midiMessageType"] == 1 and c["midiData"] == TOUCH_NOTE
               and c["midiChannel"] in (2, 3, 4, 5)]
    d["controls"] = [c for c in d["controls"] if c not in dropped]
    assert len(dropped) == 4, f"expected jog touch on 4 deck channels, found {len(dropped)}"

kept, new, n = [], [], 0
for c in d["controls"]:
    side = next((s for s in SIDES if c["midiChannel"] in (s[1], s[2])), None)
    deck, _, action = c["keyPath"].partition(".")
    if side and c["midiMessageType"] == 1 and not c.get("condition") and deck == side[3] and (
            (c["midiChannel"] == side[1] and c["midiData"] in NOTES_AB) or
            (c["midiChannel"] == side[2] and c["midiData"] in NOTES_CD)):
        n += 1
        for val, dk in ((0, side[3]), (1, side[4])):
            e = copy.deepcopy(c)
            e["keyPath"] = f"{dk}.{action}"
            e["condition"] = f"{side[0]} == {val}"
            new.append(e)
        continue
    kept.append(c)

assert n == 2 * (2 + 1 + 4 * 2), f"expected 22 entries (cue+shift, play, 4 hot cues+shift; both sides), found {n}"
for var, ch_ab, _, _, _ in SIDES:
    for note, val in ((34, 0), (35, 1)):
        new.append({"keyPath": "application.modifierValueToggle", "actionParameter": var,
                    "actionParameter2": val, "actionParameter3": val,
                    "midiChannel": ch_ab, "midiMessageType": 1, "midiData": note})

# v7 (2026-12-04, Jerry: "map 2 neural ... on the top left ... drums and vocal"): the left
# side's top-left pad (note 7) toggles drums, the pad beside it (note 8) toggles vocals.
# v8 (2026-12-05, Jerry, for the public copies: no stems in one file, "stem set into the top 4
# buttons on each side" in a second): --stems none|left2|four (default left2 = v7).
#   none:  the top FX pads (notes 7-10) stay djay's stock bounce FX on every deck; Jerry's
#          learned stem solo (ch 4 note 7, deck 1 only) becomes deck 3's flanger, as on deck 4.
#   left2: v7.
#   four:  notes 7-10 on each side toggle drums, bass, melody, vocals on the deck its switch picks
#          (ch 2/4 left, ch 3/5 right). Notes 7-10 are the FX bounce row in djay's own mapping.
# Stem numbers are djay's four-track channels: channel 2 soloed left only bass (tested); drums = 1,
# melody = 3 and vocals = 4 are inferred, not documented. Muted toggles, as djay's DDJ-REV5 uses.
mode = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--stems=")), "left2")
assert mode in ("none", "left2", "four"), mode
STEMS = {7: "unmixerFourTrackChannel1Muted", 8: "unmixerFourTrackChannel2Muted",
         9: "unmixerFourTrackChannel3Muted", 10: "unmixerFourTrackChannel4Muted"}
learned = [c for c in kept if c["midiChannel"] == 4 and c["midiMessageType"] == 1
           and c["midiData"] == 7 and not c.get("condition")]
assert len(learned) == 1 and "unmixer" in learned[0]["keyPath"], "expected the learned stem solo on ch 4 note 7"
if mode == "none":
    learned[0].clear()
    learned[0].update({"keyPath": "turntable3.fxBounceFlanger", "midiChannel": 4,
                       "midiMessageType": 1, "midiData": 7})
else:
    pads = {7: STEMS[7], 8: STEMS[10]} if mode == "left2" else STEMS
    chans = ((2, "turntable1"), (4, "turntable3")) if mode == "left2" else \
            ((2, "turntable1"), (4, "turntable3"), (3, "turntable2"), (5, "turntable4"))
    chs = {ch for ch, _ in chans}
    before = len(kept)
    kept = [c for c in kept if not (c["midiChannel"] in chs and c["midiMessageType"] == 1
                                    and c["midiData"] in pads and not c.get("condition"))]
    assert before - len(kept) == len(chans) * len(pads), f"removed {before - len(kept)}"
    for ch, deck in chans:
        for note, action in pads.items():
            new.append({"keyPath": f"{deck}.{action}", "midiChannel": ch, "midiMessageType": 1,
                        "midiData": note, "output": {}})
if "--uuid" in sys.argv:  # a second mapping beside the first needs its own id in djay
    import uuid
    d["uuid"] = str(uuid.uuid4()).upper()
if "--no-logo" in sys.argv:  # public copies: leave out the embedded Vestax logo image
    d.pop("logoImage", None)

d["controls"] = kept + new
with open(out, "wb") as f:
    plistlib.dump(d, f, fmt=plistlib.FMT_XML)
print(f"{len(kept) + n + len(dropped)} controls in, {len(dropped)} jog-touch dropped, {len(kept)} kept, {len(new)} added, {len(d['controls'])} out")
