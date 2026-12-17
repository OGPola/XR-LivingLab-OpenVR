# -*- coding: utf-8 -*-
# Copyright (c) 2026 s36221-arch
# SPDX-License-Identifier: GPL-3.0-only
# Project: Vaporwave Drive (working title / tytul roboczy)
"""Generate the project's own music / Generuje wlasna muzyke projektu.

Run once with any Python 3 (standard library only): python tools/make_music.py
Writes three loops of exactly the same length to ../assets/audio. main.py
starts them together and only changes their volume. Every note is written and
synthesized here: no samples, no recordings, no quotes from other songs.
Generated files: CC BY-SA 4.0, s36221-arch (2026).

140 BPM, D minor, 8 bars (Dm Bb F C, two bars each) / 8 taktow, d-moll:
  music_base   kick, rolling bass, hats, soft pad / stopa, bas, hi-hat, tlo
  music_drive  gated snare and arpeggio / werbel i arpeggio
  music_turbo  lead melody, fast hats, crash / melodia, szybkie hi-haty
"""
import math
import random

from make_sounds import RATE, TAU, room, thump, write

BPM = 140
STEP = 4725             # samples per 16th note at 44100 Hz: 60 / 140 / 4 s
BARS = 8
LENGTH = STEP * 16 * BARS
PEAKS = dict(music_base=.22, music_drive=.17, music_turbo=.17)

A4 = 440.0
NAMES = dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)
# Bass root and chord tones for every two bars / bas i skladniki akordow
CHORDS = [('D2', ('D4', 'F4', 'A4', 'D5')), ('Bb1', ('D4', 'F4', 'Bb4', 'D5')),
          ('F2', ('C4', 'F4', 'A4', 'C5')), ('C2', ('C4', 'E4', 'G4', 'C5'))]
MELODY = ['D5 - A4 D5 - F5 - E5', 'D5 - A4 D5 - A5 - G5',
          'F5 - D5 F5 - G5 - F5', 'D5 - Bb4 D5 - F5 - G5',
          'A5 - F5 A5 - C6 - A5', 'G5 - F5 C5 - F5 - G5',
          'G5 - E5 G5 - A5 - G5', 'E5 - C5 E5 G5 A5 C6 A5']
ARPEGGIO = (0, 1, 2, 3, 2, 1, 2, 3, 0, 2, 1, 3, 2, 3, 1, 2)


def freq(name):
    """'Bb4' -> Hz."""
    flat = 1 if 'b' in name[1:] else 0
    return A4 * 2 ** ((NAMES[name[0]] - flat + 12 * (int(name[-1]) - 4)) / 12.0)


class Loop(object):
    """Circular stereo buffer: tails wrap around, so the loop has no seam.
    Bufor kolowy: wybrzmienia przechodza na poczatek, petla nie ma szwu."""

    def __init__(self):
        self.left, self.right = [0.0] * LENGTH, [0.0] * LENGTH

    def add(self, samples, step, gain=1.0, pan=0.0, shift=0):
        angle = (pan + 1.0) * math.pi / 4
        gl, gr = gain * math.cos(angle), gain * math.sin(angle)
        at, left, right = int(step * STEP) + shift, self.left, self.right
        for i, v in enumerate(samples):
            k = (at + i) % LENGTH
            left[k] += v * gl
            right[k] += v * gr

    def duck(self, depth):
        # Quieter right after every kick: the pumping feel / pompowanie.
        beat = STEP * 4
        curve = [1.0 - depth * (1.0 - min(1.0, i / (beat * .55))) ** 2 for i in range(beat)]
        for side in (self.left, self.right):
            for i in range(LENGTH):
                side[i] *= curve[i % beat]

    def reverb(self, wet):
        for side, spread in ((self.left, 0), (self.right, 23)):
            tail = room(side[-RATE:] + side, spread)[RATE:]     # pre-roll keeps it seamless
            for i, v in enumerate(tail):
                side[i] += wet * v

    def mix(self, other):
        for mine, theirs in ((self.left, other.left), (self.right, other.right)):
            for i, v in enumerate(theirs):
                mine[i] += v

    def save(self, name):
        sides = [[math.tanh(1.7 * v) for v in side] for side in (self.left, self.right)]
        write(name + '.wav', sides, PEAKS[name])


def saw_note(f, seconds, decay, cutoff, floor, detune=(-6, 6), attack=.004):
    """Detuned saws through a closing low-pass / pily przez zamykany filtr."""
    n = int(RATE * seconds)
    phases = [(k * .37) % 1.0 for k in range(len(detune))]
    steps = [f * 2 ** (c / 1200.0) / RATE for c in detune]
    out, low, low2 = [], 0.0, 0.0
    release = int(RATE * .012)
    for i in range(n):
        t = i / float(RATE)
        value = 0.0
        for k, step in enumerate(steps):
            phases[k] = (phases[k] + step) % 1.0
            value += 2.0 * phases[k] - 1.0
        g = 1.0 - math.exp(-TAU * (floor + (cutoff - floor) * math.exp(-t / decay)) / RATE)
        low += g * (value / len(steps) - low)
        low2 += g * (low - low2)
        out.append(low2 * min(1.0, t / attack) * min(1.0, (n - i) / float(release)))
    return out


def sine_note(f, seconds):
    n = int(RATE * seconds)
    return [math.sin(TAU * f * i / RATE) * min(1.0, i / 150.0, (n - i) / 500.0) for i in range(n)]


def hat(rng, seconds, decay):
    """High-passed noise / szum gornoprzepustowy."""
    out, a, b = [], 0.0, 0.0
    for i in range(int(RATE * seconds)):
        x = rng.uniform(-1, 1)
        y = x - 2 * a + b
        a, b = x, a
        out.append(y * .25 * math.exp(-i / (RATE * decay)))
    return out


def snare(rng):
    """Noise and a tone with a gated tail, the sound of the eighties."""
    out, low, gate = [], 0.0, int(RATE * .21)
    for i in range(gate):
        t = i / float(RATE)
        low += .45 * (rng.uniform(-1, 1) - low)
        tail = .55 * math.exp(-t / .05) + .30 * min(1.0, (gate - i) / 900.0)
        tone = math.sin(TAU * (185 + 60 * math.exp(-t / .02)) * t) * math.exp(-t / .06)
        out.append(low * tail + .5 * tone)
    return out


def crash(rng):
    out, last = [], 0.0
    for i in range(int(RATE * 2.2)):
        x = rng.uniform(-1, 1)
        out.append((x - last) * .5 * math.exp(-i / (RATE * .55)) * min(1.0, i / 60.0))
        last = x
    return out


def base():
    rng = random.Random(1)
    drums, tones, pads = Loop(), Loop(), Loop()
    kick = thump(170, 47, .10)
    closed, opened = hat(rng, .05, .012), hat(rng, .12, .035)
    for beat in range(BARS * 4):
        drums.add(kick, beat * 4, .75)
        drums.add(opened, beat * 4 + 2, .62, .15)
        for k in (1, 3):
            drums.add(closed, beat * 4 + k, .50, -.2)
    for c, (root, chord) in enumerate(CHORDS):
        f = freq(root)
        low = saw_note(f, .105, .06, 3400, 420)
        high = saw_note(2 * f, .105, .06, 3800, 520)
        sub = sine_note(f, .105)
        for step in range(32):
            if step % 4 == 0:
                continue                    # the kick has the beat / tu gra stopa
            at = c * 32 + step
            tones.add(high if step % 8 in (3, 7) else low, at, 1.15)
            tones.add(sub, at, .28)
        for i, name in enumerate(chord[:3]):
            pad = saw_note(freq(name), 32 * STEP / float(RATE), 2.5, 2600, 1500, (-11, 0, 10), .06)
            pads.add(pad, c * 32, .42, (-.6, .0, .6)[i])
    pads.duck(.75)
    pads.reverb(.5)
    drums.mix(tones)
    drums.mix(pads)
    drums.save('music_base')


def drive():
    rng = random.Random(2)
    drums, arp = Loop(), Loop()
    hit = snare(rng)
    for beat in range(BARS * 4):
        if beat % 2:
            drums.add(hit, beat * 4, .62)
    for step, gain in ((118, .4), (122, .5), (123, .4), (125, .55), (126, .65), (127, .75)):
        drums.add(hit, step, gain * .7, (step % 3 - 1) * .4)     # fill before the loop / przejscie
    for c, (root, chord) in enumerate(CHORDS):
        notes = [saw_note(freq(n) * 2, .15, .045, 4200, 500, (-5, 5)) for n in chord]
        for step in range(32):
            note, at = notes[ARPEGGIO[step % 16]], c * 32 + step
            side = -.5 if step % 2 else .5
            accent = 1.0 if step % 4 == 0 else .75
            arp.add(note, at, 1.05 * accent, side)
            arp.add(note, at + 3, .42 * accent, -side)      # dotted echo / echo
            arp.add(note, at + 6, .2 * accent, side)
    arp.duck(.45)
    arp.reverb(.35)
    drums.mix(arp)
    drums.save('music_drive')


def turbo():
    rng = random.Random(3)
    drums, lead = Loop(), Loop()
    closed, splash = hat(rng, .04, .010), crash(rng)
    for step in range(BARS * 16):
        drums.add(closed, step, (.30, .16, .24, .16)[step % 4], .35 if step % 2 else -.35)
    drums.add(splash, 0, .32)
    drums.add(splash, 64, .24)
    for bar, line in enumerate(MELODY):
        names = line.split()
        for i, name in enumerate(names):
            if name == '-':
                continue
            held = 2 if i + 1 < len(names) and names[i + 1] == '-' else 1
            seconds = held * 2 * STEP / float(RATE) * .92
            note = saw_note(freq(name), seconds, .25, 4800, 1500, (-14, -5, 4, 13))
            at = bar * 16 + i * 2
            lead.add(note, at, .95)
            lead.add(note, at + 3, .28, -.7)
            lead.add(note, at + 6, .15, .7)
            lead.add(saw_note(freq(name) / 2, seconds, .2, 2400, 800), at, .40)
    lead.duck(.35)
    lead.reverb(.45)
    drums.mix(lead)
    drums.save('music_turbo')


if __name__ == '__main__':
    base()
    drive()
    turbo()
