# -*- coding: utf-8 -*-
# Copyright (c) 2026 s36221-arch
# SPDX-License-Identifier: GPL-3.0-only
# Project: Vaporwave Drive (working title / tytul roboczy)
"""Generate the project's own sounds / Generuje wlasne dzwieki projektu.

Run once with any Python 3 (standard library only); writes WAV files to
../assets/audio. Sounds are synthesized from sine waves, so there is no
third-party material. Generated files: CC BY-SA 4.0, s36221-arch (2026).

Uruchom raz dowolnym Pythonem 3: python tools/make_sounds.py
"""
import math
import os
import struct
import wave

RATE = 44100
PEAK = 0.32             # moderate level, no harsh sounds / umiarkowana glosnosc
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'audio')

# Rising major-pentatonic steps for combo 1..8 / rosnace stopnie pentatoniki.
PICKUP_STEPS = [0, 2, 4, 7, 9, 12, 14, 16]
PICKUP_ROOT = 880.0     # Hz (A5)


def envelope(t, length, attack=0.004, release=0.02):
    if t < attack:
        return t / attack
    tail = length - t
    if tail < release:
        return max(tail / release, 0.0)
    return 1.0


def tone(freq, length, decay):
    """Bright bell-like note: sine with two soft overtones, exponential decay."""
    samples = []
    for i in range(int(RATE * length)):
        t = i / float(RATE)
        wave_value = (math.sin(2 * math.pi * freq * t) +
                      .3 * math.sin(2 * math.pi * freq * 2 * t) +
                      .12 * math.sin(2 * math.pi * freq * 3 * t)) / 1.42
        samples.append(wave_value * math.exp(-t / decay) * envelope(t, length))
    return samples


def mix_in(target, source, offset):
    start = int(RATE * offset)
    need = start + len(source) - len(target)
    if need > 0:
        target.extend([0.0] * need)
    for i, value in enumerate(source):
        target[start + i] += value


def write(name, samples, peak=PEAK):
    top = max(abs(v) for v in samples) or 1.0
    frames = b''.join(struct.pack('<h', int(v / top * peak * 32767)) for v in samples)
    path = os.path.join(OUT_DIR, name)
    out = wave.open(path, 'wb')
    try:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(frames)
    finally:
        out.close()
    print('wrote', os.path.normpath(path), '%.2f s' % (len(samples) / float(RATE)))


def pickup(step):
    # Two quick notes, the second a fifth higher: a short "bling" / krotki "dzyn".
    f = PICKUP_ROOT * 2 ** (step / 12.0)
    samples = tone(f, .09, .05)
    mix_in(samples, tone(f * 1.5, .26, .09), .055)
    return samples


def combo_lost():
    # Soft falling glide, quieter than pickups / lagodny opadajacy ton.
    length, samples, phase = .36, [], 0.0
    for i in range(int(RATE * length)):
        t = i / float(RATE)
        freq = 440.0 * (0.5 ** (t / length))
        phase += 2 * math.pi * freq / RATE
        samples.append(.6 * math.sin(phase) * envelope(t, length, .01, .08) * (1 - .5 * t / length))
    return samples


if __name__ == '__main__':
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    for level, step in enumerate(PICKUP_STEPS, 1):
        write('pickup_%d.wav' % level, pickup(step))
    # Quieter than the pickups / ciszej niz zebranie.
    write('combo_lost.wav', combo_lost(), peak=.2)
