# Marmaduke Showcase — Testing & Audio Notes

## Source Recording
- **Presentation Recording:** Recorded demo of what would have been the live final presentation for **ITAI 2374** (Group 1: Anikka Williams, Nohemi Aguilar, Maria Jose).
- **Media Storage:** Large video and audio files (`Marmaduke_Final_Demo_MAX.mp4`, `.wav`, `.mp4`) are excluded from the repository via `.gitignore`.

## Observed Hardware & Runtime Behavior
- **Rear Leg Safeguard:** Affected rear leg servo was disconnected for stability, restricting motion to safe upper-body, head, and tail actions (`ALLOWED_ACTIONS`) while blocking leg actions (`BLOCKED_ACTIONS`).
- **Sensor & Input Handling:** Configured with ultrasonic proximity awareness (`< 20 cm` threshold), touch/vision support, and `KEYBOARD_ENABLE = True` so typed or dictated cues (`space`, `diagnostics`, `ball`, `finale`) and `quit` / `exit` commands work reliably alongside or in place of live speech recognition.
- **Response Mode:** Uses live LLM responses when `OPENAI_API_KEY` is configured and falls back to built-in local replies when offline or unconfigured.

## Audio Notes
- Post-recording audio gain and compression adjustments were applied to improve clarity and volume over quiet onboard mic capture.
