# -*- coding: utf-8 -*-
# Copyright (c) 2026 s36221-arch
# SPDX-License-Identifier: GPL-3.0-only
# Project: Vaporwave Drive (working title / tytul roboczy)
"""Generate the project's own sounds / Generuje wlasne dzwieki projektu.

Run once with any Python 3 (standard library only); writes WAV files to
../assets/audio. Everything is synthesized here, so there is no third-party
material. Generated files: CC BY-SA 4.0, s36221-arch (2026).

Uruchom raz dowolnym Pythonem 3: python tools/make_sounds.py

Layers of a pickup / Warstwy dzwieku zebrania:
  thump    short low sine drop, gives weight / niskie uderzenie
  tick     a few ms of bright noise, marks the moment / klik ataku
  arpeggio three warm FM bells going up / trzy dzwonki w gore
  whoosh   quiet rising noise, the car speeds up / cichy szum przyspieszenia
  sparkle  tiny notes when the sparks reach the combo counter (left side)
  room     small stereo reverb / maly poglos
Other sounds: orb ticks, turbo riser, smashed car, crash, close pass.
Pozostale: kulki, start turbo, rozbite auto, zderzenie, bliski przejazd.
Music is made by make_music.py / muzyke robi make_music.py.
"""
import array
import math
import os
import random
import sys
import wave

RATE = 44100
PEAK = 0.32             # moderate level / umiarkowana glosnosc
PEAK_LOST = 0.2         # losing the combo is quieter / utrata combo jest cichsza
PEAK_ORB = 0.13         # several per second, so quiet / kilka na sekunde, wiec cicho
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'audio')

ROOT = 349.23           # Hz (F4), well below the harsh range / bez piskow
PICKUP_STEPS = [0, 2, 4, 7, 9, 12, 14, 16]      # major pentatonic / pentatonika
ARPEGGIO = [(0.0, 0, .8), (.045, 7, .8), (.09, 12, 1.0)]    # start s, semitones, gain
SPARKLES = [.50, .535, .57, .605, .64, .675]    # s, landing times in main.py
PENTATONIC = [0, 2, 4, 7, 9]
TAU = 2 * math.pi


def hz(semitones):
    return ROOT * 2 ** (semitones / 12.0)


class Track(object):
    """Stereo buffer / Bufor stereo."""

    def __init__(self, seconds):
        self.n = int(RATE * seconds)
        self.left = [0.0] * self.n
        self.right = [0.0] * self.n

    def add(self, samples, start=0.0, gain=1.0, pan=0.0):
        # Equal-power panning, pan -1 left .. 1 right.
        a = (pan + 1.0) * math.pi / 4
        gl, gr, offset = gain * math.cos(a), gain * math.sin(a), int(RATE * start)
        for i in range(min(len(samples), self.n - offset)):
            self.left[offset + i] += samples[i] * gl
            self.right[offset + i] += samples[i] * gr


def bell(freq, seconds, decay, bright=1.6, detune=0.0):
    """Warm FM bell: the overtones die away faster than the note."""
    f = freq * 2 ** (detune / 1200.0)
    out = []
    for i in range(int(RATE * seconds)):
        t = i / float(RATE)
        index = bright * math.exp(-t / (decay * .35))
        value = math.sin(TAU * f * t + index * math.sin(TAU * 2 * f * t))
        out.append(value * math.exp(-t / decay) * min(1.0, t / .003))
    return out


def thump(high, low, decay):
    out, phase = [], 0.0
    for i in range(int(RATE * decay * 5)):
        t = i / float(RATE)
        phase += TAU * (low + (high - low) * math.exp(-t / .025)) / RATE
        out.append(math.sin(phase) * math.exp(-t / decay) * min(1.0, t / .002))
    return out


def tick(rng, seconds=.012):
    out, last = [], 0.0
    for i in range(int(RATE * seconds)):
        value = rng.uniform(-1, 1)
        out.append((value - last) * .5 * math.exp(-i / (RATE * .0025)))
        last = value
    return out


def whoosh(rng, seconds, low, high):
    """Noise through a rising band-pass filter (state variable filter)."""
    out, lp, bp, n = [], 0.0, 0.0, int(RATE * seconds)
    for i in range(n):
        t = i / float(n)
        f = 2 * math.sin(math.pi * low * (high / low) ** t / RATE)
        lp += f * bp
        bp += f * (rng.uniform(-1, 1) - lp - .5 * bp)
        out.append(bp * math.sin(math.pi * t ** .7) ** 2)
    return out


def comb(samples, delay, feedback, damp):
    buf, out, store, p = [0.0] * delay, [], 0.0, 0
    for x in samples:
        y = buf[p]
        store = y * (1 - damp) + store * damp
        buf[p] = x + store * feedback
        p = (p + 1) % delay
        out.append(y)
    return out


def allpass(samples, delay, gain=.5):
    buf, out, p = [0.0] * delay, [], 0
    for x in samples:
        y = buf[p]
        buf[p] = x + y * gain
        out.append(y - x * gain)
        p = (p + 1) % delay
    return out


def room(samples, spread):
    total = [0.0] * len(samples)
    for delay in (1116, 1277, 1422, 1557):
        for i, v in enumerate(comb(samples, delay + spread, .74, .35)):
            total[i] += v * .25
    return allpass(allpass(total, 556 + spread), 225 + spread)


def finish(track, wet, fade):
    """Reverb, gentle saturation and fade-out / poglos, nasycenie, wyciszenie."""
    sides = []
    for dry, spread in ((track.left, 0), (track.right, 23)):
        tail = room(dry, spread)
        mixed = [math.tanh(1.2 * (d + wet * w)) for d, w in zip(dry, tail)]
        n, f = len(mixed), int(RATE * fade)
        for i in range(f):
            mixed[n - f + i] *= (1.0 - i / float(f)) ** 2
        sides.append(mixed)
    return sides


def write(name, sides, peak=PEAK):
    top = max(max(abs(v) for v in side) for side in sides) or 1.0
    data = array.array('h')
    for l, r in zip(*sides):
        data.append(int(l / top * peak * 32767))
        data.append(int(r / top * peak * 32767))
    if sys.byteorder == 'big':
        data.byteswap()
    path = os.path.join(OUT_DIR, name)
    out = wave.open(path, 'wb')
    try:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(data.tobytes())
    finally:
        out.close()
    print('wrote', os.path.normpath(path), '%.2f s' % (len(sides[0]) / float(RATE)))


def pickup(level):
    rng = random.Random(level)
    step = PICKUP_STEPS[level - 1]
    track = Track(1.05)
    track.add(thump(150, 62, .075), 0.0, .75)
    track.add(tick(rng), 0.0, .4)
    for start, up, gain in ARPEGGIO:
        for cents, pan in ((-6, -.45), (6, .45)):
            track.add(bell(hz(step + up), .6, .17, 2.4, cents), start, .34 * gain, pan)
        track.add(bell(hz(min(step + up + 12, 32)), .4, .10, .9), start + .012, .13 * gain, -.5 + 8 * start)
    # Soft octave and fifth below make it a chord, not a beep / akord zamiast pisku.
    track.add(bell(hz(step - 12), .8, .3, .6), 0.0, .22, -.2)
    track.add(bell(hz(step - 5), .8, .3, .6), 0.0, .16, .2)
    track.add(whoosh(rng, .42, 350, 2600), .02, .20 + .02 * level)
    for i, at in enumerate(SPARKLES):
        note = PENTATONIC[(i * 2 + level) % 5] + 24 + (12 if i > 3 else 0)
        track.add(bell(hz(min(note, 36)), .18, .05, .5), at, .15, -.6)
    return finish(track, .5, .25)


def milestone(size):
    """Every 5th combo: a wide rising major-ninth chord / szeroki akord."""
    rng = random.Random(100 + size)
    # Chord tones in F major, so they fit the music / akordy w tonacji muzyki.
    chord = ((0, 4, 7, 11, 14, 19, 24), (5, 9, 12, 16, 19, 24, 26), (7, 11, 14, 19, 21, 24, 28))[size - 1]
    base = chord[0]
    track = Track(1.75)
    track.add(thump(190, 48, .12), 0.0, .95)
    track.add(tick(rng), 0.0, .25)
    for i, note in enumerate(chord):
        for cents, pan in ((-7, -.7), (7, .7)):
            track.add(bell(hz(note), 1.0, .30, 2.4, cents), .042 * i, .24, pan)
    for note, pan in ((base - 12, 0.0), (chord[2] - 12, -.4), (chord[1], .4), (chord[3], 0.0)):
        track.add(bell(hz(note), 1.5, .6, .5), 0.0, .17, pan)
    track.add(whoosh(rng, .7, 250, 3200), .02, .36)
    for i in range(10):
        note = PENTATONIC[(i + size) % 5] + (24 if i < 5 else 36)
        track.add(bell(hz(min(note, 38)), .2, .06, .5), .50 + .035 * i, .14, -.6 + .05 * i)
    return finish(track, .6, .5)


def combo_lost():
    """Tape stop: a soft chord slows down / zatrzymana tasma."""
    seconds, n = .75, int(RATE * .75)
    track = Track(.95)
    for up, pan in ((0, -.3), (3, .3), (7, 0.0), (10, .2)):
        phase, low, out = 0.0, 0.0, []
        for i in range(n):
            t = i / float(n)
            phase += hz(up) * (1.0 - .72 * t ** 1.4) / RATE
            # Triangle wave through a closing low-pass / trojkat i filtr dolnoprzepustowy.
            value = 4 * abs(phase % 1.0 - .5) - 1
            low += (value - low) * (.30 * (1 - t) ** 2 + .02)
            out.append(low * min(1.0, i / (RATE * .008)) * (1 - t) ** 1.2)
        track.add(out, 0.0, .3, pan)
    return finish(track, .35, .2)


def noise_burst(rng, seconds, high, low, decay):
    """Low-passed noise that gets darker: an explosion / wybuch."""
    out, a, b = [], 0.0, 0.0
    for i in range(int(RATE * seconds)):
        t = i / float(RATE)
        g = 1.0 - math.exp(-TAU * (low + (high - low) * math.exp(-t / (decay * .5))) / RATE)
        a += g * (rng.uniform(-1, 1) - a)
        b += g * (a - b)
        out.append(b * math.exp(-t / decay) * min(1.0, t / .002))
    return out


def orb(index):
    """Tiny pluck; four in a row climb to the next crystal / cztery w gore."""
    track = Track(.22)
    note = (12, 14, 16, 19)[index - 1]
    track.add(bell(hz(note), .2, .05, 1.1), 0.0, .5, -.25 + .1 * index)
    track.add(bell(hz(note + 12), .12, .025, .6), 0.0, .2, .2)
    return finish(track, .15, .06)


def turbo():
    """Impact, rising chord and a long whoosh / uderzenie, akord i swist."""
    rng = random.Random(77)
    track = Track(2.0)
    track.add(thump(210, 40, .22), 0.0, 1.1)
    track.add(noise_burst(rng, .9, 5000, 300, .25), 0.0, .9)
    track.add(whoosh(rng, 1.5, 220, 5200), .05, .9)
    for i, note in enumerate((-12, -5, 0, 4, 7, 12, 16, 19, 24, 28)):
        for cents, pan in ((-9, -.8), (9, .8)):
            track.add(bell(hz(note), 1.2, .38, 2.8, cents), .035 * i, .22, pan)
    return finish(track, .6, .6)


def smash():
    """A car breaks into pieces: boom, crunch, falling glass / rozbite auto."""
    rng = random.Random(88)
    track = Track(1.3)
    track.add(thump(230, 38, .16), 0.0, 1.2)
    track.add(noise_burst(rng, .7, 7000, 250, .14), 0.0, 1.5)
    track.add(tick(rng, .02), 0.0, .9)
    for i in range(16):
        at = .05 + .6 * rng.random() ** 1.5
        track.add(bell(hz(rng.choice((24, 26, 28, 31, 33, 36))), .2, .045, 1.8),
                  at, .16 * (1.0 - at), rng.uniform(-.9, .9))
    for note, pan in ((0, -.4), (7, .4), (12, 0.0)):
        track.add(bell(hz(note), .9, .25, 2.2), .02, .28, pan)
    return finish(track, .5, .4)


def crash():
    """Collision outside turbo: dull, no bright notes / gluche zderzenie."""
    rng = random.Random(99)
    track = Track(.9)
    track.add(thump(150, 36, .14), 0.0, 1.2)
    track.add(noise_burst(rng, .6, 2600, 160, .12), 0.0, 1.5)
    return finish(track, .35, .3)


def near():
    """Air rushing past / swist powietrza przy mijaniu."""
    rng = random.Random(55)
    track = Track(.55)
    for low, high, pan in ((2600, 500, -.5), (3000, 600, .5)):
        track.add(whoosh(rng, .42, low, high), 0.0, 1.0, pan)
    track.add(bell(hz(19), .3, .08, .8), .03, .3)
    track.add(bell(hz(24), .3, .08, .8), .09, .3)
    return finish(track, .3, .12)


if __name__ == '__main__':
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    for number in range(1, len(PICKUP_STEPS) + 1):
        write('pickup_%d.wav' % number, pickup(number))
    for number in (1, 2, 3):
        write('milestone_%d.wav' % number, milestone(number))
    write('combo_lost.wav', combo_lost(), PEAK_LOST)
    for number in (1, 2, 3, 4):
        write('orb_%d.wav' % number, orb(number), PEAK_ORB)
    write('turbo.wav', turbo())
    write('smash.wav', smash())
    write('crash.wav', crash(), .26)
    write('near.wav', near(), .2)
