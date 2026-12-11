# -*- coding: utf-8 -*-
# Copyright (c) 2026 cc222
# SPDX-License-Identifier: GPL-3.0-only
# Project: Rzeka obrazów (River of Paintings)
#
# Na podstawie przykładu „Liście na strumieniu – alfa 0.1”
# (examples/leaves_on_stream, XR Living Lab IP PAN, GPL-3.0).
# Zmodyfikowano 2026-12-10: liście zastąpiono proceduralnymi obrazami
# na tratwach, dodano nieruchomy obraz-kotwicę na brzegu i zmieniono
# ćwiczenie na „Powrót do kotwicy” (katalog CBT/MBCT, nr 5).
"""Rzeka obrazów — wersja robocza 0.1 / WorldViz Vizard 8 / Windows.

Uruchom F5 w Vizardzie. Nie wymaga modeli, tekstur ani bibliotek zewnętrznych.
ENTER: start sesji; SPACJA: „zauważyłem rozproszenie” (kotwica rozbłyska);
P: pauza; R: nowa sesja; H: napisy;
klik w okno + ruch myszą (prawy przycisk/TAB oddaje kursor), strzałki lub WASD: rozglądanie;
HOME: przywróć widok; ESC: wyjście.

Desktop lub OpenXR PC VR wybierany przy starcie.
Quest 3: A start, spust = powrót do kotwicy, B pauza; klawiatura R/ESC.

Wszystkie obrazy są generowane proceduralnie (prostokąty, koła, pasy barwne).
Nie zapisuje danych użytkownika. Prototyp, nie zwalidowana interwencja.
"""
import math
import random
import viz
import vizact
import vizinput


def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
    viz.setMultiSample(4)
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
    viz.MainView.setPosition([0, 1.55, 0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)


class ControllerButtons:
    # Tylko nowe naciśnięcia; ignoruj przytrzymanie po odzyskaniu fokusu.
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


# PARAMETRY: metry, sekundy. Zmiana SEED daje inny układ i inne obrazy.
SEED = 2418
SESSION_SECONDS = 300.0
FLOW_SPEED = 0.30                 # m/s, tempo płynięcia obrazów
FLOATING_PAINTINGS = 9            # ile obrazów płynie jednocześnie
STREAM_WIDTH = 3.8
STREAM_LENGTH = 34.0
EYE_HEIGHT = 1.55
ANCHOR_POSITION = [-2.5, 0, 3.2]  # obraz-kotwica na lewym brzegu
GLOW_SECONDS = 3.0                # jak długo kotwica rozbłyska po SPACJI
MOUSE_SENSITIVITY = 0.15          # stopnie na piksel ruchu myszy

# Ciepła, wyciszona paleta „malarska” (RGB 0–1).
PALETTE = [
    (.85, .42, .30), (.93, .73, .36), (.36, .52, .63), (.22, .33, .45),
    (.62, .70, .48), (.80, .62, .70), (.96, .90, .78), (.17, .17, .20),
]


class HardwareRig(object):
    def __init__(self):
        self.yaw, self.pitch = 0.0, 12.0
        self.mouse_captured = False
        self.display = start_display()
        self.mode = self.display[0]
        self.home()

    def home(self):
        if self.mode == 'DESKTOP':
            self.yaw, self.pitch = 0.0, 12.0
            viz.MainView.setPosition([0, EYE_HEIGHT, 0])
            viz.MainView.setEuler([self.yaw, self.pitch, 0])

    def update(self, dt):
        if self.mode != 'DESKTOP':
            return
        # Klawiatura: strzałki albo WASD.
        right = viz.key.isDown(viz.KEY_RIGHT) or viz.key.isDown('d')
        left = viz.key.isDown(viz.KEY_LEFT) or viz.key.isDown('a')
        down = viz.key.isDown(viz.KEY_DOWN) or viz.key.isDown('s')
        up = viz.key.isDown(viz.KEY_UP) or viz.key.isDown('w')
        self.yaw += 45 * dt * (int(right) - int(left))
        self.pitch += 35 * dt * (int(down) - int(up))
        self.apply()

    # Mysz jak w grach: klik w okno chowa kursor i obraca kamerę,
    # prawy przycisk albo TAB oddaje kursor.
    def capture_mouse(self):
        if self.mode == 'DESKTOP' and not self.mouse_captured:
            self.mouse_captured = True
            viz.mouse.setVisible(viz.OFF)
            viz.mouse.setTrap(viz.ON)

    def release_mouse(self):
        if self.mouse_captured:
            self.mouse_captured = False
            viz.mouse.setTrap(viz.OFF)
            viz.mouse.setVisible(viz.ON)

    def toggle_mouse(self):
        if self.mouse_captured:
            self.release_mouse()
        else:
            self.capture_mouse()

    def on_mouse_move(self, e):
        if self.mode != 'DESKTOP' or not self.mouse_captured:
            return
        self.yaw += e.dx * MOUSE_SENSITIVITY
        self.pitch -= e.dy * MOUSE_SENSITIVITY
        self.apply()

    def apply(self):
        self.yaw = (self.yaw + 180) % 360 - 180
        self.pitch = max(-60, min(70, self.pitch))
        viz.MainView.setEuler([self.yaw, self.pitch, 0])


# ---------- Proste bryły ----------

def mesh(triangles, color):
    viz.startLayer(viz.TRIANGLES)
    for tri in triangles:
        for point in tri:
            viz.vertex(point)
    node = viz.endLayer()
    node.color(color)
    node.disable(viz.LIGHTING)
    node.disable(viz.CULL_FACE)
    return node


def quad(a, b, c, d, color):
    return mesh([(a, b, c), (a, c, d)], color)


def box(position, size, color):
    x, y, z = [s * .5 for s in size]
    p = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
         (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),
             (3,2,6,7),(0,3,7,4),(1,5,6,2)]
    triangles = []
    for a,b,c,d in faces:
        triangles.extend([(p[a],p[b],p[c]), (p[a],p[c],p[d])])
    node = mesh(triangles, color)
    node.setPosition(position)
    return node


def crown(position, radius, height, color):
    triangles = []
    for i in range(9):
        a, b = i * math.tau / 9, (i+1) * math.tau / 9
        triangles.append(((radius*math.cos(a),0,radius*math.sin(a)),
                          (0,height,0),
                          (radius*math.cos(b),0,radius*math.sin(b))))
    node = mesh(triangles, color)
    node.setPosition(position)
    return node


def rect(x0, y0, x1, y1, z, color):
    # Prostokąt w płaszczyźnie obrazu (x–y), z < 0 = bliżej widza.
    return quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z), color)


def disc(cx, cy, r, z, color, segments=20):
    triangles = []
    for i in range(segments):
        a, b = i * math.tau / segments, (i+1) * math.tau / segments
        triangles.append(((cx,cy,z),
                          (cx+r*math.cos(a),cy+r*math.sin(a),z),
                          (cx+r*math.cos(b),cy+r*math.sin(b),z)))
    return mesh(triangles, color)


# ---------- Obrazy proceduralne ----------

def make_painting(rng, width, height, style=None):
    """Zwraca grupę: rama + płótno + kompozycja. Przód obrazu patrzy w -z,
    środek dolnej krawędzi ramy w (0,0,0)."""
    root = viz.addGroup()
    w, h = width * .5, height
    frame = box([0, h*.5, .02], [width+.08, height+.08, .03], (.30,.22,.15))
    frame.setParent(root)
    canvas_color = rng.choice([(.96,.93,.86), (.90,.88,.82), (.20,.22,.26)])
    rect(-w, 0, w, h, 0, canvas_color).setParent(root)
    colors = [c for c in PALETTE if c != canvas_color]
    style = style or rng.choice(['bloki', 'kola', 'pasy'])
    if style == 'pasy':
        # Pola barwne ułożone poziomo.
        bands = rng.randint(2, 4)
        edges = sorted(rng.uniform(.15, .85) for _ in range(bands-1))
        edges = [0.0] + edges + [1.0]
        for i in range(bands):
            m = .06 * width
            rect(-w+m, h*edges[i]+m*.5, w-m, h*edges[i+1]-m*.5,
                 -.004, rng.choice(colors)).setParent(root)
    elif style == 'kola':
        for i in range(rng.randint(3, 6)):
            r = rng.uniform(.08, .26) * min(width, height)
            disc(rng.uniform(-w+r, w-r), rng.uniform(r, h-r), r,
                 -.004 - .002*i, rng.choice(colors)).setParent(root)
    else:
        # Bloki z ciemnymi liniami podziału.
        for i in range(rng.randint(3, 6)):
            x0 = rng.uniform(-w, w*.4); y0 = rng.uniform(0, h*.6)
            x1 = min(w, x0 + rng.uniform(.2, .6)*width)
            y1 = min(h, y0 + rng.uniform(.2, .6)*height)
            rect(x0, y0, x1, y1, -.004 - .002*i, rng.choice(colors)).setParent(root)
        for i in range(2):
            x = rng.uniform(-w*.8, w*.8)
            rect(x-.008, 0, x+.008, h, -.02, (.12,.12,.13)).setParent(root)
    return root


def make_raft(rng, painting):
    """Mała tratwa z obrazem stojącym pionowo."""
    root = viz.addGroup()
    box([0, 0, 0], [.95, .07, .38], (.45,.34,.22)).setParent(root)
    painting.setParent(root)
    painting.setPosition([0, .04, .05])
    return root


class StreamScene(object):
    def __init__(self):
        rng = random.Random(SEED)
        viz.clearcolor(.82,.78,.72)   # ciepłe, „złote” niebo
        box([0,-.31,14], [90,.3,90], (.33,.40,.29))
        w = STREAM_WIDTH * .5
        quad((-w,-.025,-2),(-w,-.025,STREAM_LENGTH),
             (w,-.025,STREAM_LENGTH),(w,-.025,-2),(.27,.44,.50))
        for side in [-1,1]:
            box([side*(w+.22),-.055,15], [.44,.13,34], (.50,.47,.36))
        # Pomost, poziom stóp y=0.
        for i in range(12):
            box([0,-.045,-1.5+i*.23], [2.1,.09,.21],
                (.42+(i%3)*.018,.33+(i%3)*.013,.23))
        for side in [-1,1]:
            for i in range(15):
                x = side*rng.uniform(3.6,14)
                z = rng.uniform(3,34)
                h = rng.uniform(3.4,6.5)
                box([x,h*.32,z], [.23,h*.64,.23], (.32,.29,.22))
                for layer in range(3):
                    crown([x,h*.32+layer*h*.16,z],
                          h*(.29-layer*.055),h*.40,
                          (.24+layer*.03,.36+layer*.04,.27+layer*.015))
        self.ripples = []
        for i in range(42):
            length = rng.uniform(.13,.5)
            node = quad((-.012,0,0),(.012,0,0),(.012,0,length),
                        (-.012,0,length),(.40,.58,.62))
            self.ripples.append((node,rng.uniform(-w+.1,w-.1),
                                 rng.uniform(1.2,STREAM_LENGTH),rng.uniform(0,6)))

        # Płynące obrazy, rozłożone równomiernie wzdłuż nurtu.
        self.rafts = []
        spacing = (STREAM_LENGTH - 2.0) / FLOATING_PAINTINGS
        for i in range(FLOATING_PAINTINGS):
            painting = make_painting(rng, rng.uniform(.55,.75), rng.uniform(.45,.65))
            node = make_raft(rng, painting)
            self.rafts.append(dict(node=node, x=rng.uniform(-1.0,1.0),
                                   z=2.0+i*spacing+rng.uniform(0,spacing*.5),
                                   phase=rng.uniform(0,6.28),
                                   speed=rng.uniform(.85,1.15)))

        # Obraz-kotwica: większy, nieruchomy, na sztaludze przy brzegu.
        self.anchor = viz.addGroup()
        ax, ay, az = ANCHOR_POSITION
        self.anchor.setPosition([ax, ay, az])
        self.anchor.setEuler([math.degrees(math.atan2(ax, az)), 0, 0])
        for x in (-.45, .45):
            leg = box([x, .55, .12], [.05, 1.1, .05], (.36,.26,.17))
            leg.setParent(self.anchor)
        self.glow = box([0, 1.32, .06], [1.38, 1.08, .02], (.35,.33,.28))
        self.glow.setParent(self.anchor)
        anchor_painting = make_painting(random.Random(SEED+1), 1.2, .9, 'kola')
        anchor_painting.setParent(self.anchor)
        anchor_painting.setPosition([0, .87, 0])
        self.glow_level = 0.0

        self.time = 0.0
        self.update(0)

    def pulse_anchor(self):
        self.glow_level = 1.0

    def update(self, dt):
        self.time += dt
        t = self.time
        for node,x,z,phase in self.ripples:
            node.setPosition([x+.025*math.sin(t*.3+phase),-.016,
                              1.2+(z-1.2+t*FLOW_SPEED*.8)%(STREAM_LENGTH-1.2)])
        for v in self.rafts:
            v['z'] += dt*FLOW_SPEED*v['speed']
            if v['z'] > STREAM_LENGTH:
                v['z'] = 1.6
            p = v['phase']
            drift = .12*math.sin(.31*t+p)+.045*math.sin(.73*t+2*p)
            v['node'].setPosition([v['x']+drift,.02+.01*math.sin(t+p),v['z']])
            v['node'].setEuler([8*math.sin(.21*t+p),
                                1.5*math.sin(.8*t+p),2*math.sin(.61*t+p)])
        # Łagodne wygaszanie poświaty kotwicy.
        self.glow_level = max(0.0, self.glow_level - dt/GLOW_SECONDS)
        g = self.glow_level
        self.glow.color(.35+.60*g, .33+.52*g, .28+.30*g)


class Experience(object):
    def __init__(self, scene):
        self.scene = scene
        self.running, self.paused = False, False
        self.elapsed = 0.0
        self.feedback_until = -1.0
        self.show_text = True
        # Tablica z napisami stoi w świecie 3D (działa na monitorze i w VR).
        self.board = box([0,1.33,4.15],[3.45,.90,.045],(.20,.20,.22))
        self.text = viz.addText3D('')
        self.text.alignment(viz.ALIGN_CENTER_CENTER)
        self.text.setPosition([0,1.38,4.10])
        self.text.setScale([.087,.087,.087])
        self.text.color(.96,.93,.84)
        self.text.disable(viz.LIGHTING)
        self.hint = viz.addText3D('ENTER/A: start   SPACJA/spust: wracam do kotwicy\nP/B: pauza   R: reset   H: napisy   ESC: wyjscie')
        self.hint.alignment(viz.ALIGN_CENTER_CENTER)
        self.hint.setPosition([0,1.01,4.10])
        self.hint.setScale([.048,.048,.048])
        self.hint.color(.80,.80,.76)
        self.hint.disable(viz.LIGHTING)
        self.last_message = None
        self.refresh()

    def start(self):
        if not self.running:
            self.running, self.paused = True, False
            self.elapsed = 0.0
            self.refresh()

    def reset(self):
        self.running, self.paused = False, False
        self.elapsed = 0.0
        self.feedback_until = -1.0
        self.refresh()

    def return_to_anchor(self):
        if not self.running or self.paused or self.elapsed >= SESSION_SECONDS:
            return
        self.scene.pulse_anchor()
        self.feedback_until = self.elapsed + 3

    def pause(self):
        if self.running and self.elapsed < SESSION_SECONDS:
            self.paused = not self.paused
            self.refresh()

    def toggle_text(self):
        self.show_text = not self.show_text
        for node in [self.board,self.text,self.hint]:
            node.visible(self.show_text)

    def refresh(self):
        f = self.elapsed / max(1,SESSION_SECONDS)
        if not self.running:
            message = 'Rzeka obrazów\nUsiądź wygodnie. Po lewej stoi obraz-kotwica.\nNaciśnij ENTER lub A, gdy chcesz zacząć.'
        elif self.paused:
            message = 'Pauza\nMożesz przerwać w dowolnym momencie.\nP lub B — wróć do ćwiczenia.'
        elif f >= 1:
            message = 'Na dziś wystarczy.\nZauważ otoczenie i kontakt stóp z podłożem.\nCo zabierzesz z tej chwili do swojego dnia?'
        elif self.elapsed < self.feedback_until:
            message = 'Zauważyłeś, że uwaga odpłynęła — i to wystarczy.\nSpójrz na kotwicę.\nKażdy powrót jest częścią ćwiczenia.'
        elif f < .10:
            message = 'Popatrz na obraz po lewej stronie.\nWybierz jeden jego kolor lub kształt.\nTo będzie Twoja kotwica.'
        elif f < .30:
            message = 'Obrazy na wodzie będą przyciągać uwagę.\nTo naturalne — możesz za nimi popatrzeć.\nGdy zauważysz, że odpłynąłeś, naciśnij SPACJĘ.'
        elif f < .55:
            message = 'Nie musisz utrzymywać uwagi bez przerwy.\nLiczy się zauważenie i łagodny powrót.\nNie oceniaj, jak często to się dzieje.'
        elif f < .80:
            message = 'Możesz oglądać płynące obrazy\nalbo spokojnie zostać przy kotwicy.\nOba wybory są w porządku.'
        elif f < .92:
            message = 'Zauważ, co teraz widzisz w kotwicy.\nMoże jakiś detal, którego wcześniej nie było widać?'
        else:
            message = 'Za chwilę zakończymy.\nZauważ także dźwięki w swoim pokoju.\nKotwicą może być też coś poza VR.'
        if message != self.last_message:
            self.text.message(message)
            self.last_message = message

    def update(self, dt):
        if not self.paused:
            self.scene.update(dt)
            if self.running:
                self.elapsed = min(SESSION_SECONDS,self.elapsed+dt)
        self.refresh()


rig = HardwareRig()
scene = StreamScene()
experience = Experience(scene)
buttons = ControllerButtons(rig.display, [
    ('CONTROLLER_A_BUTTON', experience.start),
    ('CONTROLLER_TRIGGER_BUTTON', experience.return_to_anchor),
    ('CONTROLLER_B_BUTTON', experience.pause),
])

vizact.onkeydown(viz.KEY_RETURN, experience.start)
vizact.onkeydown(' ', experience.return_to_anchor)
vizact.onkeydown('p', experience.pause)
vizact.onkeydown('r', experience.reset)
vizact.onkeydown('h', experience.toggle_text)
vizact.onkeydown(viz.KEY_HOME, rig.home)
vizact.onmousedown(viz.MOUSEBUTTON_LEFT, rig.capture_mouse)
vizact.onmousedown(viz.MOUSEBUTTON_RIGHT, rig.release_mouse)
vizact.onkeydown(viz.KEY_TAB, rig.toggle_mouse)
viz.callback(viz.MOUSE_MOVE_EVENT, rig.on_mouse_move)


def update():
    # Ograniczenie dt zapobiega skokom po zatrzymaniu okna.
    dt = min(max(viz.getFrameElapsed(),0.0),.1)
    rig.update(dt)
    buttons.update()
    experience.update(dt)


vizact.onupdate(0,update)
print('Rzeka obrazów | wersja robocza 0.1 | ' + rig.mode)
print('ENTER start | SPACJA kotwica | P pauza | R reset | H napisy | HOME widok')
