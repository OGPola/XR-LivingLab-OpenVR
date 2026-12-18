# -*- coding: utf-8 -*-
"""XR Living Lab - minimal Vizard 8.3.1 starter / minimalny szablon.
No external assets or BIOPAC required / Bez zewnetrznych zasobow i BIOPAC.
"""
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput
import vizfx
import vizshape
import time

FILE_OPENED_AT = time.monotonic()

MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2 # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05  # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300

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

# Configuration / Konfiguracja
MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2 # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05  # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300

display = start_display()
mode = display[0]
# Desktop: arrows rotate view. VR: physical head tracking, no artificial motion.
# Desktop: strzalki obracaja widok. VR: sledzenie glowy, bez sztucznego ruchu.
yaw = pitch = 0.0

def look():
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(viz.getFrameElapsed(), .1)
    yaw += 55 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT)))
    pitch += 40 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP)))
    pitch = max(-80, min(80, pitch))
    viz.MainView.setEuler([yaw, pitch, 0])

def home():
    global yaw, pitch
    if mode == 'DESKTOP':
        yaw = pitch = 0.0
        viz.MainView.setPosition([0, 1.55, 0])
        viz.MainView.setEuler([0, 0, 0])

# ----- YOUR SCENE / TWOJA SCENA -----
import math
import random
import vizinfo

# Widoczny kursor myszy do obslugi panelu ekranowego w trybie Desktop
viz.mouse.setVisible(viz.ON)

# Ciemna atmosfera hali koncertowej
viz.clearcolor([0.02, 0.02, 0.04])
viz.MainView.getHeadLight().disable()

# Delikatne swiatlo bazowe (zeby po wylaczeniu reflektorow scena nie byla calkiem czarna)
ambient_light = viz.addLight()
ambient_light.position(0, 8, 0, 0)
ambient_light.intensity(0.35)
ambient_light.color([0.6, 0.65, 0.8])

scena = vizfx.addChild('Modele/scena.osgb')
scena.setPosition([0, 0, 0])

singer = viz.addAvatar('vcc_female.cfg')
singer.setPosition([-0.57, 0.87, 6.0])
singer.setEuler([180, 0, 0])
singer.setScale([1.0, 1.0, 1.0])
DANCE_STATE = 5
singer.state(DANCE_STATE)
singer.speed(1.0)

def enable_singer_animation(model, target_name='dance', speed=1.0):
    """Wlacza zapetlona animacje w modelu OSGB (domyslnie szuka 'dance')."""
    if not hasattr(model, 'getAnimationNames'):
        print('Model singer nie udostepnia getAnimationNames() - jesli to avatar .cfg, uzyj viz.addAvatar().')
        return None

    anims = model.getAnimationNames()
    print('Dostepne animacje singer:', anims)

    if not anims:
        print('Uwaga: singer.osgb nie ma wbudowanych animacji (pusta lista getAnimationNames).')
        return None

    target_low = target_name.lower()
    # 1. Dokladna nazwa, 2. zawierajaca 'dance', 3. zawierajaca 'danc' (np. 'dancing')
    chosen = next((a for a in anims if a.lower() == target_low), None)
    if chosen is None:
        chosen = next((a for a in anims if target_low in a.lower()), None)
    if chosen is None and target_low == 'dance':
        chosen = next((a for a in anims if 'danc' in a.lower()), None)

    if chosen is None:
        chosen = anims[0]
        print(f"Nie znaleziono animacji '{target_name}', uruchamiam pierwsza dostepna: '{chosen}'")
    else:
        print(f"Uruchamiam animacje singer: '{chosen}'")

    model.setAnimation(chosen)
    model.setAnimationLoopMode(viz.LOOP)
    model.setAnimationSpeed(speed)
    model.setAnimationState(viz.PLAY)
    return chosen

singer_anim = enable_singer_animation(singer, target_name='dance', speed=1.0)
# --- POMOCNICZE LADOWANIE AUDIO ---
def load_loop_audio(filename, volume=1.0):
    try:
        audio = viz.addAudio(filename)
        audio.loop(viz.ON)
        audio.volume(volume)
        audio.play()
        return audio
    except Exception as exc:
        print(f'Audio info ({filename}): brak pliku w folderze projektu ({exc})')
        return None

# --- BODZIEC 3: MUZYKA KONCERTOWA (REGULACJA GLOSNOSCI) ---
music_volume = 0.7
music_audio = load_loop_audio('maroon5.wav', volume=music_volume)

# --- BODZIEC 1: TLUM LUDZI DOOKOLA UZYTKOWNIKA (RUCH + DZWIEK) ---
crowd_enabled = True
crowd_audio = load_loop_audio('tlum.wav', volume=0.65)
crowd_members = []

# Lista Twoich modeli postaci w folderze projektu
CROWD_MODELS = [
    'Modele/publicznosc.osgb'
]

def load_crowd_person(model_path, rng):
    """Wczytuje wlasny model 3D z animacja lub tworzy zastepcza sylwetke."""
    try:
        person = vizfx.addChild(model_path)
        # Dostosuj skale, jesli modele sa za duze lub za male:
        # person.setScale([1.0, 1.0, 1.0])

        anims = person.getAnimationNames()
        has_anim = bool(anims)
        if has_anim:
            person.setAnimation(anims[0])
            person.setAnimationLoopMode(viz.LOOP)
            # Lekko rozne tempo tanca/ruchu dla kazdej osoby
            person.setAnimationSpeed(rng.uniform(0.85, 1.15))
            person.setAnimationState(viz.PLAY)
        return person, has_anim
    except Exception as exc:
        print(f'Brak modelu {model_path}, uzywam sylwetki zastepczej ({exc})')
        fallback = vizshape.addCylinder(height=1.7, radius=0.22)
        fallback.setPosition([0, 0.85, 0])
        return fallback, False

rng = random.Random(42)

for idx in range(26):
    angle_deg = rng.uniform(-145, 145)
    radius = rng.uniform(1.75, 6.2)
    rad = math.radians(angle_deg)
    px = math.sin(rad) * radius
    pz = math.cos(rad) * radius

    if abs(px) < 0.55 and pz < 2.2:
        px += 0.8 if px >= 0 else -0.8

    chosen_model = CROWD_MODELS[idx % len(CROWD_MODELS)]
    person_node, has_anim = load_crowd_person(chosen_model, rng)
    person_node.setPosition([px, 0, pz])

    # Uwaga: niektore modele z Mixamo/Blendera sa zwrocone tylem (+Z zamiast -Z).
    # Jesli stoja tylem do sceny, dodaj + 180 do look_yaw.
    look_yaw = math.degrees(math.atan2(0.0 - px, 9.0 - pz)) + rng.uniform(-18, 18)
    person_node.setEuler([look_yaw, 0, 0])

    crowd_members.append({
        'node': person_node,
        'has_anim': has_anim,
        'base_pos': [px, 0, pz],
        'base_yaw': look_yaw,
        'phase': rng.uniform(0, math.tau),
        'freq': rng.uniform(1.8, 3.1),
        'jump_amp': rng.uniform(0.03, 0.10),
        'sway_amp': rng.uniform(4.0, 10.0),
    })



# --- BODZIEC 2: MOCNE, NIEPRZEWIDYWALNE SWIATLA SCENOWE ---
lights_enabled = True
stage_fixtures = []
strobe_light = viz.addLight()
strobe_light.position(0, 5.0, 7.2, 1)
strobe_light.color([1.0, 1.0, 1.0])
strobe_light.intensity(0.0)

light_colors = [
    [1.0, 0.08, 0.55],  # Neon magenta
    [0.05, 0.85, 1.0],  # Electric cyan
    [1.0, 0.95, 0.9],   # Oslepiajaca biel
    [0.95, 0.15, 0.1],  # Gleboka czerwien
    [0.55, 0.1, 1.0],   # UV fiolet
    [1.0, 0.65, 0.05],  # Bursztyn
]

for i, lx in enumerate([-3.95, -3.21, 3.17, 3.95]):
    pivot = viz.addGroup()
    pivot.setPosition([lx, 3.83, 4.07])

    # Stozek swiatla wolumetrycznego widoczny w przestrzeni 3D
    beam = vizshape.addCone(height=13.0, radius=1.9, parent=pivot)
    beam.setPosition([0, -6.5, 0])
    beam.alpha(0.24)
    beam.blendFunc(viz.GL_SRC_ALPHA, viz.GL_ONE)
    beam.disable(viz.LIGHTING)

    spot = viz.addLight()
    spot.position(lx, 5.1, 7.3, 1)
    spot.spread(38)
    spot.spotexponent(12)

    col = light_colors[i % len(light_colors)]
    beam.color(col)
    spot.color(col)
    spot.intensity(2.8)

    stage_fixtures.append({
        'pivot': pivot,
        'beam': beam,
        'spot': spot,
        'pos': [lx, 5.1, 7.3],
        'next_change': time.monotonic() + random.uniform(0.05, 0.35),
        'target_pitch': random.uniform(35, 75),
        'target_yaw': random.uniform(-35, 35),
        'curr_pitch': 55.0,
        'curr_yaw': 0.0,
        'active': True
    })

next_strobe_time = time.monotonic() + 0.3
strobe_is_on = False

# --- FUNKCJE PRZELACZAJACE BODZCE ---
def set_crowd_enabled(state, send_marker=True):
    global crowd_enabled
    crowd_enabled = bool(state)
    vis = viz.ON if crowd_enabled else viz.OFF
    for member in crowd_members:
        member['node'].visible(vis)
        if member['has_anim']:
            member['node'].setAnimationState(viz.PLAY if crowd_enabled else viz.PAUSE)
    if crowd_audio:
        if crowd_enabled:
            crowd_audio.play()
        else:
            crowd_audio.pause()
    if send_marker:
        marker(10 if crowd_enabled else 11, 'CROWD_ON' if crowd_enabled else 'CROWD_OFF')


def set_lights_enabled(state, send_marker=True):
    global lights_enabled, strobe_is_on
    lights_enabled = bool(state)
    vis = viz.ON if lights_enabled else viz.OFF
    for fix in stage_fixtures:
        fix['beam'].visible(vis)
        if lights_enabled:
            fix['spot'].enable()
        else:
            fix['spot'].disable()
    if not lights_enabled:
        strobe_is_on = False
        strobe_light.intensity(0.0)
        ambient_light.intensity(0.65)
    else:
        ambient_light.intensity(0.25)
    if send_marker:
        marker(20 if lights_enabled else 21, 'LIGHTS_ON' if lights_enabled else 'LIGHTS_OFF')

def set_music_volume(val, send_marker=True):
    global music_volume
    music_volume = max(0.0, min(1.0, float(val)))
    if music_audio:
        music_audio.volume(music_volume)
    if send_marker:
        marker(30, f'MUSIC_VOL_{int(round(music_volume * 100))}')

# --- PANEL EKRANOWY DLA UZYTKOWNIKA ---
ui_panel = vizinfo.InfoPanel('Bodzce koncertowe', align=viz.ALIGN_LEFT_TOP, icon=False)
cb_crowd = ui_panel.addLabelItem('1. Tlum (ruch + dzwiek)', viz.addCheckbox())
cb_crowd.set(viz.ON)

cb_lights = ui_panel.addLabelItem('2. Swiatla scenowe', viz.addCheckbox())
cb_lights.set(viz.ON)

sl_music = ui_panel.addLabelItem('3. Glosnosc muzyki', viz.addSlider())
sl_music.set(music_volume)

def on_ui_button(obj, state):
    if obj is cb_crowd:
        set_crowd_enabled(state == viz.ON)
    elif obj is cb_lights:
        set_lights_enabled(state == viz.ON)

def on_ui_slider(obj, pos):
    if obj is sl_music:
        set_music_volume(pos)

viz.callback(viz.BUTTON_EVENT, on_ui_button)
viz.callback(viz.SLIDER_EVENT, on_ui_slider)


# Skroty klawiszowe zsynchronizowane z panelem (wygodne tez przy testach)
def toggle_crowd_key():
    new_state = not crowd_enabled
    cb_crowd.set(viz.ON if new_state else viz.OFF)
    set_crowd_enabled(new_state)

def toggle_lights_key():
    new_state = not lights_enabled
    cb_lights.set(viz.ON if new_state else viz.OFF)
    set_lights_enabled(new_state)

def change_volume_key(delta):
    new_vol = max(0.0, min(1.0, music_volume + delta))
    sl_music.set(new_vol)
    set_music_volume(new_vol)

vizact.onkeydown('1', toggle_crowd_key)
vizact.onkeydown('2', toggle_lights_key)
vizact.onkeydown('-', change_volume_key, -0.1)
vizact.onkeydown('=', change_volume_key, 0.1)

# --- OPIS DOSWIADCZENIA I INSTRUKCJA NA POCZATKU ---
INTRO_TITLE = 'Opis doswiadczenia i instrukcja'

INTRO_TEXT_DESKTOP = (
    'OPIS DOSWIADCZENIA:\n'
    'Znajdujesz sie w wirtualnej sali koncertowej.\n'
    'W trakcie sesji pojawia sie bodzce: tlum publicznosci (ruch i dzwiek),\n'
    'dynamiczne swiatla scenowe oraz muzyka koncertowa.\n'
    'Mozesz swobodnie obserwowac scene i regulowac natezenie bodzcow.\n\n'
    'INSTRUKCJA PRZEBYWANIA W PRZESTRZENI:\n'
    '- Rozgladanie sie: klawisze strzalek (HOME resetuje widok).\n'
    '- Panel bodzcow (lewy gorny rog) lub klawisze: 1 = tlum, 2 = swiatla,\n'
    '  - / = = glosnosc muzyki.\n'
    '- W kazdej chwili mozesz zakonczyc sesje (E) lub wyjsc (ESC).\n'
    '- Jesli poczujesz dyskomfort, zmeczenie oczu lub zawroty glowy,\n'
    '  natychmiast przerwij badanie i zglos to prowadzacemu.\n\n'
    'Kliknij przycisk ponizej lub nacisnij ENTER, aby rozpoczac.'
)

INTRO_TEXT_VR = (
    'OPIS DOSWIADCZENIA\n'
    'Znajdujesz sie w wirtualnej sali koncertowej.\n'
    'W trakcie sesji wlacza sie tlum, swiatla scenowe i muzyka.\n\n'
    'INSTRUKCJA PRZEBYWANIA W PRZESTRZENI\n'
    '- Rozgladaj sie naturalnie, poruszajac glowa.\n'
    '- Pozostan w bezpiecznej strefie wyznaczonej przez prowadzacego.\n'
    '- W razie dyskomfortu lub zawrotow glowy zamknij oczy,\n'
    '  unies reke i poinformuj prowadzacego - natychmiast przerwiemy sesje.\n\n'
    'Aby rozpoczac: nacisnij przycisk A na kontrolerze\n'
    '(lub prowadzacy nacisnie ENTER).'
)

intro_visible = True
# Zmien na False, jesli sesja ma startowac bez tlumu i swiatel (do recznego wlaczenia)
START_STIMULI_ON_BEGIN = True

intro_panel = None
btn_start = None
vr_intro_group = None

def place_vr_intro():
    """Ustawia tablice z instrukcja 1.9 m przed aktualnym widokiem w VR."""
    if vr_intro_group is None:
        return
    pos = viz.MainView.getPosition()
    yaw_deg = viz.MainView.getEuler()[0]
    rad = math.radians(yaw_deg)
    dist = 1.9
    vr_intro_group.setPosition([
        pos[0] + math.sin(rad) * dist,
        pos[1],
        pos[2] + math.cos(rad) * dist,
    ])
    vr_intro_group.setEuler([yaw_deg, 0, 0])

def set_intro_visible(visible):
    global intro_visible
    intro_visible = bool(visible)
    vis = viz.ON if intro_visible else viz.OFF

    if intro_panel is not None:
        intro_panel.visible(vis)
    if vr_intro_group is not None:
        vr_intro_group.visible(vis)
        if intro_visible:
            place_vr_intro()

    if mode == 'DESKTOP':
        ui_panel.visible(viz.OFF if intro_visible else viz.ON)
    else:
        ui_panel.visible(viz.OFF)

def pause_stimuli_for_intro():
    """Wycisza bodzce i zostawia spokojne oswietlenie na czas czytania instrukcji."""
    set_crowd_enabled(False, send_marker=False)
    set_lights_enabled(False, send_marker=False)
    if music_audio:
        music_audio.stop()
    cb_crowd.set(viz.OFF)
    cb_lights.set(viz.OFF)

def begin_experience(call_start=True):
    """Zamyka ekran powitalny, uruchamia bodzce i synchronizuje marker START."""
    if not intro_visible:
        return
    set_intro_visible(False)

    if START_STIMULI_ON_BEGIN:
        cb_crowd.set(viz.ON)
        set_crowd_enabled(True, send_marker=False)
        cb_lights.set(viz.ON)
        set_lights_enabled(True, send_marker=False)
        if music_audio:
            music_audio.play()

    if call_start and 'start' in globals() and globals()['started'] is None:
        globals()['start']()

# Budowa ekranu powitalnego zaleznie od trybu
if mode == 'VR':
    vr_intro_group = viz.addGroup()

    vr_bg = vizshape.addQuad(size=[2.25, 1.35], parent=vr_intro_group)
    vr_bg.color([0.04, 0.05, 0.09])
    vr_bg.alpha(0.90)
    vr_bg.disable(viz.LIGHTING)
    vr_bg.disable(viz.CULL_FACE)

    vr_title = viz.addText(INTRO_TITLE.upper(), parent=vr_intro_group)
    vr_title.setPosition([0, 0.50, -0.02])
    vr_title.fontSize(0.062)
    vr_title.color([0.45, 0.85, 1.0])
    vr_title.alignment(viz.ALIGN_CENTER_CENTER)
    vr_title.disable(viz.LIGHTING)

    vr_body = viz.addText(INTRO_TEXT_VR, parent=vr_intro_group)
    vr_body.setPosition([0, -0.06, -0.02])
    vr_body.fontSize(0.045)
    vr_body.color([0.95, 0.96, 0.98])
    vr_body.alignment(viz.ALIGN_CENTER_CENTER)
    vr_body.disable(viz.LIGHTING)

    place_vr_intro()
    # Ponowne ustawienie po chwili, gdy sledzenie OpenXR sie ustabilizuje
    vizact.ontimer2(0.4, 0, place_vr_intro)
else:
    intro_panel = vizinfo.InfoPanel(
        INTRO_TEXT_DESKTOP,
        title=INTRO_TITLE,
        align=viz.ALIGN_CENTER,
        icon=False,
    )
    intro_panel.addSeparator()
    btn_start = intro_panel.addItem(
        viz.addButtonLabel('Rozpocznij doswiadczenie'),
        align=viz.ALIGN_CENTER,
    )
    vizact.onbuttondown(btn_start, begin_experience, True)

# Na starcie wstrzymujemy bodzce i pokazujemy instrukcje
pause_stimuli_for_intro()
set_intro_visible(True)

# Opcjonalnie: klawisz I pozwala ponownie wyswietlic/ukryc instrukcje
vizact.onkeydown('i', lambda: set_intro_visible(not intro_visible))

# --- PANEL STEROWANIA 3D DLA VR (OpenXR) ---
VR_PANEL_W = 1.18
VR_PANEL_H = 0.94
VR_VOL_BAR_W = 0.66
VR_VOL_BAR_X0 = -VR_VOL_BAR_W / 2.0

vr_panel_group = None
vr_panel_pos = [0.0, 1.43, 1.85]
vr_panel_yaw = 0.0
vr_panel_visible = False
vr_panel_shown_once = False
vr_panel_was_intro = True

vr_hovered_id = None
vr_hovered_x = 0.0
vr_ui_cache = None

vr_ray_pivot = None
vr_ray_beam = None
vr_hit_dot = None

vr_btn_nodes = {}      # id -> {'bg': node, 'label': text_node, 'rect': (xmin, xmax, ymin, ymax)}
vr_timer_text = None
vr_vol_label = None
vr_vol_fill = None

vr_opt_toggle_btn = None
vr_opt_toggle_prev = None
vr_opt_toggle_failed = False

def format_mmss(seconds):
    sec_int = max(0, int(math.ceil(seconds)))
    return f'{sec_int // 60:02d}:{sec_int % 60:02d}'

def place_vr_panel(yaw_offset_deg=0.0, dist=1.85, height_offset=-0.12):
    """Ustawia panel VR przed uzytkownikiem (lub z boku sceny dla yaw_offset_deg != 0)."""
    global vr_panel_pos, vr_panel_yaw
    if vr_panel_group is None:
        return
    pos = viz.MainView.getPosition()
    vr_panel_yaw = viz.MainView.getEuler()[0] + yaw_offset_deg
    rad = math.radians(vr_panel_yaw)
    vr_panel_pos = [
        pos[0] + math.sin(rad) * dist,
        pos[1] + height_offset,
        pos[2] + math.cos(rad) * dist,
    ]
    vr_panel_group.setPosition(vr_panel_pos)
    vr_panel_group.setEuler([vr_panel_yaw, 0, 0])

def set_vr_panel_visible(visible, recenter=False):
    global vr_panel_visible
    if mode != 'VR' or vr_panel_group is None:
        return
    vr_panel_visible = bool(visible)
    if vr_panel_visible and recenter:
        place_vr_panel(yaw_offset_deg=0.0, dist=1.85, height_offset=-0.12)
    show = vr_panel_visible and not globals().get('intro_visible', False)
    vr_panel_group.visible(viz.ON if show else viz.OFF)
    if not show:
        if vr_ray_pivot is not None:
            vr_ray_pivot.visible(viz.OFF)
        if vr_hit_dot is not None:
            vr_hit_dot.visible(viz.OFF)

def toggle_vr_panel():
    if mode != 'VR' or globals().get('intro_visible', False):
        return
    set_vr_panel_visible(not vr_panel_visible, recenter=True)

def _add_vr_button(btn_id, cx, cy, w, h, label, font_size=0.036, color=None):
    bg = vizshape.addQuad(size=[w, h], parent=vr_panel_group)
    bg.setPosition([cx, cy, -0.015])
    bg.color(color if color is not None else [0.18, 0.24, 0.36])
    bg.alpha(0.95)
    bg.disable(viz.LIGHTING)
    bg.disable(viz.CULL_FACE)

    txt = viz.addText(label, parent=vr_panel_group)
    txt.setPosition([cx, cy, -0.028])
    txt.fontSize(font_size)
    txt.color([0.96, 0.97, 0.99])
    txt.alignment(viz.ALIGN_CENTER_CENTER)
    txt.disable(viz.LIGHTING)

    vr_btn_nodes[btn_id] = {
        'bg': bg,
        'label': txt,
        'rect': (cx - w / 2.0, cx + w / 2.0, cy - h / 2.0, cy + h / 2.0),
    }

def _get_vr_ray():
    """Zwraca (origin, dir_unit, is_controller_ray) dla prawego kontrolera lub wzroku."""
    xr = display[1]
    if xr is not None:
        try:
            right = xr.getRightHand()
            if right is not None:
                pos = right.getPosition()
                eul = right.getEuler()
                if pos is not None and eul is not None and len(pos) == 3 and len(eul) == 3:
                    ry, rp = math.radians(eul[0]), math.radians(eul[1])
                    d = [math.sin(ry) * math.cos(rp), -math.sin(rp), math.cos(ry) * math.cos(rp)]
                    return pos, d, eul, True
        except Exception:
            pass
    pos = viz.MainView.getPosition()
    eul = viz.MainView.getEuler()
    ry, rp = math.radians(eul[0]), math.radians(eul[1])
    d = [math.sin(ry) * math.cos(rp), -math.sin(rp), math.cos(ry) * math.cos(rp)]
    return pos, d, eul, False

def update_vr_panel_ray():
    global vr_hovered_id, vr_hovered_x
    vr_hovered_id = None
    if mode != 'VR' or vr_panel_group is None:
        return
    show = vr_panel_visible and not globals().get('intro_visible', False) and not globals().get('closing', False)
    if not show:
        if vr_ray_pivot is not None:
            vr_ray_pivot.visible(viz.OFF)
        if vr_hit_dot is not None:
            vr_hit_dot.visible(viz.OFF)
        return

    origin, direction, eul, is_ctrl = _get_vr_ray()
    d_len = math.sqrt(direction[0] ** 2 + direction[1] ** 2 + direction[2] ** 2)
    if d_len < 1e-6:
        return
    dx, dy, dz = direction[0] / d_len, direction[1] / d_len, direction[2] / d_len

    # Przeciecie promienia z plaszczyzna panelu w ukladzie lokalnym
    rad = math.radians(vr_panel_yaw)
    fwd_x, fwd_z = math.sin(rad), math.cos(rad)
    right_x, right_z = math.cos(rad), -math.sin(rad)

    rel_x = origin[0] - vr_panel_pos[0]
    rel_y = origin[1] - vr_panel_pos[1]
    rel_z = origin[2] - vr_panel_pos[2]

    z_loc = rel_x * fwd_x + rel_z * fwd_z
    dir_z = dx * fwd_x + dz * fwd_z

    hit_panel = False
    beam_len = 2.6
    hx = hy = 0.0
    if dir_z > 1e-4:
        t = -z_loc / dir_z
        if 0.05 < t < 6.0:
            x_loc = rel_x * right_x + rel_z * right_z
            hx = x_loc + t * (dx * right_x + dz * right_z)
            hy = rel_y + t * dy
            if (-VR_PANEL_W / 2.0 - 0.05 <= hx <= VR_PANEL_W / 2.0 + 0.05 and
                    -VR_PANEL_H / 2.0 - 0.05 <= hy <= VR_PANEL_H / 2.0 + 0.05):
                hit_panel = True
                beam_len = t
                for btn_id, info in vr_btn_nodes.items():
                    x0, x1, y0, y1 = info['rect']
                    if x0 <= hx <= x1 and y0 <= hy <= y1:
                        vr_hovered_id = btn_id
                        vr_hovered_x = hx
                        break

    # Promien widoczny przy kontrolerze; w trybie wzroku pokazujemy tylko kropke na panelu
    if vr_ray_pivot is not None and vr_ray_beam is not None:
        if is_ctrl:
            vr_ray_pivot.visible(viz.ON)
            vr_ray_pivot.setPosition(origin)
            vr_ray_pivot.setEuler([eul[0], eul[1], 0])
            vr_ray_beam.setScale([1.0, 1.0, beam_len])
            vr_ray_beam.setPosition([0.0, 0.0, beam_len * 0.5])
            vr_ray_beam.color([0.2, 0.95, 1.0] if vr_hovered_id else [0.55, 0.72, 0.9])
        else:
            vr_ray_pivot.visible(viz.OFF)

    if vr_hit_dot is not None:
        if hit_panel:
            vr_hit_dot.visible(viz.ON)
            vr_hit_dot.setPosition([hx, hy, -0.038])
            vr_hit_dot.color([1.0, 0.85, 0.2] if vr_hovered_id else [0.3, 0.9, 1.0])
        else:
            vr_hit_dot.visible(viz.OFF)

def refresh_vr_panel_visuals():
    global vr_ui_cache
    if mode != 'VR' or vr_panel_group is None:
        return
    rem_sec = int(math.ceil(globals()['get_remaining_seconds']())) if 'get_remaining_seconds' in globals() else 0
    vol_pct = int(round(music_volume * 100))
    cache_key = (crowd_enabled, lights_enabled, vol_pct, vr_hovered_id, rem_sec)
    if cache_key == vr_ui_cache:
        return
    vr_ui_cache = cache_key

    if vr_timer_text is not None:
        if 'get_remaining_seconds' in globals():
            vr_timer_text.message(f'Pozostaly czas: {format_mmss(rem_sec)}')
            vr_timer_text.color([1.0, 0.45, 0.35] if rem_sec <= 60 else [0.78, 0.86, 0.95])
        else:
            vr_timer_text.message('Sterowanie srodowiskiem')

    # 1. Tlum
    b_crowd = vr_btn_nodes['crowd']
    b_crowd['label'].message('1. Tlum (ruch + dzwiek): WL.' if crowd_enabled else '1. Tlum (ruch + dzwiek): WYL.')
    if crowd_enabled:
        b_crowd['bg'].color([0.22, 0.66, 0.38] if vr_hovered_id == 'crowd' else [0.14, 0.52, 0.28])
    else:
        b_crowd['bg'].color([0.42, 0.28, 0.32] if vr_hovered_id == 'crowd' else [0.28, 0.20, 0.22])

    # 2. Swiatla
    b_lights = vr_btn_nodes['lights']
    b_lights['label'].message('2. Swiatla scenowe: WL.' if lights_enabled else '2. Swiatla scenowe: WYL.')
    if lights_enabled:
        b_lights['bg'].color([0.22, 0.66, 0.38] if vr_hovered_id == 'lights' else [0.14, 0.52, 0.28])
    else:
        b_lights['bg'].color([0.42, 0.28, 0.32] if vr_hovered_id == 'lights' else [0.28, 0.20, 0.22])

    # 3. Muzyka + pasek glosnosci
    vr_vol_label.message(f'3. Glosnosc muzyki: {vol_pct}%')
    vr_btn_nodes['vol_bar']['bg'].color([0.22, 0.28, 0.42] if vr_hovered_id == 'vol_bar' else [0.12, 0.15, 0.22])
    frac = max(0.0, min(1.0, music_volume))
    if frac > 0.005:
        vr_vol_fill.visible(viz.ON)
        vr_vol_fill.setScale([frac, 1.0, 1.0])
        vr_vol_fill.setPosition([VR_VOL_BAR_X0 + (VR_VOL_BAR_W * frac) * 0.5, -0.155, -0.022])
    else:
        vr_vol_fill.visible(viz.OFF)

    # Pozostale przyciski
    for bid, base_col, hov_col in (
        ('vol_down', [0.18, 0.24, 0.36], [0.28, 0.44, 0.66]),
        ('vol_up',   [0.18, 0.24, 0.36], [0.28, 0.44, 0.66]),
        ('test',     [0.18, 0.24, 0.36], [0.28, 0.44, 0.66]),
        ('hide',     [0.18, 0.24, 0.36], [0.28, 0.44, 0.66]),
        ('end',      [0.50, 0.16, 0.16], [0.72, 0.24, 0.24]),
    ):
        vr_btn_nodes[bid]['bg'].color(hov_col if vr_hovered_id == bid else base_col)

def _poll_optional_vr_panel_button():
    """Bezpiecznie obsluguje opcjonalny przycisk pokazania/ukrycia panelu na prawym kontrolerze."""
    global vr_opt_toggle_prev, vr_opt_toggle_failed
    if mode != 'VR' or vr_opt_toggle_btn is None or vr_opt_toggle_failed:
        return
    xr, client = display[1], display[2]
    try:
        if client.getSessionState() != xr.SESSION_STATE_FOCUSED:
            vr_opt_toggle_prev = None
            return
        right = xr.getRightHand()
        if right is None:
            vr_opt_toggle_prev = None
            return
        pressed = bool(right.getInputState(getattr(xr, vr_opt_toggle_btn)))
    except Exception as exc:
        vr_opt_toggle_failed = True
        print(f'Opcjonalny przycisk panelu ({vr_opt_toggle_btn}) niedostepny - uzyj klawisza P: {exc}')
        return
    prev = vr_opt_toggle_prev
    vr_opt_toggle_prev = pressed
    if prev is not None and pressed and not prev:
        toggle_vr_panel()

def on_vr_trigger():
    """Klikniecie w panel VR lub (poza panelem) standardowy marker TEST."""
    if globals().get('closing', False):
        return
    if mode == 'VR' and vr_panel_visible and not globals().get('intro_visible', False):
        update_vr_panel_ray()
        if vr_hovered_id == 'crowd':
            new_state = not crowd_enabled
            cb_crowd.set(viz.ON if new_state else viz.OFF)
            set_crowd_enabled(new_state)
            return
        elif vr_hovered_id == 'lights':
            new_state = not lights_enabled
            cb_lights.set(viz.ON if new_state else viz.OFF)
            set_lights_enabled(new_state)
            return
        elif vr_hovered_id == 'vol_down':
            new_vol = max(0.0, round((music_volume - 0.1) * 100) / 100.0)
            sl_music.set(new_vol)
            set_music_volume(new_vol)
            return
        elif vr_hovered_id == 'vol_up':
            new_vol = min(1.0, round((music_volume + 0.1) * 100) / 100.0)
            sl_music.set(new_vol)
            set_music_volume(new_vol)
            return
        elif vr_hovered_id == 'vol_bar':
            frac = max(0.0, min(1.0, (vr_hovered_x - VR_VOL_BAR_X0) / VR_VOL_BAR_W))
            new_vol = round(frac * 20.0) / 20.0  # skok co 5%
            sl_music.set(new_vol)
            set_music_volume(new_vol)
            return
        elif vr_hovered_id == 'test':
            if 'test_marker' in globals():
                test_marker()
            return
        elif vr_hovered_id == 'hide':
            set_vr_panel_visible(False)
            return
        elif vr_hovered_id == 'end':
            if 'end' in globals():
                end()
            return
    if 'test_marker' in globals():
        test_marker()

def update_vr_panel():
    global vr_panel_was_intro, vr_panel_shown_once
    if mode != 'VR' or vr_panel_group is None:
        return
    if globals().get('closing', False):
        vr_panel_group.visible(viz.OFF)
        if vr_ray_pivot is not None:
            vr_ray_pivot.visible(viz.OFF)
        if vr_hit_dot is not None:
            vr_hit_dot.visible(viz.OFF)
        return

    is_intro = globals().get('intro_visible', False)
    if is_intro:
        vr_panel_group.visible(viz.OFF)
        if vr_ray_pivot is not None:
            vr_ray_pivot.visible(viz.OFF)
        if vr_hit_dot is not None:
            vr_hit_dot.visible(viz.OFF)
        vr_panel_was_intro = True
        return

    # Po zamknieciu instrukcji pokaz panel z prawej strony, zeby nie zaslanial sceny
    if vr_panel_was_intro:
        vr_panel_was_intro = False
        if not vr_panel_shown_once:
            vr_panel_shown_once = True
            place_vr_panel(yaw_offset_deg=32.0, dist=1.85, height_offset=-0.12)
            set_vr_panel_visible(True)
        else:
            vr_panel_group.visible(viz.ON if vr_panel_visible else viz.OFF)

    _poll_optional_vr_panel_button()
    update_vr_panel_ray()
    refresh_vr_panel_visuals()

# Budowa panelu 3D wylacznie w trybie VR
if mode == 'VR':
    vr_panel_group = viz.addGroup()
    vr_panel_group.visible(viz.OFF)

    vr_panel_bg = vizshape.addQuad(size=[VR_PANEL_W, VR_PANEL_H], parent=vr_panel_group)
    vr_panel_bg.color([0.04, 0.05, 0.09])
    vr_panel_bg.alpha(0.90)
    vr_panel_bg.disable(viz.LIGHTING)
    vr_panel_bg.disable(viz.CULL_FACE)

    vr_panel_title = viz.addText('PANEL STEROWANIA VR', parent=vr_panel_group)
    vr_panel_title.setPosition([0, 0.39, -0.025])
    vr_panel_title.fontSize(0.050)
    vr_panel_title.color([0.45, 0.85, 1.0])
    vr_panel_title.alignment(viz.ALIGN_CENTER_CENTER)
    vr_panel_title.disable(viz.LIGHTING)

    vr_timer_text = viz.addText('Pozostaly czas: 05:00', parent=vr_panel_group)
    vr_timer_text.setPosition([0, 0.325, -0.025])
    vr_timer_text.fontSize(0.033)
    vr_timer_text.color([0.78, 0.86, 0.95])
    vr_timer_text.alignment(viz.ALIGN_CENTER_CENTER)
    vr_timer_text.disable(viz.LIGHTING)

    _add_vr_button('crowd',  0.0, 0.205, 1.04, 0.13, '1. Tlum (ruch + dzwiek): WL.', font_size=0.041)
    _add_vr_button('lights', 0.0, 0.050, 1.04, 0.13, '2. Swiatla scenowe: WL.', font_size=0.041)

    vr_vol_label = viz.addText('3. Glosnosc muzyki: 70%', parent=vr_panel_group)
    vr_vol_label.setPosition([0, -0.06, -0.025])
    vr_vol_label.fontSize(0.038)
    vr_vol_label.color([0.94, 0.95, 0.98])
    vr_vol_label.alignment(viz.ALIGN_CENTER_CENTER)
    vr_vol_label.disable(viz.LIGHTING)

    _add_vr_button('vol_down', -0.44, -0.155, 0.16, 0.11, '-', font_size=0.058)
    _add_vr_button('vol_up',    0.44, -0.155, 0.16, 0.11, '+', font_size=0.058)

    # Klikalny pasek glosnosci
    vol_track = vizshape.addQuad(size=[VR_VOL_BAR_W, 0.08], parent=vr_panel_group)
    vol_track.setPosition([0.0, -0.155, -0.015])
    vol_track.color([0.12, 0.15, 0.22])
    vol_track.alpha(0.95)
    vol_track.disable(viz.LIGHTING)
    vol_track.disable(viz.CULL_FACE)
    vr_btn_nodes['vol_bar'] = {
        'bg': vol_track,
        'label': None,
        'rect': (VR_VOL_BAR_X0, VR_VOL_BAR_X0 + VR_VOL_BAR_W, -0.21, -0.10),
    }

    vr_vol_fill = vizshape.addQuad(size=[VR_VOL_BAR_W, 0.08], parent=vr_panel_group)
    vr_vol_fill.setPosition([0.0, -0.155, -0.022])
    vr_vol_fill.color([0.25, 0.78, 1.0])
    vr_vol_fill.disable(viz.LIGHTING)
    vr_vol_fill.disable(viz.CULL_FACE)

    _add_vr_button('test', -0.36, -0.325, 0.32, 0.11, 'TEST (marker)', font_size=0.031)
    _add_vr_button('hide',  0.00, -0.325, 0.32, 0.11, 'Ukryj panel', font_size=0.031)
    _add_vr_button('end',   0.36, -0.325, 0.32, 0.11, 'Koniec sesji', font_size=0.031, color=[0.50, 0.16, 0.16])

    vr_hint = viz.addText('Celuj kontrolerem + TRIGGER | P: pokaz/ukryj panel', parent=vr_panel_group)
    vr_hint.setPosition([0, -0.425, -0.025])
    vr_hint.fontSize(0.024)
    vr_hint.color([0.65, 0.72, 0.82])
    vr_hint.alignment(viz.ALIGN_CENTER_CENTER)
    vr_hint.disable(viz.LIGHTING)

    # Promien laserowy i kropka trafienia
    vr_ray_pivot = viz.addGroup()
    vr_ray_pivot.visible(viz.OFF)
    vr_ray_beam = vizshape.addBox(size=[0.006, 0.006, 1.0], parent=vr_ray_pivot)
    vr_ray_beam.color([0.55, 0.72, 0.9])
    vr_ray_beam.alpha(0.75)
    vr_ray_beam.disable(viz.LIGHTING)

    vr_hit_dot = vizshape.addSphere(radius=0.016, parent=vr_panel_group)
    vr_hit_dot.color([0.3, 0.9, 1.0])
    vr_hit_dot.disable(viz.LIGHTING)
    vr_hit_dot.visible(viz.OFF)

    # Wykrycie dostepnych stalych OpenXR w zainstalowanym Vizardzie 8.3.1
    _xr = display[1]
    if _xr is not None:
        print('Dostepne stale CONTROLLER_* w openxr:', [n for n in dir(_xr) if 'CONTROLLER' in n])
        for _cand in ('CONTROLLER_GRIP_BUTTON', 'CONTROLLER_SQUEEZE_BUTTON',
                      'CONTROLLER_MENU_BUTTON', 'CONTROLLER_THUMBSTICK_BUTTON'):
            if hasattr(_xr, _cand):
                vr_opt_toggle_btn = _cand
                print('Opcjonalny przycisk pokazywania panelu VR:', _cand)
                break

    refresh_vr_panel_visuals()

# Skrot dla prowadzacego: pokazuje/ukrywa i przywoluje panel przed twarza uczestnika
vizact.onkeydown('p', toggle_vr_panel)


# --- PETLA ANIMACJI TLUMU I NIEREGULARNYCH SWIATEL ---
def update_concert():
    global next_strobe_time, strobe_is_on
    if intro_visible and globals().get('started') is not None:
        begin_experience(call_start=False)
    update_vr_panel()

    now = time.monotonic()
    dt = min(viz.getFrameElapsed(), 0.1)

    # 1. Ruch tlumu (bujanie na boki, skakanie, ruch ramion)
    if crowd_enabled:
        for m in crowd_members:
            t = now * m['freq'] + m['phase']
            sway = math.sin(t * 0.5) * m['sway_amp']
            m['node'].setEuler([m['base_yaw'] + sway, 0, 0])

            # Jesli model nie ma wbudowanej animacji, dodaj delikatne podskakiwanie
            if not m['has_anim']:
                bounce = abs(math.sin(t)) * m['jump_amp']
                bx, by, bz = m['base_pos']
                m['node'].setPosition([bx, by + bounce, bz])

    # 2. Nieprzewidywalne, nieregularne swiatla scenowe i blyski stroboskopu
    if lights_enabled:
        if now >= next_strobe_time:
            strobe_is_on = not strobe_is_on
            if strobe_is_on:
                strobe_light.intensity(random.uniform(2.5, 5.0))
                strobe_light.color(random.choice([[1, 1, 1], [0.8, 0.9, 1.0], [1.0, 0.85, 0.95]]))
                # Krotki, ostry blysk (30-90 ms)
                next_strobe_time = now + random.uniform(0.03, 0.09)
            else:
                strobe_light.intensity(0.0)
                # Nieregularna przerwa do kolejnego blysku (0.12 - 1.4 s)
                next_strobe_time = now + random.uniform(0.12, 1.4)

        for fix in stage_fixtures:
            if now >= fix['next_change']:
                fix['next_change'] = now + random.uniform(0.07, 0.55)
                fix['active'] = (random.random() > 0.22)  # Czasem nagly blackout pojedynczej lampy
                fix['target_pitch'] = random.uniform(28, 82)
                fix['target_yaw'] = random.uniform(-45, 45)

                if fix['active']:
                    col = random.choice(light_colors)
                    fix['beam'].color(col)
                    fix['beam'].visible(viz.ON)
                    fix['spot'].color(col)
                    fix['spot'].intensity(random.uniform(1.8, 4.2))
                else:
                    fix['beam'].visible(viz.OFF)
                    fix['spot'].intensity(0.0)

            # Szybkie, skokowe podazanie reflektora za nowym celem
            lerp = min(1.0, dt * 14.0)
            fix['curr_pitch'] += (fix['target_pitch'] - fix['curr_pitch']) * lerp
            fix['curr_yaw'] += (fix['target_yaw'] - fix['curr_yaw']) * lerp
            fix['pivot'].setEuler([fix['curr_yaw'], fix['curr_pitch'], 0])

            # Synchronizacja kierunku swiatla z wiazka wolumetryczna
            rad_y = math.radians(fix['curr_yaw'])
            rad_p = math.radians(fix['curr_pitch'])
            dx = -math.sin(rad_y) * math.sin(rad_p)
            dy = -math.cos(rad_p)
            dz = -math.cos(rad_y) * math.sin(rad_p)
            fix['spot'].direction(dx, dy, dz)

vizact.onupdate(0, update_concert)
print('PANEL / KLAWISZE: 1 = Tlum | 2 = Swiatla | -/= = Glosnosc muzyki')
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

started = None

def start():
    global started
    if not closing and started is None:
        started = time.monotonic()
        marker(1,'START')

def end():
    global started
    if started is not None:
        started = None
        marker(2,'END')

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

def test_marker():
    if not closing:
        marker(3,'TEST')

last_warned_mark = None

def get_remaining_seconds():
    return max(0.0, SESSION_SECONDS - (time.monotonic() - FILE_OPENED_AT))

def trigger_timeout():
    global closing
    if closing:
        return
    print('Limit 5 minut od otwarcia pliku - koncze doswiadczenie.')
    end()  # wysle marker 2 (END), tylko jesli sesja byla juz uruchomiona
    if 'intro_visible' in globals() and globals()['intro_visible']:
        set_intro_visible(False)
    if 'music_audio' in globals() and music_audio:
        music_audio.stop()
    if 'crowd_audio' in globals() and crowd_audio:
        crowd_audio.stop()
    closing = True

def update():
    global last_warned_mark
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    look()
    buttons.update()

    remaining = get_remaining_seconds()
    for threshold in (60, 10):
        if remaining <= threshold and (last_warned_mark is None or threshold < last_warned_mark):
            last_warned_mark = threshold
            print(f'Pozostalo {threshold} s do konca limitu 5 minut.')

    if remaining <= 0.0:
        trigger_timeout()


buttons = ControllerButtons(display, [
    ('CONTROLLER_A_BUTTON', start),
    ('CONTROLLER_TRIGGER_BUTTON', on_vr_trigger),
    ('CONTROLLER_B_BUTTON', end),
])

vizact.onkeydown(viz.KEY_RETURN,start)
vizact.onkeydown(' ',test_marker)
vizact.onkeydown('e',end)
vizact.onkeydown('r',reset)
vizact.onkeydown(viz.KEY_HOME,home)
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
print('ENTER/A: START | SPACE/trigger: TEST | E/B: END | R: RESET | HOME: view | ESC: exit')
