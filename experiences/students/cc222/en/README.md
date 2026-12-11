[Polish version](../pl/INSTRUKCJA.md)

# River of Paintings

## Authorship and citation
- Authors: cc222
- Year: 2026
- Project title: River of Paintings (Rzeka obrazów)
- Original project URL: https://github.com/cc222/XR-LivingLab-OpenVR/tree/feature/newExperimetS35865/experiences/students/cc222
- Code license: GPL-3.0
- Preferred citation: cc222 (2026). *River of Paintings* [VR experience, working version 0.1]. XR Living Lab, IP PAN. URL.
- Own contribution and prior work: the code is based on the example ["Leaves on a Stream" – alpha 0.1](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream) (XR Living Lab IP PAN, GPL-3.0). Own contribution: procedural paintings on rafts instead of leaves, a static anchor painting on an easel, the "return to the anchor" mechanic, new prompts, colour palette and concept.

Authors retain copyright to their own contribution. See the [collaboration and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Concept
The participant stands on a jetty over a calm stream. Small abstract paintings on rafts slowly drift away with the current. On the left bank stands one larger, static painting on an easel: the **anchor**. The drifting paintings attract attention the way thoughts and stimuli do in daily life. The exercise is to notice that attention has drifted and gently return to the anchor.

Environment: "River as a moving gallery" (environment ideas, beyond realism, no. 7).
Exercise: "Return to the anchor" (CBT and MBCT exercise catalogue, no. 5).

## Psychological goal and mechanism
- **Goal:** practising gentle attention regulation and reducing self-criticism when distracted.
- **Mechanism:** MBCT-inspired mindfulness. The participant notices the moment of distraction (metacognitive awareness) and deliberately returns to a chosen visual anchor. Each return counts as success, not failure. Viewing time and the number of distractions are not evaluated.
- No breath focus and no disclosure of personal content is required.

## Scientific sources
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression*, 2nd ed. Guilford Press.
- CBT and MBCT exercise catalogue, XR Living Lab IP PAN (exercise no. 5).

## Artistic element and its function
- The **anchor painting** is a stable point of attention. The participant picks one colour or shape in it and returns to it. Art is the material of the exercise, not just a backdrop.
- The **drifting paintings** are a metaphor for distractions (thoughts, stimuli). They are interesting, so they naturally draw the gaze, but they drift away on their own, without the participant's effort.
- All paintings are abstract compositions generated in code (blocks, circles, colour fields), so no external files are needed.

## Procedure and duration
The current version (sessions 1–2) contains a working scene and a draft 5-minute timer with prompts:
1. Start screen, ENTER.
2. Choosing a colour or shape in the anchor.
3. Free viewing. Pressing SPACE after noticing distraction makes the anchor glow gently and shows a supportive prompt.
4. Closing and a reflective question.

The full sequence will be prepared in session 3.

## Desktop and VR controls
| Desktop | Quest controller | Action |
|---|---|---|
| ENTER | A | Start |
| SPACE | Right trigger | "I noticed distraction": return to the anchor |
| P | B | Pause and resume |
| R | — | Reset session |
| H | — | Toggle text |
| Click the window, then move the mouse (right button or TAB releases the cursor); arrows or WASD; HOME | Head tracking | Look around, reset view |
| ESC | — | Exit |

## Installation, Vizard version and dependencies
Vizard 8.3.1, Windows. Open `main.py`, press F5 and choose Desktop or VR (OpenXR). No external models, textures or libraries.

## EDA and HRV hypothesis
Draft: during the exercise we expect stable or decreasing EDA and increased HRV compared with the start phase. To be verified in later sessions.

## Tests and hardware
- Desktop: NOT TESTED
- VR: NOT TESTED
- BIOPAC: NOT TESTED

## Safety and limitations
- No forced camera motion: the participant stays still and only the paintings move.
- Pause and exit available at any time.
- No sudden stimuli and no sound. No participant data is stored.
- Working version: prompts and timings need refinement, and it has not yet been run in Vizard.

## Assets and authorship
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for the source code, subject to compatibility with the runtime license.

Research prototype, not a validated clinical intervention.
