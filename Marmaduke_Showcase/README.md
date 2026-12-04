# Marmaduke — Interactive PiDog Companion Robot (`ITAI 2374`)

## Overview
Marmaduke is an interactive companion robot built on the SunFounder PiDog platform for **ITAI 2374** (Group 1: Anikka Williams, Nohemi Aguilar, Maria Jose). This showcase script runs Marmaduke in a grounded, safe mode with upper-body/tail movement controls, ultrasonic proximity awareness, and keyboard/dictation fallback input.

## Problem → Approach → Results
- **Problem:** A malfunctioning rear leg servo, power/servo strain, quiet onboard mic capture, and shared lab/hardware time made full bipedal/walking routines and pure live-speech triggers unreliable during final testing and presentation.
- **Approach:** Disconnected the affected rear leg servo for stability, restricted motion to safe upper-body, head, and tail actions (`ALLOWED_ACTIONS` while blocking leg moves in `BLOCKED_ACTIONS`), used ultrasonic (`< 20 cm`), touch, and optional vision cues, enabled `KEYBOARD_ENABLE = True` for reliable typed/dictated input, and applied post-recording audio gain/compression.
- **Results:** Delivered a stable, expressive demo with responsive banter, proximity reactions, seated/upper-body movement, and clear audio, while openly distinguishing live behavior from fallback/scripted handling.

## How to Run
1. Install dependencies from the repository root:
   ```bash
   pip install -r requirements.txt
   ```
   

(Optional) Set OPENAI_API_KEY in your environment if using live LLM responses; otherwise the script uses its built-in local fallback replies.

Run the showcase script:

```python Marmaduke_Showcase/code/marmaduke_showcase.py```

Enter or dictate cues (such as space, diagnostics, ball, or finale) at the prompt, or type quit / exit to stop.

## Data & Media Notes
No external training dataset is required to run marmaduke_showcase.py.

Large video/audio files (Marmaduke_Final_Demo_MAX.mp4, .wav, .mp4) are excluded from Git via .gitignore, and demo audio gain/compression notes are kept with our project materials rather than uploaded as heavy media files in the repository.

## What I Learned & Next Steps
What I Learned: Testing under real battery and servo load catches stability risks early, keyboard/dictation fallback prevents live presentation stalls when mic recognition struggles, and clear communication + secondary options build realistic confidence in AI systems.

Next Steps: Add visual/LED communication cues and softer motion options for accessibility, re-enable leg actions once the rear leg servo is repaired/replaced, and further improve microphone handling in noisy rooms.
