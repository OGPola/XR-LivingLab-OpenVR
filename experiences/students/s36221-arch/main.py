# -*- coding: utf-8 -*-
# Copyright (c) 2026 s36221-arch
# SPDX-License-Identifier: GPL-3.0-only
# Project: Vaporwave Drive (working title / tytul roboczy)
# Based on XR Living Lab template/main.py (modified 2026-12-09 to 2026-12-17).
# Mesh helper pattern adapted from examples/leaves_on_stream (modified 2026-12-09).
# OpenXR grip pose / analog input pattern after examples/art_portal (2026-12-09).
"""Vaporwave Drive - arcade arousal drive / jazda arcade na pobudzenie.

WorldViz Vizard 8.3.1, Windows. Uruchom F5 i wybierz Desktop lub VR (OpenXR).
Scena proceduralna. Jedyne pliki zewnetrzne to wlasne dzwieki w assets/audio,
wygenerowane skryptem tools/make_sounds.py.

Auto jedzie samo ze stala predkoscia bazowa. Zebrany power-up (swiecacy
krysztal) przyspiesza auto i podbija combo; ominiety - auto zwalnia, a combo
spada do zera. Gracz skreca, zeby zbierac krysztaly, i moze hamowac.
Droga ma lagodne zakrety, ale punkt widzenia nigdy nie jest obracany ani
przesuwany programowo: droga wygina sie przed autem i plynie w strone gracza,
a niebo, slonce i miasto stoja w miejscu jako stabilne odniesienie.

Klawiatura: ENTER start | strzalki w bok kierownica | strzalka w dol hamulec
SPACJA marker TEST | E koniec | R reset | H tablica | HOME widok/kalibracja
ESC wyjscie
Quest: A start | B koniec | grip przy kierownicy: chwyt
lewy spust lub galka w dol hamulec | galka w bok skret

Sprawdzone zrodla API (poza szablonem i przykladami):
https://docs.worldviz.com/vizard/latest/openxr.htm  (CONTROLLER_SQUEEZE_VALUE,
    getLeftHandGrip/getRightHandGrip, getInputState: bool/float/vec2,
    <client>.setVibrationLeftHand/RightHand(duration, frequency, amplitude 0-1))
https://docs.worldviz.com/vizard/latest/commands/viz/playSound.htm
https://docs.worldviz.com/vizard/latest/commands/node3d/alpha.htm
https://docs.worldviz.com/vizard/latest/commands/node3d/blendFunc.htm
https://docs.worldviz.com/vizard/latest/commands/node3d/drawOrder.htm
https://docs.worldviz.com/vizard/latest/commands/viz/vertexColor.htm
https://docs.worldviz.com/vizard/latest/commands/viz/startLayer.htm
https://docs.worldviz.com/vizard/latest/commands/viz/lineWidth.htm
https://docs.worldviz.com/vizard/latest/commands/viz/clip.htm
https://docs.worldviz.com/vizard/latest/commands/node3d/setEuler.htm
https://docs.worldviz.com/vizard/latest/commands/node3d/disable.htm
https://docs.worldviz.com/vizard/latest/commands/vizact/onkeydown.htm

Prototyp dydaktyczny, nie interwencja kliniczna. Nie zapisuje danych uczestnika.
"""
import math
import random

# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput

def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
    viz.setMultiSample(4)
    viz.setOption('viz.default_key.quit', 0)
    viz.go()
    hmd = None
    if choice == 1:
        try:
            import openxr
            openxr.config.AssignDefaultInputActions = True
            client = openxr.getClient()
            if client is None:
                raise RuntimeError('No OpenXR runtime / Brak runtime OpenXR')
            for space in (openxr.REFERENCE_SPACE_STAGE, openxr.REFERENCE_SPACE_LOCAL_FLOOR):
                if client.isReferenceSpaceSupported(space):
                    client.setReferenceSpace(space)
                    break
            else:
                raise RuntimeError('Floor tracking unavailable / Brak sledzenia podlogi')
            hmd = openxr.HMD(window=viz.MainWindow)
            head = hmd.getSensor()
            if head is None:
                raise RuntimeError('No head sensor / Brak sensora glowy')
            hmd.setMonoMirror(True)
            viz.mouse.setOverride(viz.ON)
            link = viz.link(head, viz.MainView)
            print('VR / Gogle: OpenXR')
            return ('VR', openxr, client, hmd, link)
        except Exception as exc:
            if hmd is not None:
                try:
                    hmd.remove()
                except Exception:
                    pass
            print('VR failed; desktop fallback / Blad VR; tryb desktop:', exc)
    viz.mouse.setOverride(viz.ON)
    viz.MainView.setPosition([0,1.55,0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)

class ControllerButtons:
    # Rising edges only; ignore held buttons on focus regain.
    # Tylko nowe nacisniecia; ignoruj przytrzymanie po odzyskaniu fokusu.
    def __init__(self, display, bindings):
        self.mode, self.xr, self.client, self.hmd, self.link = display
        self.bindings = bindings
        self.previous = None
        self.warned = False

    def update(self):
        if self.mode != 'VR':
            return
        try:
            if self.client.getSessionState() != self.xr.SESSION_STATE_FOCUSED:
                self.previous = None
                return
            right = self.xr.getRightHand()
            if right is None:
                self.previous = None
                return
            current = [bool(right.getInputState(getattr(self.xr, name)))
                       for name, callback in self.bindings]
        except Exception as exc:
            self.previous = None
            if not self.warned:
                print('Controller unavailable; use keyboard / Kontroler niedostepny; uzyj klawiatury:', exc)
                self.warned = True
            return
        previous = self.previous
        self.previous = current
        if previous is not None:
            for i, pressed in enumerate(current):
                if pressed and not previous[i]:
                    self.bindings[i][1]()

import vizshape
import time
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, 'assets', 'audio')

# Configuration / Konfiguracja
MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2 # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05  # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300   # Never commit another value / Nie commitowac innej wartosci

# Speed from power-ups / Predkosc z power-upow
BASE_SPEED = 12.0       # m/s (~43 km/h), constant cruise / stala predkosc bazowa
BOOST_STEP = 2.5        # m/s per boost level / na poziom doladowania
MAX_LEVEL = 8           # top speed 12 + 8 * 2.5 = 32 m/s (~115 km/h)
MISS_LEVEL_DROP = 2     # levels lost per missed power-up / spadek za ominiecie
SPEED_UP = 4.0          # m/s^2 towards a higher target / przyspieszanie
SPEED_DOWN = 3.0        # m/s^2 towards a lower target / zwalnianie
BRAKE = 7.0             # m/s^2 at full brake / pelny hamulec
END_BRAKE = 3.0         # m/s^2 automatic stop at the end / hamowanie na koncu
OFFROAD_SPEED = 8.0     # m/s limit beside the road / poza droga
OFFROAD_DRAG = 4.0      # m/s^2 smooth slow-down off the road
STEER_LATERAL = 0.18    # sideways m/s per m/s of speed at full lock
CENTRIFUGAL = 0.8       # outward drift in curves / znoszenie na zakretach
WHEEL_MAX_DEG = 120.0   # full lock / pelny skret kierownicy
STEER_RATE = 2.5        # keys and stick: lock fractions per second
STEER_RETURN = 2.0      # self-centering when released / powrot do srodka
GRAB_DISTANCE = 0.35    # m from the wheel centre to grab it / zasieg chwytu
STICK_DEADZONE = 0.2
EYE_HEIGHT = 1.2        # seated eye height / oczy osoby siedzacej
SEAT_ADJUST = 0.4       # max vertical VR calibration / max korekta wysokosci
SEED = 1986

# Gentle curves; the view never rotates / Lagodne zakrety, widok sie nie obraca
CURVE_MAX = 0.0028      # 1/m, radius >= ~360 m / promien >= ~360 m
CURVE_START = 150.0     # m of straight road first / najpierw prosta
CURVE_EASE = 200.0
CURVE_WAVE = 150.0

# Text board: explanation at the start only / tablica tylko na poczatku
TEXT_SECONDS = 8.0      # stays this long after START / tyle zostaje po starcie
BOARD_MOVE_SECONDS = 2.5
BOARD_DROP = 0.75       # hides behind the hood / chowa sie za maske

# Session phases, s after START / Fazy sesji, s od startu
POWERUPS_FROM = 8.0     # power-ups start, marker 11 / start power-upow
CLOSING_AT = 280.0      # no new power-ups, back to cruise, marker 13

# Power-ups and feedback / Power-upy i informacja zwrotna
POWERUP_POOL = 8
POWERUP_SPACING = 42.0  # m between power-ups / odstep miedzy krysztalami
POWERUP_FIRST = 70.0    # m ahead of the car for the first one / pierwszy
POWERUP_SPAWN = 200.0   # m: they appear near the horizon / pojawiaja sie daleko
POWERUP_FADE = 45.0     # m of fade-in from the horizon colour
POWERUP_LANES = (-3.75, -1.25, 1.25, 3.75)
POWERUP_HEIGHT = 1.1
POWERUP_SIZE = 0.45
PICKUP_AHEAD = 2.6      # m: decided at the tip of the hood / rozstrzygniecie
PICKUP_RADIUS = 1.35    # m sideways tolerance / tolerancja boczna
MAGNET_RANGE = 16.0     # m: a crystal in reach leans towards the car / przyciaganie
# Pickup burst: local, below one per second, no camera shake or time stop.
# Efekt zebrania: lokalny, rzadszy niz raz na sekunde, bez ruchu kamery.
EFFECT_POOL = 2
EFFECT_SECONDS = 0.95
FLASH_SECONDS = 0.22    # soft glow at the crystal / miekka poswiata
FLASH_RADIUS = 0.75     # m at ~3 m from the eyes
RING_SECONDS = 0.42
SPARKS_BURST = 14       # fly outwards / rozpryskuja sie
SPARKS_HOMING = 6       # fly to the combo counter / leca do licznika combo
SPARKS_MILESTONE = (22, 10)
HOMING_DELAY = 0.16
HOMING_STEP = 0.035
HOMING_SECONDS = 0.34
POPUP_SECONDS = 0.8
MILESTONE_EVERY = 5     # bigger reward every n-th combo / wieksza nagroda
MILESTONE_WORDS = (u'SUPER!', u'MEGA!', u'ULTRA!')
GATE_COUNT = 8
GATE_SPACING = 32.0
ENERGY_SECONDS = 2.0    # neon gates follow the boost over >= 2 s / plynnie
COMBO_POS = (-0.52, 0.98, 0.68)
COMBO_POP_SECONDS = 0.12 # fade-in of the counter / pojawienie sie licznika
COMBO_PUNCH = 0.55      # springy jump of the counter / sprezysty podskok
COMBO_GLOW_RISE = 0.15  # s; one smooth swell per crystal / lagodne rozjasnienie
COMBO_GLOW_HOLD = 0.7   # until the sparks have landed / az dolecia iskry
COMBO_GLOW_FALL = 0.45
COMBO_FADE_SECONDS = 0.8 # fade-out after a lost combo / wygaszanie po utracie
VIBRATION_SECONDS = 0.07
VIBRATION_BASE = 0.35   # amplitude 0..1, + VIBRATION_STEP per combo
VIBRATION_STEP = 0.06
SOUND_LEVELS = 8        # pickup_1.wav .. pickup_8.wav, rising pitch
SOUND_LOOP = (6, 7, 8, 7) # melody above level 8 / melodia powyzej 8
MILESTONE_SOUNDS = 3    # milestone_1.wav .. milestone_3.wav

# Scene layout (m) / Uklad sceny
ROAD_HALF = 5.0
LATERAL_LIMIT = ROAD_HALF + 2.0
SLOT_STEP = 4.0
SLOT_NEAR = -16.0
SLOT_FAR = 240.0
GRID_FAR = 170.0
GRID_HALF = 140.0
DASH_LENGTH = 1.8
PROFILE_STEP = 2.0
PALMS_PER_SIDE = 16
PALM_SPACING = 16.0
PALM_GAP = 3.5
PALM_FADE = 45.0
RECYCLE_BEHIND = 16.0
SKY_RADIUS = 900.0
SUN_Z = 560.0
SUN_Y = 95.0            # disc from ~-2.5 to ~22 deg elevation / od -2,5 do 22 st.
SUN_RADIUS = 120.0
CITY_Z = 440.0
BOARD_Z = 3.0
TEXT_Y = 0.99
WHEEL_CENTER = (0.0, 0.88, 0.44)
WHEEL_RADIUS = 0.19
WHEEL_TILT = 25.0       # deg, top away from the driver / gora od kierowcy

# Palette sampled from the reference image / Paleta z obrazu referencyjnego
SKY_TOP = '#440444'
SKY_HORIZON = '#4F0B71'
SUN_BANDS = ['#F09070', '#FC6A92', '#FB49D2', '#F52CDC']  # horizon -> top
NEON_MAGENTA = '#F030F0'
NEON_PINK = '#F03090'
NEON_DEEP = '#D01090'
NEON_CYAN = '#30E0F0'
GROUND = '#1F0526'
ROAD = '#550553'
PALM_FROND = '#7010B0'
PALM_TRUNK = '#5010B0'
CITY = '#160426'
COCKPIT = '#12031A'
HOOD = '#2A0838'
BOARD = '#1A0422'
TEXT = '#FCE6F6'

WELCOME_TEXT = (u'VAPORWAVE DRIVE\n'
                u'Auto jedzie samo. Zbieraj świecące kryształy.\n'
                u'Każdy kryształ przyspiesza auto i podbija combo.\n'
                u'Ominięty kryształ – auto zwalnia, combo spada.\n'
                u'Skręt: strzałki w bok albo chwyć kierownicę (grip).\n'
                u'Hamulec: strzałka w dół / lewy spust (zeruje combo).\n'
                u'Dyskomfort? Hamuj, zamknij oczy lub zdejmij gogle.\n'
                u'ENTER lub A – start')
END_TEXT = (u'Koniec przejażdżki.\n'
            u'Najlepsze combo: x%d\n'
            u'R – od nowa, ESC – wyjście.')

display = start_display()
mode = display[0]
# Desktop: fixed forward view, arrows drive. VR: physical head tracking only.
# Desktop: staly widok do przodu, strzalki sluza do jazdy. VR: tylko sledzenie glowy.

def home():
    # Desktop: restore view. VR: re-align the seat with the head (when parked).
    # Desktop: przywroc widok. VR: dopasuj fotel do glowy (na postoju).
    if mode == 'DESKTOP':
        viz.MainView.setPosition([0, EYE_HEIGHT, 0])
        viz.MainView.setEuler([0, 0, 0])
    elif 'experience' in globals():
        experience.recalibrate()

# ----- YOUR SCENE / TWOJA SCENA -----

def rgb(value):
    value = value.lstrip('#')
    return tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def clamp(value, low, high):
    return max(low, min(high, value))


def ease_out_back(t):
    # Fast start, slight overshoot, settles at 1 / lekkie przestrzelenie.
    t = clamp(t, 0.0, 1.0) - 1.0
    return 1.0 + 2.9 * t * t * t + 1.9 * t * t


def light(color, k):
    # Colour of an additive node: black adds nothing / czern nic nie dodaje.
    return tuple(clamp(c * k, 0.0, 1.0) for c in color)


def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    length = math.sqrt(v_dot(a, a)) or 1.0
    return (a[0] / length, a[1] / length, a[2] / length)


def quat_rotate(q, v):
    # Vizard quaternion [x, y, z, w] (same formula as examples/art_portal).
    u, w = (q[0], q[1], q[2]), q[3]
    a = v_scale(u, 2.0 * v_dot(u, v))
    b = v_scale(v, w * w - v_dot(u, u))
    c = v_scale(v_cross(u, v), 2.0 * w)
    return v_add(v_add(a, b), c)


def wrap_angle(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


def flat(node):
    # Neon look: no lighting, both faces visible / Neony: bez oswietlenia.
    node.disable(viz.LIGHTING)
    node.disable(viz.CULL_FACE)
    return node


def mesh(triangles, color):
    # One colour per node (pattern from Leaves on a Stream).
    viz.startLayer(viz.TRIANGLES)
    for tri in triangles:
        for point in tri:
            viz.vertex(point)
    node = viz.endLayer()
    node.color(color)
    return flat(node)


def glow_mesh(triangles):
    """Additive light (GL_ONE, GL_ONE as in Vizard's pit.py): fades to black.
    Swiatlo addytywne: kolor czarny = niewidoczne, wiec zanika bez alpha."""
    node = mesh(triangles, (0.0, 0.0, 0.0))
    node.enable(viz.BLEND)
    node.blendFunc(viz.GL_ONE, viz.GL_ONE)
    node.disable(viz.DEPTH_WRITE)
    node.drawOrder(100)
    node.visible(False)
    return node


def circle(radius, segments):
    return [(radius * math.cos(2 * math.pi * k / segments),
             radius * math.sin(2 * math.pi * k / segments), 0.0) for k in range(segments + 1)]


def glow_triangles(layers=24, segments=24):
    # Stacked unit discs add up to a soft radial glow, brightest in the middle.
    # Nalozone kola sumuja sie w miekka poswiate (kolor dotyczy jednej warstwy).
    triangles = []
    for i in range(1, layers + 1):
        points = circle((i / float(layers)) ** 1.7, segments)
        triangles.extend([((0.0, 0.0, 0.0), p, q) for p, q in zip(points, points[1:])])
    return triangles


def ring_triangles(widths=(.012, .03, .06, .11), segments=48):
    # Unit ring: thin bright line with a soft edge / cienka linia z poswiata.
    triangles = []
    for w in widths:
        inner, outer = circle(1.0 - w, segments), circle(1.0 + w, segments)
        for k in range(segments):
            a, b, c, d = inner[k], outer[k], outer[k + 1], inner[k + 1]
            triangles.extend([(a, b, c), (a, c, d)])
    return triangles


def spark_triangles():
    # Unit streak along +X, head at 0, two layers: core and glow / smuga iskry.
    triangles = []
    for half, tail in ((.05, -.8), (.13, -1.0)):
        head, back = (half * 1.6, 0.0, 0.0), (tail, 0.0, 0.0)
        up, down = (-.05, half, 0.0), (-.05, -half, 0.0)
        triangles.extend([(head, up, back), (head, back, down)])
    return triangles


def colored_mesh(kind, vertices, width=None):
    # vertices: [(point, colour), ...]; colour per vertex via viz.vertexColor.
    viz.startLayer(kind)
    if width is not None:
        viz.lineWidth(width)
    for point, color in vertices:
        viz.vertexColor(list(color))
        viz.vertex(point)
    return flat(viz.endLayer())


def add_quad(out, corners, colors):
    a, b, c, d = corners
    ca, cb, cc, cd = colors
    out.extend([(a, ca), (b, cb), (c, cc), (a, ca), (c, cc), (d, cd)])


def add_line(out, a, b, ca, cb):
    out.extend([(a, ca), (b, cb)])


def box_triangles(center, size):
    cx, cy, cz = center
    x, y, z = [s * .5 for s in size]
    p = [(cx - x, cy - y, cz - z), (cx + x, cy - y, cz - z),
         (cx + x, cy + y, cz - z), (cx - x, cy + y, cz - z),
         (cx - x, cy - y, cz + z), (cx + x, cy - y, cz + z),
         (cx + x, cy + y, cz + z), (cx - x, cy + y, cz + z)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
             (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)]
    triangles = []
    for a, b, c, d in faces:
        triangles.extend([(p[a], p[b], p[c]), (p[a], p[c], p[d])])
    return triangles


def beam_triangles(p0, p1, thickness):
    # Square prism between two points / Belka miedzy dwoma punktami.
    axis = v_norm(v_sub(p1, p0))
    ref = (0, 1, 0) if abs(axis[1]) < .9 else (1, 0, 0)
    u = v_scale(v_norm(v_cross(axis, ref)), thickness * .5)
    v = v_scale(v_norm(v_cross(axis, u)), thickness * .5)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ring0 = [v_add(v_add(p0, v_scale(u, a)), v_scale(v, b)) for a, b in corners]
    ring1 = [v_add(v_add(p1, v_scale(u, a)), v_scale(v, b)) for a, b in corners]
    triangles = []
    for i in range(4):
        j = (i + 1) % 4
        triangles.append((ring0[i], ring0[j], ring1[j]))
        triangles.append((ring0[i], ring1[j], ring1[i]))
    return triangles


def frame_triangles(half_w, half_h, t, z=0.0):
    # Empty rectangle outline in the XY plane / Pusta rama w plaszczyznie XY.
    bars = [(-half_w, half_h - t, half_w, half_h),
            (-half_w, -half_h, half_w, -half_h + t),
            (-half_w, -half_h, -half_w + t, half_h),
            (half_w - t, -half_h, half_w, half_h)]
    triangles = []
    for x0, y0, x1, y1 in bars:
        a, b, c, d = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
        triangles.extend([(a, b, c), (a, c, d)])
    return triangles


def curvature(s):
    """Road curvature (1/m) at distance s: straight start, then gentle bends.
    Krzywizna drogi: prosty poczatek, potem lagodne luki przedzielone prostymi."""
    if s < CURVE_START:
        return 0.0
    ease = smoothstep((s - CURVE_START) / CURVE_EASE)
    wave = .62 * math.sin(s / CURVE_WAVE) + .38 * math.sin(s / (CURVE_WAVE * .43) + 2.1)
    shaped = math.copysign(max(abs(wave) - .22, 0.0) / .78, wave)
    return CURVE_MAX * ease * shaped


class RoadProfile(object):
    """Centre line of the road relative to the car (car always aligned).

    Out-run-style 'curved world': the road bends ahead of the car and the
    bend flows towards the player; nothing rotates the viewpoint.
    """

    def __init__(self):
        self.back = int(math.ceil((RECYCLE_BEHIND + SLOT_STEP) / PROFILE_STEP))
        self.ahead = int(math.ceil((SLOT_FAR + SLOT_STEP) / PROFILE_STEP))
        size = self.back + self.ahead + 1
        self.x = [0.0] * size
        self.slope = [0.0] * size

    def update(self, s):
        h, b = PROFILE_STEP, self.back
        self.x[b] = self.slope[b] = 0.0
        for j in range(b, b + self.ahead):
            k = curvature(s + (j - b) * h + h * .5)
            self.slope[j + 1] = self.slope[j] + k * h
            self.x[j + 1] = self.x[j] + (self.slope[j] + self.slope[j + 1]) * .5 * h
        for j in range(b, 0, -1):
            k = curvature(s + (j - b) * h - h * .5)
            self.slope[j - 1] = self.slope[j] - k * h
            self.x[j - 1] = self.x[j] - (self.slope[j] + self.slope[j - 1]) * .5 * h

    def at(self, d):
        f = clamp(d / PROFILE_STEP + self.back, 0.0, len(self.x) - 1.0001)
        i = int(f)
        t = f - i
        return (self.x[i] + (self.x[i + 1] - self.x[i]) * t,
                self.slope[i] + (self.slope[i + 1] - self.slope[i]) * t)


class VaporwaveWorld(object):
    """Procedural vaporwave landscape in the car's frame of reference.

    Static (never move): sky, stars, sun, mountains, city, ground, cockpit.
    Flowing towards the player: road slots with grid, palms. Plus the
    steering wheel and the text board. In VR the whole frame is aligned
    once with the seated player's head (calibrate), never during driving.
    """

    def __init__(self, display):
        self.mode = display[0]
        self.head = display[3].getSensor() if display[3] is not None else None
        self.rng = random.Random(SEED)
        self.static_nodes = []
        self.offset, self.yaw0, self.cos0, self.sin0 = (0.0, 0.0, 0.0), 0.0, 1.0, 0.0
        self.calibrated = self.mode != 'VR'
        self.ground = rgb(GROUND)
        self.profile = RoadProfile()
        self.s = 0.0
        self.car_u = 0.0
        self.energy = 0.0
        viz.clip(0.1, 3000)
        viz.clearcolor(*rgb(SKY_TOP))
        self._build_sky()
        self._build_sun()
        self._build_mountains()
        self._build_city()
        self.keep(colored_mesh(viz.TRIANGLES, self._ground_quad()))
        self._build_slots()
        self._build_palms()
        self._build_gates()
        self._build_cockpit()
        self._build_wheel()
        self._build_board()
        self._build_powerups()
        self._build_effects()
        self._build_combo()
        self._build_hands()
        self.reset()

    # ---- frame of reference / uklad odniesienia ----
    def keep(self, node):
        self.static_nodes.append(node)
        return node

    def place(self, node, p, yaw=0.0, pitch=0.0, roll=0.0):
        c, s = self.cos0, self.sin0
        node.setPosition([self.offset[0] + p[0] * c + p[2] * s,
                          self.offset[1] + p[1],
                          self.offset[2] - p[0] * s + p[2] * c])
        node.setEuler([self.yaw0 + yaw, pitch, roll])

    def to_local(self, p):
        q = v_sub(p, self.offset)
        c, s = self.cos0, self.sin0
        return (q[0] * c - q[2] * s, q[1], q[0] * s + q[2] * c)

    def set_frame(self, offset, yaw):
        self.offset, self.yaw0 = tuple(offset), yaw
        self.cos0, self.sin0 = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for node in self.static_nodes:
            node.setPosition(list(self.offset))
            node.setEuler([yaw, 0, 0])
        self.update(0.0, self.s, self.car_u, self.energy)

    def calibrate(self):
        """VR: put the seat where the player sits, facing where they look."""
        if self.mode != 'VR' or self.head is None:
            return False
        try:
            p = list(self.head.getPosition())
            q = list(self.head.getQuat())
        except Exception as exc:
            print('Head pose unavailable / Brak pozycji glowy:', exc)
            return False
        if p[1] < 0.3:
            return False
        forward = quat_rotate(q, (0.0, 0.0, 1.0))
        yaw = math.degrees(math.atan2(forward[0], forward[2]))
        lift = clamp(p[1] - EYE_HEIGHT, -SEAT_ADJUST, SEAT_ADJUST)
        self.set_frame((p[0], lift, p[2]), yaw)
        self.calibrated = True
        print('Seat aligned / Fotel dopasowany: yaw %.0f, lift %.2f' % (yaw, lift))
        return True

    def road_pose(self, d, u=0.0):
        """Car-frame (x, z, yaw) of a point d ahead and u beside the road centre."""
        x, slope = self.profile.at(d)
        a = math.atan(slope)
        return (x + u * math.cos(a) - self.car_u, d - u * math.sin(a), math.degrees(a))

    # ---- far layers (static) / dalekie warstwy (nieruchome) ----
    def _build_sky(self):
        top, horizon = rgb(SKY_TOP), rgb(SKY_HORIZON)
        rings = [(-30.0, horizon), (0.0, horizon), (140.0, mix(horizon, top, .55)),
                 (520.0, top), (900.0, top)]
        segments = 64
        verts = []

        def at(angle, y):
            return (SKY_RADIUS * math.sin(angle), y, SKY_RADIUS * math.cos(angle))

        for i in range(segments):
            a0 = 2 * math.pi * i / segments
            a1 = 2 * math.pi * (i + 1) / segments
            for (y0, c0), (y1, c1) in zip(rings, rings[1:]):
                add_quad(verts, (at(a0, y0), at(a1, y0), at(a1, y1), at(a0, y1)),
                         (c0, c0, c1, c1))
        self.keep(colored_mesh(viz.TRIANGLES, verts))

        # Stars: small static quads, no twinkling / gwiazdy bez migotania.
        rng = self.rng
        star = rgb('#FFD8F4')
        radius = SKY_RADIUS - 5
        verts = []
        for i in range(260):
            angle = rng.uniform(0, 2 * math.pi)
            y = radius * math.tan(math.radians(rng.uniform(9, 62)))
            if y > SKY_RADIUS - 20:
                continue
            size = rng.uniform(1.0, 2.4)
            color = mix(star, top, rng.uniform(0, .5))
            center = (radius * math.sin(angle), y, radius * math.cos(angle))
            side = (math.cos(angle) * size, 0, -math.sin(angle) * size)
            up = (0, size, 0)
            add_quad(verts, (v_sub(v_sub(center, side), up), v_sub(v_add(center, side), up),
                             v_add(v_add(center, side), up), v_add(v_sub(center, side), up)),
                     (color,) * 4)
        self.keep(colored_mesh(viz.TRIANGLES, verts))

    def _build_sun(self):
        bands = [rgb(c) for c in SUN_BANDS]
        horizon = rgb(SKY_HORIZON)

        def sun_color(t):
            # t: 0 at the bottom of the disc, 1 at the top.
            scaled = t * (len(bands) - 1)
            i = min(int(scaled), len(bands) - 2)
            return mix(bands[i], bands[i + 1], scaled - i)

        # Horizontal gaps, wider near the horizon, kept above the city skyline.
        # Poziome przerwy, szersze przy horyzoncie, widoczne nad miastem.
        gaps = [(.15, .032), (.23, .027), (.31, .022), (.39, .017), (.47, .013), (.55, .009)]

        def in_gap(t):
            for center, half in gaps:
                if abs(t - center) < half:
                    return True
            return False

        # Soft halo behind the disc / poswiata za tarcza.
        verts = []
        halo_in = mix(horizon, bands[2], .35)
        segments = 72
        for i in range(segments):
            a0 = 2 * math.pi * i / segments
            a1 = 2 * math.pi * (i + 1) / segments
            r0, r1 = SUN_RADIUS * .98, SUN_RADIUS * 1.4
            z = SUN_Z + 4

            def p(a, r):
                return (r * math.sin(a), SUN_Y + r * math.cos(a), z)

            add_quad(verts, (p(a0, r0), p(a1, r0), p(a1, r1), p(a0, r1)),
                     (halo_in, halo_in, horizon, horizon))
        self.keep(colored_mesh(viz.TRIANGLES, verts))

        # Striped disc built from horizontal slices / tarcza z poziomych pasow.
        verts = []
        slices = 96
        for i in range(slices):
            t0, t1 = i / float(slices), (i + 1) / float(slices)
            if in_gap((t0 + t1) * .5):
                continue
            y0 = -SUN_RADIUS + 2 * SUN_RADIUS * t0
            y1 = -SUN_RADIUS + 2 * SUN_RADIUS * t1
            w0 = math.sqrt(max(SUN_RADIUS ** 2 - y0 ** 2, 0.0))
            w1 = math.sqrt(max(SUN_RADIUS ** 2 - y1 ** 2, 0.0))
            c0, c1 = sun_color(t0), sun_color(t1)
            add_quad(verts, ((-w0, SUN_Y + y0, SUN_Z), (w0, SUN_Y + y0, SUN_Z),
                             (w1, SUN_Y + y1, SUN_Z), (-w1, SUN_Y + y1, SUN_Z)),
                     (c0, c0, c1, c1))
        self.keep(colored_mesh(viz.TRIANGLES, verts))

    def _build_mountains(self):
        # Wireframe silhouettes on both sides of the sun / siatkowe gory.
        rng = self.rng
        horizon = rgb(SKY_HORIZON)
        neon = rgb(NEON_MAGENTA)
        layers = [(500.0, mix(self.ground, horizon, .55), mix(neon, horizon, .55), 90.0),
                  (390.0, mix(self.ground, horizon, .25), mix(neon, horizon, .30), 60.0)]
        for z, fill, line, peak in layers:
            fill_verts, line_verts = [], []
            for side in (-1, 1):
                x = 70.0 + rng.uniform(0, 20)
                points = [(side * x, 0.0)]
                while x < 760:
                    x += rng.uniform(25, 60)
                    height = rng.uniform(.25, 1.0) * peak * min(1.0, (x - 40) / 160.0)
                    points.append((side * x, height))
                points.append((side * (x + 30), 0.0))
                for (x0, y0), (x1, y1) in zip(points, points[1:]):
                    add_quad(fill_verts, ((x0, 0, z), (x1, 0, z), (x1, y1, z), (x0, y0, z)),
                             (fill,) * 4)
                    add_line(line_verts, (x0, y0, z - .5), (x1, y1, z - .5), line, line)
                    add_line(line_verts, (x1, y1, z - .5), (x1, 0, z - .5), line, fill)
            self.keep(colored_mesh(viz.TRIANGLES, fill_verts))
            self.keep(colored_mesh(viz.LINES, line_verts, width=1.5))

    def _build_city(self):
        # Skyline in front of the sun, static lit windows / miasto, okna bez migotania.
        rng = self.rng
        city = rgb(CITY)
        lights = [(rgb(NEON_PINK), .6), (rgb(NEON_CYAN), .25), (rgb('#FFC6A0'), .15)]
        triangles, windows = [], []
        x = -150.0
        while x < 150:
            width = rng.uniform(6, 16)
            depth = rng.uniform(10, 18)
            center_x = x + width * .5
            # Max ~44 m (~6 deg): the sun stripes stay visible above the skyline.
            height = rng.uniform(6, 18) + 26 * math.exp(-(center_x / 70.0) ** 2) * rng.uniform(.3, 1.0)
            center_z = CITY_Z + rng.uniform(0, 40)
            triangles.extend(box_triangles((center_x, height * .5, center_z), (width, height, depth)))
            front = center_z - depth * .5 - .05
            row_y = 3.0
            while row_y < height - 2:
                col_x = x + 1.2
                while col_x < x + width - 1.6:
                    if rng.random() < .28:
                        pick, total = rng.random(), 0.0
                        color = lights[0][0]
                        for candidate, weight in lights:
                            total += weight
                            if pick <= total:
                                color = candidate
                                break
                        color = mix(color, city, rng.uniform(.1, .45))
                        add_quad(windows, ((col_x, row_y, front), (col_x + 1.3, row_y, front),
                                           (col_x + 1.3, row_y + .9, front), (col_x, row_y + .9, front)),
                                 (color,) * 4)
                    col_x += 2.6
                row_y += 3.2
            x += width + rng.uniform(0, 4)
        self.keep(mesh(triangles, city))
        self.keep(colored_mesh(viz.TRIANGLES, windows))

    def _ground_quad(self):
        g, far = self.ground, 880.0
        verts = []
        add_quad(verts, ((-far, 0, -far), (far, 0, -far), (far, 0, far), (-far, 0, far)), (g,) * 4)
        return verts

    # ---- road slots with grid (flowing) / odcinki drogi z siatka (plyna) ----
    def _fade(self, color, d, u=0.0, near=20.0, far=GRID_FAR):
        # Distance fade replaces fog (fog API not verified for 8.3.1).
        distance = math.sqrt(d * d + u * u)
        return mix(color, self.ground, smoothstep((distance - near) / (far - near)))

    def _build_slots(self):
        """Fixed slots along the road; each frame they shift by the distance
        modulo SLOT_STEP and follow the bend, so colours stay baked in."""
        road = rgb(ROAD)
        edge = mix(rgb(NEON_MAGENTA), self.ground, .15)
        dash = mix(rgb(NEON_PINK), self.ground, .2)
        grid = mix(rgb(NEON_MAGENTA), self.ground, .25)
        self.slots = []
        count = int(round((SLOT_FAR - SLOT_NEAR) / SLOT_STEP))
        for i in range(count):
            base = SLOT_NEAR + i * SLOT_STEP
            d = base - SLOT_STEP * .5          # mean distance while shifting
            tris = []
            c = self._fade(road, d, near=60.0, far=SLOT_FAR - 10.0)
            add_quad(tris, ((-ROAD_HALF, .04, -.03), (ROAD_HALF, .04, -.03),
                            (ROAD_HALF, .04, SLOT_STEP + .03), (-ROAD_HALF, .04, SLOT_STEP + .03)),
                     (c,) * 4)
            ce = self._fade(edge, d)
            for side in (-1, 1):
                x0, x1 = side * (ROAD_HALF - .35), side * (ROAD_HALF - .2)
                add_quad(tris, ((x0, .07, 0), (x1, .07, 0), (x1, .07, SLOT_STEP), (x0, .07, SLOT_STEP)),
                         (ce,) * 4)
            cd = self._fade(dash, d)
            for u in (-ROAD_HALF * .5, 0.0, ROAD_HALF * .5):
                add_quad(tris, ((u - .07, .07, 0), (u + .07, .07, 0),
                                (u + .07, .07, DASH_LENGTH), (u - .07, .07, DASH_LENGTH)), (cd,) * 4)
            road_node = colored_mesh(viz.TRIANGLES, tris)
            line_node = None
            if base < GRID_FAR:
                lines = []
                for side in (-1, 1):
                    u = ROAD_HALF + 1.0
                    while u < GRID_HALF:
                        c0 = self._fade(grid, d, u)
                        add_line(lines, (side * u, .05, 0), (side * (u + SLOT_STEP), .05, 0),
                                 c0, self._fade(grid, d, u + SLOT_STEP))
                        add_line(lines, (side * u, .05, 0), (side * u, .05, SLOT_STEP),
                                 c0, self._fade(grid, d + SLOT_STEP, u))
                        u += SLOT_STEP
                line_node = colored_mesh(viz.LINES, lines, width=1.5)
            self.slots.append((base, road_node, line_node))

    def _update_slots(self):
        phase = self.s % SLOT_STEP
        for base, road_node, line_node in self.slots:
            x, z, yaw = self.road_pose(base - phase)
            self.place(road_node, (x, 0, z), yaw)
            if line_node is not None:
                self.place(line_node, (x, 0, z), yaw)

    # ---- palms (object pool) / palmy (pula obiektow) ----
    def _make_palm(self, height, lean):
        rng = self.rng
        trunk, previous = [], None
        steps = 6
        for i in range(steps + 1):
            t = i / float(steps)
            point = (lean * t * t, height * t, 0.0)
            if previous is not None:
                trunk.extend(beam_triangles(previous, point, .42 - .2 * t))
            previous = point
        top = previous
        fronds = []
        count = 8
        for k in range(count):
            angle = 2 * math.pi * k / count + rng.uniform(-.2, .2)
            direction = (math.cos(angle), 0.0, math.sin(angle))
            side = (-math.sin(angle), 0.0, math.cos(angle))
            length = rng.uniform(2.8, 3.6)
            pairs = []
            for i in range(7):
                t = i / 6.0
                center = v_add(top, (direction[0] * length * t,
                                     .9 * t - 2.0 * t * t,
                                     direction[2] * length * t))
                half = .5 * math.sin(math.pi * min(t + .08, 1.0))
                pairs.append((v_sub(center, v_scale(side, half)), v_add(center, v_scale(side, half))))
            for (l0, r0), (l1, r1) in zip(pairs, pairs[1:]):
                fronds.extend([(l0, r0, r1), (l0, r1, l1)])
        return mesh(trunk, rgb(PALM_TRUNK)), mesh(fronds, rgb(PALM_FROND))

    def _build_palms(self):
        rng = self.rng
        self.palm_span = PALMS_PER_SIDE * PALM_SPACING
        self.palm_far = -RECYCLE_BEHIND + self.palm_span
        self.palm_hidden = mix(self.ground, rgb(SKY_HORIZON), .5)
        self.palms = []
        for side in (-1, 1):
            for i in range(PALMS_PER_SIDE):
                offset = PALM_SPACING * (.5 if side > 0 else 0.0)
                start = -RECYCLE_BEHIND + i * PALM_SPACING + offset + rng.uniform(0, 2)
                trunk, fronds = self._make_palm(rng.uniform(7.5, 11.0), side * rng.uniform(.3, 1.2))
                self.palms.append(dict(trunk=trunk, fronds=fronds, start=start, s=start,
                                       u=side * (ROAD_HALF + PALM_GAP + rng.uniform(0, 2.0)),
                                       fade=-1.0))

    def _update_palms(self):
        trunk_color, frond_color = rgb(PALM_TRUNK), rgb(PALM_FROND)
        for palm in self.palms:
            d = palm['s'] - self.s
            while d < -RECYCLE_BEHIND:
                palm['s'] += self.palm_span
                d += self.palm_span
            x, z, yaw = self.road_pose(d, palm['u'])
            self.place(palm['trunk'], (x, 0, z))
            self.place(palm['fronds'], (x, 0, z))
            # New palms emerge from the horizon colour, no pop-in.
            fade = smoothstep((self.palm_far - d) / PALM_FADE)
            if fade != palm['fade']:
                palm['fade'] = fade
                palm['trunk'].color(mix(self.palm_hidden, trunk_color, fade))
                palm['fronds'].color(mix(self.palm_hidden, frond_color, fade))

    # ---- neon gates, glow with the boost / neonowe bramy swieca z doladowaniem ----
    def _build_gates(self):
        half, top = ROAD_HALF + .9, 5.6
        tris = []
        for side in (-1, 1):
            tris.extend(box_triangles((side * half, top * .5, 0.0), (.24, top, .24)))
        tris.extend(box_triangles((0.0, top, 0.0), (2 * half + .24, .24, .24)))
        tris.extend(box_triangles((0.0, top - .55, 0.0), (2 * half - .6, .08, .08)))
        self.gate_dim = mix(self.ground, rgb(NEON_DEEP), .3)
        self.gate_neons = [rgb(NEON_MAGENTA), rgb(NEON_CYAN)]
        self.gate_span = GATE_COUNT * GATE_SPACING
        self.gate_far = -RECYCLE_BEHIND + self.gate_span
        self.gates = []
        for i in range(GATE_COUNT):
            start = 24.0 + i * GATE_SPACING
            self.gates.append(dict(node=mesh(tris, self.gate_dim), start=start, s=start,
                                   neon=self.gate_neons[i % 2], color=None))

    def _update_gates(self):
        for gate in self.gates:
            d = gate['s'] - self.s
            while d < -RECYCLE_BEHIND:
                gate['s'] += self.gate_span
                d += self.gate_span
            x, z, yaw = self.road_pose(d)
            self.place(gate['node'], (x, 0, z), yaw)
            lit = mix(self.gate_dim, gate['neon'], .15 + .85 * self.energy)
            color = mix(self.palm_hidden, lit, smoothstep((self.gate_far - d) / PALM_FADE))
            if color != gate['color']:
                gate['color'] = color
                gate['node'].color(color)

    # ---- cockpit (fixed) / kokpit (nieruchomy) ----
    def _build_cockpit(self):
        dark, hood = rgb(COCKPIT), rgb(HOOD)
        self.trim = trim = mix(rgb(NEON_PINK), dark, .35)
        # Dashboard below the windshield / deska rozdzielcza.
        self.keep(mesh(box_triangles((0, .74, .80), (1.72, .36, .38)), dark))
        self.keep(mesh(beam_triangles((-.8, .925, .615), (.8, .925, .615), .014), trim))
        # Generic hood, no brand features / ogolna maska bez cech marki.
        hood_tris = []
        a, b, c, d = (-.84, .9, .98), (.84, .9, .98), (.72, .80, 2.5), (-.72, .80, 2.5)
        hood_tris.extend([(a, b, c), (a, c, d)])
        for p, q in ((a, d), (b, c), (d, c)):
            hood_tris.extend([(p, q, (q[0], .55, q[2])), (p, (q[0], .55, q[2]), (p[0], .55, p[2]))])
        self.keep(mesh(hood_tris, hood))
        edge = []
        edge.extend(beam_triangles((-.84, .905, .98), (-.72, .805, 2.5), .02))
        edge.extend(beam_triangles((.84, .905, .98), (.72, .805, 2.5), .02))
        self.keep(mesh(edge, trim))
        # Windshield frame, doors, floor, roof, B-pillars (open at the back).
        # Rama szyby, drzwi, podloga, dach, slupki B (tyl otwarty).
        body = []
        body.extend(beam_triangles((-.86, .92, .97), (-.76, 1.62, .30), .07))
        body.extend(beam_triangles((.86, .92, .97), (.76, 1.62, .30), .07))
        body.extend(beam_triangles((-.76, 1.62, .30), (.76, 1.62, .30), .07))
        for side in (-1, 1):
            body.extend(box_triangles((side * .9, .7, .15), (.08, .5, 1.7)))
            body.extend(beam_triangles((side * .9, .95, -.65), (side * .78, 1.62, -.75), .07))
        body.extend(box_triangles((0, .35, .15), (1.8, .04, 1.7)))
        body.extend(box_triangles((0, 1.64, -.25), (1.6, .04, 1.1)))
        self.keep(mesh(body, dark))
        sills = []
        for side in (-1, 1):
            sills.extend(beam_triangles((side * .86, .955, -.7), (side * .86, .955, .98), .014))
        self.keep(mesh(sills, trim))
        # Steering column (fixed) / kolumna kierownicy (nieruchoma).
        column_end = (WHEEL_CENTER[0], WHEEL_CENTER[1] - .07, WHEEL_CENTER[2] + .24)
        self.keep(mesh(beam_triangles(WHEEL_CENTER, column_end, .05), mix(dark, rgb(PALM_TRUNK), .25)))

    def _build_wheel(self):
        # Wheel in its own XY plane, rotated by roll / kierownica obracana roll.
        tris, segments = [], 32
        points = [(WHEEL_RADIUS * math.cos(2 * math.pi * i / segments),
                   WHEEL_RADIUS * math.sin(2 * math.pi * i / segments), 0.0)
                  for i in range(segments + 1)]
        for p, q in zip(points, points[1:]):
            tris.extend(beam_triangles(p, q, .024))
        for angle in (0.0, math.pi, 1.5 * math.pi):
            tris.extend(beam_triangles((0, 0, 0), (WHEEL_RADIUS * math.cos(angle),
                                                   WHEEL_RADIUS * math.sin(angle), 0.0), .02))
        tris.extend(box_triangles((0, 0, 0), (.07, .07, .04)))
        self.wheel = mesh(tris, mix(rgb(COCKPIT), rgb(PALM_TRUNK), .3))
        # Neon mark at the top of the rim shows the wheel's rotation.
        self.wheel_mark = mesh(box_triangles((0, WHEEL_RADIUS, -.012), (.05, .03, .03)), self.trim)

    def place_wheel(self, angle_deg):
        # Clockwise for the driver = turn right = negative roll (left-handed axes).
        for node in (self.wheel, self.wheel_mark):
            self.place(node, WHEEL_CENTER, 0.0, WHEEL_TILT, -angle_deg)

    def wheel_frame(self):
        """Car-frame axes of the wheel plane: right, up (tilted), normal."""
        t = math.radians(WHEEL_TILT)
        return (1.0, 0.0, 0.0), (0.0, math.cos(t), math.sin(t))

    # ---- text board / tablica z tekstem ----
    def _build_board(self):
        board = []
        add_quad(board, ((-1.05, .70, BOARD_Z), (1.05, .70, BOARD_Z),
                         (1.05, 1.28, BOARD_Z), (-1.05, 1.28, BOARD_Z)), (rgb(BOARD),) * 4)
        self.board = colored_mesh(viz.TRIANGLES, board)
        self.board_frame = mesh([tuple((p[0], p[1] + .99, p[2]) for p in tri)
                                 for tri in frame_triangles(1.07, .3, .012, BOARD_Z - .005)],
                                mix(rgb(NEON_DEEP), rgb(BOARD), .3))
        self.text = viz.addText3D('')
        self.text.alignment(viz.ALIGN_CENTER_CENTER)
        self.text.setScale([.048, .048, .048])
        self.text.color(*rgb(TEXT))
        self.text.disable(viz.LIGHTING)
        self.board_text = None
        self.board_level = 1.0
        self.board_target = 1.0
        self.board_enabled = True

    def set_board(self, message, shown, instant=False):
        if message is not None and message != self.board_text:
            self.text.message(message)
            self.board_text = message
        self.board_target = 1.0 if shown else 0.0
        if instant:
            self.board_level = self.board_target

    def toggle_board(self):
        self.board_enabled = not self.board_enabled

    def _update_board(self, dt):
        # Slides behind the hood instead of blinking out / chowa sie za maske.
        if self.board_level < self.board_target:
            self.board_level = min(self.board_target, self.board_level + dt / BOARD_MOVE_SECONDS)
        elif self.board_level > self.board_target:
            self.board_level = max(self.board_target, self.board_level - dt / BOARD_MOVE_SECONDS)
        drop = (1.0 - smoothstep(self.board_level)) * BOARD_DROP
        visible = self.board_enabled and self.board_level > 0.001
        for node in (self.board, self.board_frame, self.text):
            node.visible(visible)
        self.place(self.board, (0, -drop, 0))
        self.place(self.board_frame, (0, -drop, 0))
        self.place(self.text, (0, TEXT_Y - drop, BOARD_Z - .02))

    # ---- power-ups: faceted crystals with a glow / krysztaly z poswiata ----
    def _crystal_facets(self):
        # Alternating light and dark faces glitter while the crystal spins.
        # Na przemian jasne i ciemne scianki migocza przy obrocie.
        r = POWERUP_SIZE
        top, bottom = (0.0, r, 0.0), (0.0, -r, 0.0)
        ring = [(r * .58 * math.cos(k * math.pi / 3), 0.0, r * .58 * math.sin(k * math.pi / 3))
                for k in range(6)]
        facets = ([], [])
        for i in range(6):
            a, b = ring[i], ring[(i + 1) % 6]
            facets[i % 2].append((top, a, b))
            facets[(i + 1) % 2].append((bottom, b, a))
        return facets

    def _build_powerups(self):
        bright, dark = self._crystal_facets()
        halo = [tuple(v_scale(p, POWERUP_SIZE * 1.5) for p in tri)
                for tri in ring_triangles((.02, .05), 32)]
        glow = glow_triangles(16, 20)
        self.crystal_colors = [mix(rgb(NEON_CYAN), (1.0, 1.0, 1.0), .55),
                               mix(rgb(NEON_CYAN), rgb(PALM_TRUNK), .35), rgb(NEON_MAGENTA)]
        self.powerups = []
        for i in range(POWERUP_POOL):
            item = dict(parts=[mesh(bright, rgb(NEON_CYAN)), mesh(dark, rgb(NEON_CYAN)),
                               mesh(halo, rgb(NEON_MAGENTA))],
                        glow=glow_mesh(glow), active=False, s=0.0, u=0.0, fade=-1.0)
            self.show_powerup(item, False)
            self.powerups.append(item)

    def show_powerup(self, item, shown):
        for node in item['parts']:
            node.visible(shown)
        item['glow'].visible(shown)

    def magnet(self, d, offset):
        """0..1: how strongly a crystal within reach leans towards the car.
        Only a visual hint; the pickup test uses the real lane position."""
        reach = smoothstep((PICKUP_RADIUS * 1.2 - abs(offset)) / (PICKUP_RADIUS * .6))
        return reach * smoothstep((MAGNET_RANGE - d) / MAGNET_RANGE)

    def place_powerup(self, item, pose, d, spin, pull=0.0):
        x, z, yaw = pose
        x *= 1.0 - .7 * pull
        y = POWERUP_HEIGHT + .12 * math.sin(math.radians(spin * 2.0)) * (1.0 - pull)
        scale = [1.0 + .3 * pull] * 3
        for node, turn in zip(item['parts'], (spin, spin, 0.0)):
            self.place(node, (x, y, z), yaw + turn)
            node.setScale(scale)
        self.place(item['glow'], (x, y, z + .1), yaw)
        item['glow'].setScale([1.15 + .5 * pull] * 3)
        # Crystals emerge from the horizon colour, no pop-in / bez wyskakiwania.
        fade = smoothstep((POWERUP_SPAWN - d) / POWERUP_FADE)
        item['glow'].color(light(rgb(NEON_CYAN), fade * (.024 + .02 * pull)))
        if fade != item['fade']:
            item['fade'] = fade
            for node, color in zip(item['parts'], self.crystal_colors):
                node.color(mix(self.palm_hidden, color, fade))

    def combo_color(self, combo):
        tiers = [rgb(NEON_CYAN), rgb(NEON_MAGENTA), rgb(NEON_PINK), rgb(SUN_BANDS[0])]
        return tiers[min(len(tiers) - 1, max(combo - 1, 0) // 4)]

    # ---- pickup burst / efekt zebrania ----
    # 0.00 s glow, white-hot crystal, rings, sparks and "x5" at the crystal
    # 0.16 s some sparks turn towards the combo counter
    # 0.50 s they land and the counter jumps again (synced with the sound)
    def _build_effects(self):
        rng = random.Random(SEED + 11)
        bright, dark = self._crystal_facets()
        glow, ring, streak = glow_triangles(), ring_triangles(), spark_triangles()
        self.effects = []
        for i in range(EFFECT_POOL):
            text = viz.addText3D('')
            text.alignment(viz.ALIGN_CENTER_CENTER)
            text.disable(viz.LIGHTING)
            sparks = []
            for k in range(sum(SPARKS_MILESTONE)):
                sparks.append(dict(node=glow_mesh(streak), turn=rng.uniform(-.2, .2),
                                   speed=rng.uniform(4.5, 11.0), life=rng.uniform(.45, .8),
                                   size=rng.uniform(.38, .7), depth=rng.uniform(0.0, .5),
                                   landed=False))
            effect = dict(glow=glow_mesh(glow), ghost=glow_mesh(bright + dark + bright),
                          rings=[glow_mesh(ring) for k in range(3)], sparks=sparks,
                          text=text, age=None, pos=(0.0, 0.0, 0.0), combo=0, turn=0.0,
                          big=False, color=rgb(NEON_CYAN), counts=(0, 0))
            self._hide_effect(effect)
            self.effects.append(effect)
        self.effect_next = 0

    def _hide_effect(self, effect):
        effect['age'] = None
        for node in [effect['glow'], effect['ghost'], effect['text']] + effect['rings']:
            node.visible(False)
        for spark in effect['sparks']:
            spark['node'].visible(False)

    def burst(self, pos, combo):
        effect = self.effects[self.effect_next]
        self.effect_next = (self.effect_next + 1) % EFFECT_POOL
        self._hide_effect(effect)
        big = combo % MILESTONE_EVERY == 0
        counts = SPARKS_MILESTONE if big else (SPARKS_BURST, SPARKS_HOMING)
        effect.update(age=0.0, pos=pos, combo=combo, big=big, counts=counts,
                      color=self.combo_color(combo), turn=combo * 2.4)
        label = u'x%d' % combo
        if big:
            word = MILESTONE_WORDS[min(combo // MILESTONE_EVERY, len(MILESTONE_WORDS)) - 1]
            label = word + u'\n' + label
        effect['text'].message(label)
        for spark in effect['sparks']:
            spark['landed'] = False
        self._update_effects(0.0)

    def _show(self, node, color, k):
        # Additive part: switched off when it adds no light / wylaczana w czerni.
        shown = k > .004
        node.visible(shown)
        if shown:
            node.color(light(color, k))
        return shown

    def _update_effects(self, dt):
        for effect in self.effects:
            if effect['age'] is None:
                continue
            effect['age'] += dt
            age = effect['age']
            if age >= EFFECT_SECONDS:
                self._hide_effect(effect)
                continue
            self._update_flash(effect, age)
            self._update_sparks(effect, age)
            self._update_popup(effect, age)

    def _update_flash(self, effect, age):
        pos, color, size = effect['pos'], effect['color'], 1.25 if effect['big'] else 1.0
        white = (1.0, 1.0, 1.0)
        t = clamp(age / FLASH_SECONDS, 0.0, 1.0)
        if self._show(effect['glow'], mix(white, color, .35 + .65 * t), .085 * (1.0 - t) ** 2):
            self.place(effect['glow'], pos)
            effect['glow'].setScale([FLASH_RADIUS * size * (.55 + .45 * ease_out_back(t))] * 3)
        # The crystal turns white-hot, stretches and is gone / krysztal znika w swietle.
        t = clamp(age / .16, 0.0, 1.0)
        if self._show(effect['ghost'], mix(white, color, .35 + .65 * t), .45 * (1.0 - t)):
            self.place(effect['ghost'], pos, 220.0 * t)
            effect['ghost'].setScale([1.3 * (1.0 - .75 * t), 1.3 * (1.0 + 1.3 * t), 1.3 * (1.0 - .75 * t)])
        tints = (mix(color, white, .35), rgb(NEON_MAGENTA), rgb(NEON_CYAN))
        for i, node in enumerate(effect['rings']):
            t = clamp((age - .06 * i) / RING_SECONDS, 0.0, 1.0)
            used = (i < 2 or effect['big']) and t > 0.0
            if self._show(node, tints[i], (.55, .34, .34)[i] * (1.0 - t) ** 1.6 if used else 0.0):
                self.place(node, pos)
                grow = 1.0 - (1.0 - t) ** 4
                node.setScale([(.3 + (.95, .7, 1.2)[i] * grow) * size] * 3)

    def _update_sparks(self, effect, age):
        bursting, homing = effect['counts']
        x0, y0, z0 = effect['pos']
        white = (1.0, 1.0, 1.0)
        palette = (effect['color'], rgb(NEON_CYAN), rgb(NEON_MAGENTA), rgb(SUN_BANDS[0]))
        total = bursting + homing
        for k, spark in enumerate(effect['sparks']):
            node = spark['node']
            if k >= total:
                node.visible(False)
                continue
            # Golden-angle order spreads both groups evenly around the crystal.
            angle = effect['turn'] + k * 2.39996 + spark['turn']
            dx, dy = math.cos(angle), math.sin(angle)
            drag = math.exp(-7.0 * age)
            reach = spark['speed'] * (1.0 - drag) / 7.0
            x, y, z = x0 + dx * reach, y0 + dy * reach - 1.2 * age * age, z0 + spark['depth'] * (1.0 - drag)
            length, roll = spark['size'] * (.4 + .8 * drag), math.degrees(angle)
            tint = mix(palette[k % 4], white, .45 * drag)
            bright = (1.0 - clamp(age / spark['life'], 0.0, 1.0)) ** 1.2
            if k >= bursting:
                i = k - bursting
                t = (age - HOMING_DELAY - HOMING_STEP * i) / HOMING_SECONDS
                bright = 1.0
                if t >= 1.0:
                    bright = 0.0
                    if not spark['landed']:
                        spark['landed'] = True
                        self.punch_combo(.16)
                elif t > 0.0:
                    # Curve over the hood into the counter / luk nad maska do licznika.
                    e = t * t * (1.6 - .6 * t)
                    cx, cy, cz = COMBO_POS
                    mx, my, mz = x + (cx - x) * .35 + dx * .25, max(y, cy) + .25, z * .62
                    q = 1.0 - e
                    nx = q * q * x + 2 * q * e * mx + e * e * cx
                    ny = q * q * y + 2 * q * e * my + e * e * cy
                    nz = q * q * z + 2 * q * e * mz + e * e * cz
                    tx = q * (mx - x) + e * (cx - mx)
                    ty = q * (my - y) + e * (cy - my)
                    roll = math.degrees(math.atan2(ty, tx))
                    # Same apparent size while it comes closer / stala wielkosc katowa.
                    length = spark['size'] * 1.1 * nz / z0
                    x, y, z = nx, ny, nz
            if self._show(node, tint, bright):
                self.place(node, (x, y, z), 0.0, 0.0, roll)
                node.setScale([length, length * .55, length])

    def _update_popup(self, effect, age):
        t = age / POPUP_SECONDS
        node = effect['text']
        node.visible(t < 1.0)
        if t >= 1.0:
            return
        size = (.4 if effect['big'] else .34) * (.35 + .65 * ease_out_back(age / .2))
        x, y, z = effect['pos']
        self.place(node, (x * .8, y + (1.2 if effect['big'] else 1.05) + .25 * (1.0 - (1.0 - t) ** 3), z + .1))
        node.setScale([size] * 3)
        node.color(*mix((1.0, 1.0, 1.0), effect['color'], .3 * smoothstep(age / .25)))
        node.alpha(1.0 - smoothstep((t - .6) / .4))

    # ---- combo counter on the dashboard / licznik combo na desce ----
    def _build_combo(self):
        self.combo_text = viz.addText3D('')
        self.combo_text.alignment(viz.ALIGN_CENTER_CENTER)
        self.combo_text.disable(viz.LIGHTING)
        self.combo_text.visible(False)
        self.combo_glow = glow_mesh(glow_triangles())
        # Not cut off by the dashboard surface / deska nie ucina poswiaty.
        self.combo_glow.disable(viz.DEPTH_TEST)
        self._clear_combo()

    def _clear_combo(self):
        self.combo_value = 0
        self.combo_shown = 0
        self.combo_fade = 0.0
        self.punch = self.punch_speed = 0.0
        self.combo_light = self.combo_hold = 0.0

    def punch_combo(self, amount):
        # A push on a spring, so quick pushes add up without jitter.
        # Pchniecie sprezyny: szybkie pchniecia sumuja sie bez drgan.
        self.punch_speed += 34.0 * amount

    def set_combo(self, combo):
        if combo > self.combo_value:
            self.punch_combo(COMBO_PUNCH if combo % MILESTONE_EVERY == 0 else COMBO_PUNCH * .7)
            self.combo_hold = COMBO_GLOW_HOLD
        if combo > 0:
            self.combo_text.message(u'COMBO x%d' % combo)
            self.combo_shown = combo
        self.combo_value = combo

    def _update_combo(self, dt):
        goal = 1.0 if self.combo_value > 0 else 0.0
        step = dt / (COMBO_POP_SECONDS if goal > self.combo_fade else COMBO_FADE_SECONDS)
        self.combo_fade += clamp(goal - self.combo_fade, -step, step)
        left = dt
        while left > 0.0:
            h = min(left, .005)
            self.punch_speed -= (480.0 * self.punch + 18.0 * self.punch_speed) * h
            self.punch = clamp(self.punch + self.punch_speed * h, -.4, COMBO_PUNCH)
            left -= h
        # One slow swell per crystal, never a flicker / jedno lagodne rozjasnienie.
        self.combo_hold = max(0.0, self.combo_hold - dt)
        if self.combo_hold > 0.0:
            self.combo_light = min(1.0, self.combo_light + dt / COMBO_GLOW_RISE)
        else:
            self.combo_light = max(0.0, self.combo_light - dt / COMBO_GLOW_FALL)
        glow = smoothstep(self.combo_light)
        visible = self.combo_fade > .01
        self.combo_text.visible(visible)
        if not visible:
            self.combo_glow.visible(False)
            return
        scale = .065 * (1.0 + self.punch)
        color = self.combo_color(self.combo_shown)
        x, y, z = COMBO_POS
        if goal == 0.0:
            # Lost: the counter dims and sinks / utrata: licznik gasnie i opada.
            color = mix(rgb(PALM_TRUNK), color, self.combo_fade)
            y -= .07 * (1.0 - self.combo_fade)
        self.combo_text.setScale([scale] * 3)
        self.combo_text.color(*mix(color, (1.0, 1.0, 1.0), .55 * glow))
        self.combo_text.alpha(self.combo_fade)
        # Turned towards the driver's eyes / zwrocony w strone oczu kierowcy.
        self.place(self.combo_text, (x, y, z), -32.0, 12.0)
        if self._show(self.combo_glow, color, .035 * glow * self.combo_fade):
            self.place(self.combo_glow, (x * 1.04, y, z * 1.04), -32.0, 12.0)
            self.combo_glow.setScale([.3, .13, .3])

    # ---- hand markers in VR / znaczniki dloni w VR ----
    def _build_hands(self):
        self.hand_nodes = []
        for i in range(2):
            node = vizshape.addSphere(radius=0.03)
            node.disable(viz.LIGHTING)
            node.color(rgb(NEON_CYAN))
            node.visible(False)
            self.hand_nodes.append(node)

    def update_hands(self, hands, grabbed):
        for i, node in enumerate(self.hand_nodes):
            hand = hands[i] if i < len(hands) else None
            if hand is None:
                node.visible(False)
                continue
            node.visible(True)
            node.setPosition(list(hand[1]))
            node.color(rgb(NEON_PINK) if grabbed[i] else rgb(NEON_CYAN))

    # ---- state / stan ----
    def reset(self):
        """Exact initial state / dokladny stan poczatkowy."""
        self.s, self.car_u, self.energy = 0.0, 0.0, 0.0
        for palm in self.palms:
            palm['s'] = palm['start']
            palm['fade'] = -1.0
        for gate in self.gates:
            gate['s'] = gate['start']
            gate['color'] = None
        for effect in self.effects:
            self._hide_effect(effect)
        self._clear_combo()
        self.update(0.0, 0.0, 0.0, 0.0)

    def update(self, dt, s, car_u, energy=0.0):
        self.s, self.car_u, self.energy = s, car_u, energy
        self.profile.update(s)
        self._update_slots()
        self._update_palms()
        self._update_gates()
        self._update_effects(dt)
        self._update_combo(dt)
        self._update_board(dt)


class XRControls(object):
    """Analog Quest inputs: triggers, thumbsticks, squeeze and grip poses.
    Analogowe wejscia Quest: spusty, galki, grip i pozycje dloni."""

    NEUTRAL = dict(brake=0.0, stick_x=0.0, hands=[None, None])

    def __init__(self, display):
        self.mode, self.xr, self.client = display[0], display[1], display[2]
        self.warned = False
        self.vibration_warned = False

    def _deadzone(self, value):
        return 0.0 if abs(value) < STICK_DEADZONE else value

    def read(self):
        if self.mode != 'VR':
            return self.NEUTRAL
        xr = self.xr
        try:
            if self.client.getSessionState() != xr.SESSION_STATE_FOCUSED:
                return self.NEUTRAL
            aims = (self.client.getLeftHand(), self.client.getRightHand())
            grips = (self.client.getLeftHandGrip(), self.client.getRightHandGrip())
            triggers, sticks, hands = [], [], []
            for aim, grip in zip(aims, grips):
                if aim is None:
                    triggers.append(0.0)
                    sticks.append((0.0, 0.0))
                    hands.append(None)
                    continue
                triggers.append(float(aim.getInputState(xr.CONTROLLER_TRIGGER_VALUE) or 0.0))
                stick = aim.getInputState(xr.CONTROLLER_THUMBSTICK_VALUE)
                sticks.append((float(stick[0]), float(stick[1])) if stick is not None else (0.0, 0.0))
                squeeze = float(aim.getInputState(xr.CONTROLLER_SQUEEZE_VALUE) or 0.0)
                position = grip.getPosition() if grip is not None else None
                hands.append((squeeze, tuple(position)) if position is not None else None)
        except Exception as exc:
            if not self.warned:
                print('VR inputs unavailable; use keyboard / Wejscia VR niedostepne; klawiatura:', exc)
                self.warned = True
            return self.NEUTRAL
        (lx, ly), (rx, ry) = [(self._deadzone(x), self._deadzone(y)) for x, y in sticks]
        brake = max(triggers[0], -ry, -ly, 0.0)
        return dict(brake=clamp(brake, 0.0, 1.0),
                    stick_x=clamp(rx if rx else lx, -1.0, 1.0), hands=hands)

    def vibrate(self, hands, amplitude, duration):
        """Short haptic tick on the chosen controllers [left, right].
        Krotkie tykniecie wibracji na wybranych kontrolerach."""
        if self.mode != 'VR':
            return
        amplitude = clamp(amplitude, 0.0, 1.0)
        try:
            if hands[0]:
                self.client.setVibrationLeftHand(duration=duration, amplitude=amplitude)
            if hands[1]:
                self.client.setVibrationRightHand(duration=duration, amplitude=amplitude)
        except Exception as exc:
            if not self.vibration_warned:
                print('Vibration unavailable / Wibracja niedostepna:', exc)
                self.vibration_warned = True


class Sounds(object):
    """Own synthesized sounds from assets/audio (tools/make_sounds.py).
    Wlasne syntezowane dzwieki; brak pliku nie przerywa doswiadczenia."""

    def __init__(self):
        self.files = {}
        self.ok = True
        names = (['pickup_%d' % i for i in range(1, SOUND_LEVELS + 1)] +
                 ['milestone_%d' % i for i in range(1, MILESTONE_SOUNDS + 1)] + ['combo_lost'])
        for name in names:
            path = os.path.join(AUDIO_DIR, name + '.wav')
            if not os.path.isfile(path):
                print('Missing sound / Brak dzwieku:', path)
                continue
            self.files[name] = path
            try:
                viz.playSound(path, viz.SOUND_PRELOAD)
            except Exception as exc:
                print('Sound unavailable / Dzwiek niedostepny:', exc)
                self.ok = False
                break

    def play(self, name):
        path = self.files.get(name)
        if path is None or not self.ok:
            return
        try:
            viz.playSound(path)
        except Exception as exc:
            print('Sound error / Blad dzwieku:', exc)
            self.ok = False


def pickup_sound(combo):
    """Rising notes, a chord every n-th combo, then a melody instead of one tone.
    Rosnace dzwieki, akord co n-te combo, potem melodia zamiast jednego tonu."""
    if combo % MILESTONE_EVERY == 0:
        return 'milestone_%d' % min(combo // MILESTONE_EVERY, MILESTONE_SOUNDS)
    level = combo - combo // MILESTONE_EVERY
    if level <= SOUND_LEVELS:
        return 'pickup_%d' % level
    return 'pickup_%d' % SOUND_LOOP[(combo % MILESTONE_EVERY - 1) % len(SOUND_LOOP)]


class PowerUpTrack(object):
    """Power-ups along the road from a fixed seed: the same track for everyone.
    Power-upy wzdluz drogi ze stalego ziarna: ta sama trasa dla kazdego."""

    def __init__(self, world):
        self.world = world
        self.reset()

    def reset(self):
        self.rng = random.Random(SEED + 7)
        self.spawning = False
        self.next_s = 0.0
        self.lane = 1
        self.spin = 0.0
        self.clear()

    def clear(self):
        for item in self.world.powerups:
            item['active'] = False
            self.world.show_powerup(item, False)

    def start(self, s):
        self.spawning = True
        self.next_s = s + POWERUP_FIRST

    def stop(self):
        self.spawning = False

    def _next_lane(self):
        # Mostly neighbour lanes, sometimes a longer reach / zwykle sasiedni pas.
        step = self.rng.choice((-1, -1, 0, 1, 1, 2, -2))
        self.lane = int(clamp(self.lane + step, 0, len(POWERUP_LANES) - 1))
        return POWERUP_LANES[self.lane]

    def update(self, dt, s, car_u):
        """Move crystals, spawn new ones; return [('pickup', pos) | ('miss', None)]."""
        world = self.world
        events = []
        while self.spawning and self.next_s <= s + POWERUP_SPAWN:
            free = next((p for p in world.powerups if not p['active']), None)
            if free is None:
                break
            free.update(active=True, s=self.next_s, u=self._next_lane(), fade=-1.0)
            world.show_powerup(free, True)
            self.next_s += POWERUP_SPACING
        self.spin = (self.spin + 140.0 * dt) % 360.0
        for item in world.powerups:
            if not item['active']:
                continue
            d = item['s'] - s
            pose = world.road_pose(d, item['u'])
            pull = world.magnet(d, car_u - item['u'])
            if d <= PICKUP_AHEAD:
                item['active'] = False
                world.show_powerup(item, False)
                if abs(car_u - item['u']) < PICKUP_RADIUS:
                    events.append(('pickup', (pose[0] * (1.0 - .7 * pull), POWERUP_HEIGHT,
                                              max(pose[1], PICKUP_AHEAD + .4))))
                else:
                    events.append(('miss', None))
                continue
            world.place_powerup(item, pose, d, self.spin, pull)
        return events


class SteeringWheel(object):
    """Wheel turned by keys/stick or grabbed in VR with one or two hands.
    Kierownica: klawisze/galka albo chwyt w VR jedna lub dwiema dlonmi."""

    def __init__(self, world):
        self.world = world
        self.reset()

    def reset(self):
        self.angle = 0.0
        self.grabs = [None, None]
        self.world.place_wheel(0.0)

    def update(self, dt, target, hands):
        right, up = self.world.wheel_frame()
        deltas = []
        for i in range(2):
            hand = hands[i] if i < len(hands) else None
            if hand is None:
                self.grabs[i] = None
                continue
            squeeze, position = hand
            h = v_sub(self.world.to_local(position), WHEEL_CENTER)
            hx, hy = v_dot(h, right), v_dot(h, up)
            radial = math.hypot(hx, hy)
            if self.grabs[i] is None:
                if squeeze > .6 and math.sqrt(v_dot(h, h)) < GRAB_DISTANCE and radial > .04:
                    self.grabs[i] = math.atan2(hy, hx)
            elif squeeze < .35:
                self.grabs[i] = None
            elif radial > .04:
                phi = math.atan2(hy, hx)
                deltas.append(wrap_angle(phi - self.grabs[i]))
                self.grabs[i] = phi
        held = any(g is not None for g in self.grabs)
        if deltas:
            # Hand moving clockwise lowers phi; the wheel turns right.
            self.angle -= math.degrees(sum(deltas) / len(deltas))
        elif not held:
            goal = clamp(target, -1.0, 1.0) * WHEEL_MAX_DEG
            rate = (STEER_RATE if target else STEER_RETURN) * WHEEL_MAX_DEG * dt
            self.angle += clamp(goal - self.angle, -rate, rate)
        self.angle = clamp(self.angle, -WHEEL_MAX_DEG, WHEEL_MAX_DEG)
        self.world.place_wheel(self.angle)
        return self.angle / WHEEL_MAX_DEG, [g is not None for g in self.grabs]


class Experience(object):
    """WELCOME -> RUNNING -> DONE. Arcade drive: power-ups, speed and combo.
    Fazy w RUNNING: tablica (0-8 s), power-upy (od 8 s), wyhamowanie (od 280 s)."""

    def __init__(self, world, controls, track, sounds):
        self.world = world
        self.controls = controls
        self.track = track
        self.sounds = sounds
        self.wheel = SteeringWheel(world)
        self.emit = None        # set to marker() by the BIOPAC footer / ustawia stopka
        self.frames = 0
        self.reset()

    def _marker(self, code, name):
        if self.emit is not None:
            self.emit(code, name)

    def reset(self):
        self.state = 'WELCOME'
        self.elapsed = 0.0
        self.speed = 0.0
        self.s = 0.0
        self.car_u = 0.0
        self.level = 0
        self.combo = 0
        self.best_combo = 0
        self.energy = 0.0
        self.game_on = False
        self.closing = False
        self.braking = False
        self.grabbed = [False, False]
        self.world.reset()
        self.track.reset()
        self.wheel.reset()
        self.world.set_combo(0)
        self.world.set_board(WELCOME_TEXT, True, instant=True)
        self.world.calibrate()

    def recalibrate(self):
        # Re-align only while parked: never move the world under a driving player.
        if self.speed < 0.1:
            self.world.calibrate()

    def begin(self):
        self.state = 'RUNNING'
        self.elapsed = 0.0
        self.world.set_board(WELCOME_TEXT, True)
        self.recalibrate()

    def finish(self):
        if self.state == 'RUNNING':
            self.state = 'DONE'
            self.track.stop()
            self.track.clear()
            self.world.set_combo(0)
            self.world.set_board(END_TEXT % self.best_combo, True)

    def toggle_board(self):
        self.world.toggle_board()

    def _lose_combo(self):
        if self.combo > 0:
            self._marker(22, 'COMBO_LOST')
            self.sounds.play('combo_lost')
        self.combo = 0
        self.world.set_combo(0)

    def _pickup(self, pos):
        self.combo += 1
        self.best_combo = max(self.best_combo, self.combo)
        if not self.closing:
            self.level = min(MAX_LEVEL, self.level + 1)
        self._marker(21, 'POWERUP')
        self.sounds.play(pickup_sound(self.combo))
        hands = self.grabbed if any(self.grabbed) else [True, True]
        self.controls.vibrate(hands, VIBRATION_BASE + VIBRATION_STEP * (min(self.combo, 11) - 1),
                              VIBRATION_SECONDS)
        self.world.burst(pos, self.combo)
        self.world.set_combo(self.combo)

    def _miss(self):
        self.level = max(0, self.level - MISS_LEVEL_DROP)
        self._lose_combo()

    def update(self, dt):
        self.frames += 1
        if not self.world.calibrated and self.frames % 30 == 0:
            self.recalibrate()
        key = viz.key.isDown
        brake = 1.0 if key(viz.KEY_DOWN) else 0.0
        steer_key = float(int(key(viz.KEY_RIGHT)) - int(key(viz.KEY_LEFT)))
        vr = self.controls.read()
        steer, self.grabbed = self.wheel.update(dt, steer_key if steer_key else vr['stick_x'], vr['hands'])
        self.world.update_hands(vr['hands'], self.grabbed)
        target, slow_rate = 0.0, BRAKE
        if self.state == 'RUNNING':
            self.elapsed += dt
            if self.elapsed >= TEXT_SECONDS:
                self.world.set_board(None, False)
            if not self.game_on and self.elapsed >= POWERUPS_FROM:
                self.game_on = True
                self.track.start(self.s)
                self._marker(11, 'GAME_START')
            if not self.closing and self.elapsed >= CLOSING_AT:
                self.closing = True
                self.track.stop()
                self.level = 0
                self._marker(13, 'CLOSING_START')
            target = BASE_SPEED + self.level * BOOST_STEP
            slow_rate = SPEED_DOWN
            brake = max(brake, vr['brake'])
            braking = brake > .05
            if braking:
                # Safety brake: always available, costs the combo / hamulec zeruje combo.
                target *= 1.0 - brake
                slow_rate = max(SPEED_DOWN, BRAKE * brake)
                if not self.braking:
                    self.level = 0
                    self._lose_combo()
            self.braking = braking
        elif self.state == 'DONE':
            slow_rate = END_BRAKE
        if abs(self.car_u) > ROAD_HALF - .6:
            # Smooth slow-down beside the road, no shaking / lagodnie, bez wstrzasow.
            target = min(target, OFFROAD_SPEED)
            slow_rate = max(slow_rate, OFFROAD_DRAG)
        if self.speed < target:
            self.speed = min(target, self.speed + SPEED_UP * dt)
        else:
            self.speed = max(target, self.speed - slow_rate * dt)
        lateral = (self.speed * steer * STEER_LATERAL -
                   self.speed * self.speed * curvature(self.s) * CENTRIFUGAL)
        self.car_u = clamp(self.car_u + lateral * dt, -LATERAL_LIMIT, LATERAL_LIMIT)
        self.s += self.speed * dt
        for event, pos in self.track.update(dt, self.s, self.car_u):
            if event == 'pickup':
                self._pickup(pos)
            else:
                self._miss()
        goal = self.level / float(MAX_LEVEL)
        step = dt / ENERGY_SECONDS
        self.energy += clamp(goal - self.energy, -step, step)
        self.world.update(dt, self.s, self.car_u, self.energy)


world = VaporwaveWorld(display)
controls = XRControls(display)
sounds = Sounds()
track = PowerUpTrack(world)
experience = Experience(world, controls, track, sounds)
home()
# ----------------------------------

# ----- BIOPAC FOOTER / STOPKA BIOPAC -----
# NDT: WorldViz biopacndt. TTL: physical parallel port via vizparallel.
# NDT: zdarzenia sieciowe. TTL: fizyczny port LPT przez vizparallel.
from collections import deque

server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0

def marker_error(exc):
    global marker_failed, ttl_state
    marker_failed = True
    ttl_queue.clear()
    ttl_state = 'IDLE'
    print('MARKER ERROR / BLAD MARKERA:', MARKER_MODE, exc)
    if ttl is not None:
        try:
            ttl.write(0, TTL_PORT)
        except Exception as reset_error:
            print('TTL ZERO FAILED / BLAD ZEROWANIA:', reset_error)

if MARKER_MODE not in ('OFF', 'TTL', 'NDT'):
    raise ValueError('MARKER_MODE must be OFF, TTL or NDT')

try:
    if MARKER_MODE == 'NDT':
        import biopacndt
        server = biopacndt.AcqNdtQuickConnect()
        if server is None:
            raise RuntimeError('No AcqKnowledge server / Brak serwera')
    elif MARKER_MODE == 'TTL':
        if type(TTL_PORT) is not int or TTL_PORT <= 0:
            raise ValueError('Set verified TTL_PORT / Ustaw sprawdzony TTL_PORT')
        if TTL_PULSE_SECONDS <= 0 or TTL_GAP_SECONDS <= 0:
            raise ValueError('TTL times must be positive / Czasy TTL musza byc dodatnie')
        import vizparallel
        ttl = vizparallel
        ttl.write(0, TTL_PORT)
    print('MARKER MODE / TRYB:', MARKER_MODE, '(verify recording / sprawdz zapis)')
except Exception as exc:
    marker_error(exc)

def ttl_tick():
    # Serialize pulses and leave a zero gap / Kolejkuj impulsy i rozdzielaj zerem.
    global ttl_state, ttl_deadline
    if MARKER_MODE != 'TTL' or marker_failed:
        return
    now = time.monotonic()
    try:
        if ttl_state == 'HIGH' and now >= ttl_deadline:
            ttl.write(0, TTL_PORT)
            ttl_state = 'GAP'
            ttl_deadline = time.monotonic() + TTL_GAP_SECONDS
        elif ttl_state == 'GAP' and now >= ttl_deadline:
            ttl_state = 'IDLE'
        if ttl_state == 'IDLE' and ttl_queue:
            code, name = ttl_queue.popleft()
            ttl.write(code, TTL_PORT)
            sent = time.monotonic()
            ttl_state = 'HIGH'
            ttl_deadline = sent + TTL_PULSE_SECONDS
            print('TTL WRITE / ZAPIS', sent, code, name)
    except Exception as exc:
        marker_error(exc)

def marker(code, name):
    if type(code) is not int or not 1 <= code <= 255:
        raise ValueError('Marker code must be 1..255 / Kod musi byc 1..255')
    print('MARKER REQUEST / ZADANIE', time.monotonic(), MARKER_MODE, code, name)
    if MARKER_MODE == 'OFF':
        return
    if marker_failed:
        print('NOT SENT / NIE WYSLANO:', code, name)
        return
    if MARKER_MODE == 'NDT':
        try:
            server.insertGlobalEvent('stimulus', str(code), name)
        except Exception as exc:
            marker_error(exc)
    else:
        ttl_queue.append((code, name))
        if ttl_state == 'IDLE':
            ttl_tick()
        else:
            print('TTL QUEUED / W KOLEJCE:', code, name)

def marker_shutdown():
    if MARKER_MODE == 'TTL' and ttl is not None:
        if ttl_state == 'HIGH' or ttl_queue:
            print('TTL interrupted / Przerwany impuls lub kolejka:', len(ttl_queue))
        ttl_queue.clear()
        try:
            ttl.write(0, TTL_PORT)
        except Exception as exc:
            marker_error(exc)

# Vaporwave Drive game events: 11 GAME_START, 13 CLOSING_START, 21 POWERUP, 22 COMBO_LOST.
# Zdarzenia gry wysylane tym samym marker().
experience.emit = marker

started = None

def start():
    global started
    if not closing and started is None:
        started = time.monotonic()
        marker(1,'START')
        experience.begin()          # Vaporwave Drive

def end():
    global started
    if started is not None:
        started = None
        marker(2,'END')
        experience.finish()         # Vaporwave Drive: smooth stop / lagodne hamowanie

def abort():
    global started
    if started is not None:
        started = None
        marker(4,'ABORT')

def reset():
    if closing:
        return
    abort()
    home()
    marker(5,'RESET')
    experience.reset()              # Vaporwave Drive: initial state / stan poczatkowy

def test_marker():
    if not closing:
        marker(3,'TEST')

def update():
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    buttons.update()
    # Vaporwave Drive: frame step capped like the examples / ograniczony krok klatki.
    experience.update(min(max(viz.getFrameElapsed(), 0.0), .1))
    if started is not None and time.monotonic() - started >= SESSION_SECONDS:
        end()

# Vaporwave Drive: trigger is the throttle, so TEST stays on SPACE only.
# Spust to gaz, wiec TEST zostaje tylko pod SPACJA.
buttons = ControllerButtons(display, [
    ('CONTROLLER_A_BUTTON',start),
    ('CONTROLLER_B_BUTTON',end),
])
vizact.onkeydown(viz.KEY_RETURN,start)
vizact.onkeydown(' ',test_marker)
vizact.onkeydown('e',end)
vizact.onkeydown('r',reset)
vizact.onkeydown(viz.KEY_HOME,home)
# Vaporwave Drive keys / klawisze projektu
vizact.onkeydown('h',experience.toggle_board)
closing = False

def request_exit():
    global closing
    if closing:
        return
    closing = True
    abort()
    # update() drains queued TTL pulses before quit / zakoncz impulsy przed wyjsciem.

def on_exit():
    # Forced close can truncate TTL; always try to reset to zero.
    # Wymuszone zamkniecie moze skrocic impuls; sprobuj wyzerowac.
    if not closing:
        abort()
    marker_shutdown()

vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT,on_exit)
vizact.onupdate(0,update)
print('Vaporwave Drive | ' + mode)
print('ENTER/A: START | LEFT/RIGHT: steer | DOWN: brake | SPACE: TEST | E/B: END | R: RESET | H: board | HOME: view | ESC: exit')
