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
