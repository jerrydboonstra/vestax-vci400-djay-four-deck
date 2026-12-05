# Vestax VCI-400 four-deck mappings for djay Pro

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Two MIDI mappings that let a Vestax VCI-400 run four decks in Algoriddim's djay Pro 6 on a Mac.

![Vestax VCI-400](vci-400.jpg)

**Shared as is. No support.** I made these for my own controller and no longer own it. I won't answer questions, fix bugs or update them for new djay versions. Issues are off, and I won't review pull requests. If it breaks, fork it.

**Not affiliated** with Vestax, Algoriddim or anyone else. Vestax, VCI-400, djay and Neural Mix are their owners' trademarks. Both files are edits of the VCI-400 mapping built into djay.

## The two files

- **[Vestax VCI-400 Four Decks](Vestax%20VCI-400%20Four%20Decks.djayMidiMapping)** (tested): the A/C and B/D switches pick which deck each side controls. Play, cue, hot cues, the jog, pitch, loops and pads follow the switch. All four mixer channels work. The pads keep djay's usual effects and loops.
- **[Vestax VCI-400 Four Decks Stems](Vestax%20VCI-400%20Four%20Decks%20Stems.djayMidiMapping)** (untested): the same, except the top row of four pads on each side (the effect pads) toggles Neural Mix stems instead of effects: drums, bass, melody, vocals, left to right, on the deck that side controls. The row below (bounce loops) and the small pads are unchanged. I never ran this file on the controller. If it doesn't work, use the first one.

## Install

1. Double-click the file in Finder. djay adds it.
2. Plug in the VCI-400, then in djay open Settings, MIDI, Vestax VCI-400, and pick the configuration.

To install by hand, quit djay and copy the file into `Music/djay/MIDI Mappings/` in your home folder.

## Known limits

- Built and tested only in djay Pro 6.0 on macOS. Older versions may not load it.
- Neural Mix works only on your own music files. It does not work on tracks from streaming services (Apple Music and Spotify both failed).
- The stems file assumes djay's stem order is drums, bass, melody, vocals. Algoriddim does not document it.
- If a jog wheel holds the deck still or won't scratch, turn that jog's touch-sensitivity dial on the front panel fully left, then right until the ring changes colour, then back a little.

## Rebuilding

[`make_four_deck.py`](make_four_deck.py) builds both files from djay's own VCI-400 mapping, after you save an editable copy in djay (Settings, MIDI, Edit). The options are at the top of the file:

```
python3 make_four_deck.py "Vestax VCI-400 Edit.djayMidiMapping" out.djayMidiMapping --stems=four --uuid --no-logo   # the Stems file; --stems=none for the other
```

## Licence

MIT, for the script and this README; see LICENSE. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. The mapping files are shared on the same terms, as far as that is mine to say.
