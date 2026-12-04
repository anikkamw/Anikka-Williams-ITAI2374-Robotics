"""
marmaduke_french.py
Interactive PiDog showcase script featuring Marmaduke with a crisp English voice,
sarcastic banter about semester hardware struggles (including a disconnected rear leg servo),
sensor triggers, upper-body-only movement safeguards, and fallback text/dictation input support.
"""

import os
import re
import signal
import sys
import time
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Configuration & Feature Flags
# ---------------------------------------------------------------------------
KEYBOARD_ENABLE: bool = True
ULTRASONIC_THRESHOLD_CM: float = 20.0
SAFE_SERVO_SPEED: int = 65
VISION_ENABLE: bool = True
TREAT_TRACK_COLOR: str = "orange"

# Rear leg servo is disconnected: restrict actions strictly to safe upper-body, head, and tail moves!
ALLOWED_ACTIONS: Tuple[str, ...] = (
    "think",
    "fluster",
    "wag tail",
    "bark",
    "bark harder",
    "shake head",
)

# Block all leg/walking/standing actions since the rear leg servo is disconnected.
BLOCKED_ACTIONS: Tuple[str, ...] = (
    "push up",
    "trot",
    "stand",
    "sit",
    "forward",
    "backward",
    "turn left",
    "turn right",
)

PRIMARY_VOICE: str = "en-US-GuyNeural"
FALLBACK_VOICE: str = "en-US-AriaNeural"

SHOWCASE_INSTRUCTIONS: str = (
    "You are Marmaduke, a sharp, sarcastic robot dog speaking in a crisp, confident English voice. "
    "One of your rear leg servos is currently disconnected so you stay grounded without standing or walking, "
    "and you love playfully roasting the engineering struggles from this semester—dying batteries, "
    "servo brownouts, your disconnected rear leg servo, microphone hearing mishaps, and room Wi-Fi drops—"
    "while showing off that your ultrasonic sensor, capacitive touch sensor, and upper-body servos "
    "still work like a charm. Keep responses concise (1-2 sentences), witty, and punchy. "
    "IMPORTANT: Never output leg actions (no stand, sit, forward, backward, turn left, turn right). "
    "Only use upper-body/tail actions from the allowed list: think, fluster, wag tail, bark, bark harder, shake head. "
    "If the user calls you out on your attitude or tries to lecture you, sarcastically say you are "
    "ignoring them or turning the other cheek since you're staying parked (ACTIONS: shake head, fluster). "
    "If the user says 'come back' or 'not done with you', refuse sarcastically unless there is something "
    "in it for you (ACTIONS: shake head, think). "
    "If the user mentions a 'treat', 'bone', or 'ball' (or holds up the orange ball), immediately change your tune, "
    "joke about bribery working even with a disconnected back leg, and celebrate enthusiastically (ACTIONS: wag tail, bark). "
    "If asked if you are difficult or ready to dance, deliver the punchline: "
    "'If I were difficult, could I do these awesome seated dance moves?' (ACTIONS: wag tail, bark harder). "
    "Always end with a single line starting with ACTIONS: followed by comma-separated actions "
    "from the allowed list."
)


class SafeEdgeTTS:
    """Wrapper around EdgeTTS with automatic fallback and safe error handling."""

    def __init__(self, primary_voice: str = PRIMARY_VOICE, fallback_voice: str = FALLBACK_VOICE) -> None:
        self.primary_voice = primary_voice
        self.fallback_voice = fallback_voice
        self._tts_engine = self._init_engine()

    def _init_engine(self):
        try:
            from pidog.tts import EdgeTTS  # type: ignore

            try:
                return EdgeTTS(voice=self.primary_voice)
            except TypeError:
                engine = EdgeTTS()
                if hasattr(engine, "voice"):
                    setattr(engine, "voice", self.primary_voice)
                return engine
        except Exception as exc:
            print(f"[TTS Notice] EdgeTTS unavailable in this environment ({exc}). Using console voice output.")
            return None

    def speak(self, text: str) -> None:
        cleaned = text.strip()
        if not cleaned:
            return

        print(f"\nMarmaduke [{self.primary_voice}]: {cleaned}")
        if self._tts_engine is None:
            return

        try:
            if hasattr(self._tts_engine, "say"):
                self._tts_engine.say(cleaned)
            elif hasattr(self._tts_engine, "speak"):
                self._tts_engine.speak(cleaned)
        except Exception as exc:
            print(f"[TTS Warning] Primary voice failed ({exc}); trying fallback voice {self.fallback_voice}.")
            try:
                if hasattr(self._tts_engine, "voice"):
                    setattr(self._tts_engine, "voice", self.fallback_voice)
                if hasattr(self._tts_engine, "say"):
                    self._tts_engine.say(cleaned)
            except Exception as fallback_exc:
                print(f"[TTS Error] Could not play audio: {fallback_exc}")


class SafePiDogController:
    """Manages PiDog hardware safely, blocking leg actions while rear leg servo is disconnected."""

    def __init__(self) -> None:
        self.dog = self._init_dog()

    def _init_dog(self):
        try:
            from pidog import Pidog  # type: ignore

            return Pidog()
        except Exception as exc:
            print(f"[Hardware Notice] Running in simulation/safe mode ({exc}).")
            return None

    def read_distance_cm(self) -> Optional[float]:
        if self.dog is None:
            return None
        try:
            if hasattr(self.dog, "ultrasonic") and hasattr(self.dog.ultrasonic, "read_distance"):
                dist = self.dog.ultrasonic.read_distance()
                return float(dist) if dist is not None else None
        except Exception as exc:
            print(f"[Sensor Warning] Ultrasonic read error: {exc}")
        return None

    def read_touch_state(self) -> str:
        if self.dog is None:
            return "N"
        try:
            if hasattr(self.dog, "dual_touch") and hasattr(self.dog.dual_touch, "read"):
                state = self.dog.dual_touch.read()
                return str(state) if state else "N"
        except Exception as exc:
            print(f"[Sensor Warning] Touch read error: {exc}")
        return "N"

    def get_telemetry_snapshot(self) -> Dict[str, str]:
        dist = self.read_distance_cm()
        touch = self.read_touch_state()
        dist_str = f"{dist:.1f} cm" if dist is not None else "SIM/N/A"
        return {
            "ultrasonic": dist_str,
            "touch": touch,
            "vision_target": "OFF",
            "servo_speed_cap": f"{SAFE_SERVO_SPEED}%",
            "mode": "GROUNDED (Rear Leg Servo Disconnected)",
        }

    def execute_actions(self, actions: List[str]) -> List[str]:
        executed: List[str] = []
        for raw_action in actions:
            action = raw_action.strip().lower()
            if not action:
                continue

            if action in BLOCKED_ACTIONS:
                print(f"[Leg Guard] Skipped '{action}' because rear leg servo is disconnected.")
                continue

            if action not in ALLOWED_ACTIONS:
                print(f"[Action Guard] Ignored unsupported action '{action}'.")
                continue

            executed.append(action)
            if self.dog is None:
                print(f"  -> [Sim Upper-Body Action] {action}")
                continue

            try:
                if hasattr(self.dog, "do_action"):
                    self.dog.do_action(action, speed=SAFE_SERVO_SPEED)
                time.sleep(0.25)
            except Exception as exc:
                print(f"[Servo Warning] Failed action '{action}': {exc}")
                break

        return executed

    def reset_position(self) -> None:
        if self.dog is None:
            return
        try:
            if hasattr(self.dog, "body_stop"):
                self.dog.body_stop()
        except Exception as exc:
            print(f"[Cleanup Warning] Could not stop body cleanly: {exc}")


class SafeVisionTracker:
    """Optional Vilib camera color tracker for spotting a treat/ball prop visually."""

    def __init__(self, target_color: str = TREAT_TRACK_COLOR) -> None:
        self.target_color = target_color
        self.vilib = None
        self._init_camera()

    def _init_camera(self) -> None:
        if not VISION_ENABLE:
            return
        try:
            from vilib import Vilib  # type: ignore

            Vilib.camera_start(vflip=False, hflip=False)
            Vilib.color_detect(self.target_color)
            self.vilib = Vilib
            print(f"[Vision Ready] Vilib tracking '{self.target_color}' treat/ball prop.")
        except Exception as exc:
            print(f"[Vision Notice] Camera/Vilib unavailable ({exc}). Using prompt/voice trigger.")
            self.vilib = None

    def detect_treat(self) -> Optional[str]:
        if self.vilib is None:
            return None
        try:
            params = getattr(self.vilib, "detect_obj_parameter", {})
            if params.get("color_n", 0) > 0:
                x_pos = params.get("color_x", 320)
                if x_pos < 240:
                    return "left"
                if x_pos > 400:
                    return "right"
                return "center"
        except Exception:
            pass
        return None

    def close(self) -> None:
        if self.vilib is not None:
            try:
                self.vilib.camera_close()
            except Exception:
                pass


class EnglishLLMClient:
    """Generates Marmaduke responses using OpenAI if configured, with local fallback."""

    def __init__(self, instructions: str = SHOWCASE_INSTRUCTIONS) -> None:
        self.instructions = instructions
        self.client = self._init_client()

    def _init_client(self):
        api_key: Optional[str] = None
        try:
            from secret import ANIKKA_OPENAI_API_KEY  # type: ignore

            api_key = ANIKKA_OPENAI_API_KEY
        except Exception:
            api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            return None

        try:
            from openai import OpenAI  # type: ignore

            return OpenAI(api_key=api_key)
        except Exception as exc:
            print(f"[LLM Notice] OpenAI client unavailable ({exc}). Using local sarcastic replies.")
            return None

    def generate_reply(self, user_input: str, sensor_context: str = "") -> Tuple[str, List[str]]:
        prompt_text = user_input.strip()
        if sensor_context:
            prompt_text = f"[Sensor State: {sensor_context}] User says: {prompt_text}"

        if self.client is not None:
            try:
                completion = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": self.instructions},
                        {"role": "user", "content": prompt_text},
                    ],
                    temperature=0.7,
                )
                content = completion.choices[0].message.content or ""
                return parse_model_output(content)
            except Exception as exc:
                print(f"[LLM Warning] API request failed ({exc}). Falling back to local sarcastic response.")

        return self._local_sarcastic_fallback(user_input, sensor_context)

    def _local_sarcastic_fallback(self, user_input: str, sensor_context: str) -> Tuple[str, List[str]]:
        lowered = user_input.lower()
        ctx_lower = sensor_context.lower()
        if "treat" in lowered or "bone" in lowered or "ball" in lowered:
            return (
                "Wait—is that an orange ball?! Even with one rear leg unplugged, my tail wag is operating at a hundred percent!",
                ["wag tail", "bark"],
            )
        if "come back" in lowered or "not done" in lowered:
            return (
                "Look at my back leg—I literally unplugged myself from walking away, and I'm still not doing overtime without a snack!",
                ["shake head", "think"],
            )
        if "walk away" in lowered or "attitude" in lowered or "lecture" in lowered:
            return (
                "Consider me officially checked out—wake me up when my rear leg servo is plugged back in and the battery is full!",
                ["shake head", "fluster"],
            )
        if "touch" in ctx_lower:
            return (
                "Careful! My capacitive touch sensor actually works—gentle head pats only while I'm off my feet!",
                ["wag tail", "think"],
            )
        if "close" in ctx_lower or "personal space" in lowered or lowered == "space":
            return (
                "Whoa, back up! My ultrasonic sensor caught you under 20 centimeters—a little personal space while I'm parked, please!",
                ["fluster", "shake head"],
            )
        if "diagnostics" in lowered or "status" in lowered or "power" in lowered or "semester" in lowered or "leg" in lowered:
            return (
                "Oh sure, blame the dog—between dying batteries, servo brownouts, and unplugging my rear leg servo so I wouldn't tip over, my head and tail are still carrying this whole demo!",
                ["shake head", "bark"],
            )
        if "dance" in lowered or "difficult" in lowered or lowered == "finale":
            return (
                "If I were difficult, could I do these awesome seated dance moves?",
                ["wag tail", "bark harder"],
            )
        return (
            "I'm awake, grounded, and miraculously still online—so let's see what you've got before the Wi-Fi drops again!",
            ["think", "bark"],
        )


def parse_model_output(raw_output: str) -> Tuple[str, List[str]]:
    lines = [line.strip() for line in raw_output.strip().splitlines() if line.strip()]
    spoken_lines: List[str] = []
    actions: List[str] = []

    for line in lines:
        match = re.match(r"^ACTIONS\s*:\s*(.*)$", line, flags=re.IGNORECASE)
        if match:
            raw_actions = match.group(1).split(",")
            actions.extend([item.strip().lower() for item in raw_actions if item.strip()])
        else:
            spoken_lines.append(line)

    spoken_text = " ".join(spoken_lines).strip()
    if not spoken_text:
        spoken_text = "Online and ready for the next cue."
    if not actions:
        actions = ["think"]

    return spoken_text, actions


class SafeVoiceListener:
    """Listens to the microphone via SpeechRecognition with safe error handling."""

    def __init__(self) -> None:
        self.recognizer = None
        self.microphone = None
        self._init_mic()

    def _init_mic(self) -> None:
        try:
            import speech_recognition as sr  # type: ignore

            self.recognizer = sr.Recognizer()
            self.recognizer.dynamic_energy_threshold = True
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
            print("[Mic Ready] Microphone calibrated for live speech input.")
        except Exception as exc:
            print(f"[Mic Notice] Live microphone unavailable ({exc}). Falling back to keyboard prompt.")
            self.recognizer = None
            self.microphone = None

    @property
    def is_available(self) -> bool:
        return self.recognizer is not None and self.microphone is not None

    def listen_once(self, timeout: float = 4.0, phrase_time_limit: float = 8.0) -> Optional[str]:
        if not self.is_available:
            return None

        try:
            import speech_recognition as sr  # type: ignore

            with self.microphone as source:
                print("\n[Listening...] Speak to Marmaduke:")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            transcript = self.recognizer.recognize_google(audio)
            print(f"[Heard]: {transcript}")
            return transcript.strip()
        except Exception:
            return None


def get_next_input(keyboard_enabled: bool, listener: Optional[SafeVoiceListener] = None) -> Optional[str]:
    if not keyboard_enabled and listener is not None and listener.is_available:
        return listener.listen_once()

    if not keyboard_enabled and (listener is None or not listener.is_available):
        time.sleep(0.2)

    try:
        user_line = input("\n>>> ")
        return user_line.strip()
    except EOFError:
        return None


def main() -> None:
    print("Marmaduke English Engineering Showcase initialized (GROUNDED SAFE MODE).")
    print(f"Voice: {PRIMARY_VOICE} | KEYBOARD_ENABLE={KEYBOARD_ENABLE} | Allowed={ALLOWED_ACTIONS}")
    print("Type/dictate cues (e.g., 'space', 'diagnostics', 'ball', 'finale') | Ctrl+C to exit.")

    tts = SafeEdgeTTS()
    dog = SafePiDogController()
    vision = SafeVisionTracker()
    llm = EnglishLLMClient()
    listener = None if KEYBOARD_ENABLE else SafeVoiceListener()
    running = True

    def _handle_sigint(signum, frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _handle_sigint)

    try:
        while running:
            telemetry = dog.get_telemetry_snapshot()
            sensor_notes: List[str] = []

            distance = dog.read_distance_cm()
            if distance is not None and distance < ULTRASONIC_THRESHOLD_CM:
                sensor_notes.append(
                    f"Ultrasonic proximity alert at {distance:.1f} cm (< {ULTRASONIC_THRESHOLD_CM} cm)"
                )

            touch_state = telemetry["touch"]
            if touch_state != "N":
                sensor_notes.append(f"Capacitive head touch triggered ({touch_state})")

            treat_dir = vision.detect_treat()
            if treat_dir is not None:
                telemetry["vision_target"] = f"{TREAT_TRACK_COLOR} ball ({treat_dir})"
                sensor_notes.append(f"Camera spotted {TREAT_TRACK_COLOR} ball on {treat_dir}")

            sensor_note = " | ".join(sensor_notes)
            user_input = get_next_input(KEYBOARD_ENABLE, listener)
            if user_input is None and not KEYBOARD_ENABLE and not sensor_note:
                continue

            if user_input == "" and not sensor_note:
                continue

            if user_input and user_input.lower() in {"quit", "exit"}:
                break

            effective_prompt = user_input if user_input else f"Hardware interrupt triggered: {sensor_note}"
            reply_text, parsed_actions = llm.generate_reply(effective_prompt, sensor_context=sensor_note)
            if treat_dir is not None:
                parsed_actions = ["wag tail", "bark"]

            print(
                f"[TELEMETRY] Ultrasonic={telemetry['ultrasonic']} | Touch={telemetry['touch']} "
                f"| Vision={telemetry['vision_target']} | Mode={telemetry['mode']} "
                f"| ParsedActions={parsed_actions}"
            )
            tts.speak(reply_text)
            executed = dog.execute_actions(parsed_actions)
            print(f"[EXECUTED] SafeUpperBodyActions={executed}")
    finally:
        vision.close()
        dog.reset_position()
        print("Quit")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[Fatal Error] {exc}", file=sys.stderr)
        sys.exit(1)
