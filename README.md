# Raspberry Pi Pico Projects – IP Workshop 2025

This repository contains the projects I created during the **IP Workshop**, held between **10–20 August 2025**.  
All projects were built using the **Raspberry Pi Pico** (originally released in 2022), focusing on learning microcontroller programming, sensors, actuators, and basic IoT interaction.

## 🟢 LED Games & Experiments

During the workshop I experimented with the Raspberry Pi Pico by creating various light-based mini-games and animations, including:

- LED light patterns (similar to Christmas light effects)
- simple interactive LED games
- animated sequences using multiple GPIO pins
- buzzer-controlled sound effects and short melodies

These projects helped me understand timing, GPIO control, PWM, and how to combine hardware components creatively.

## ❄️ Final Project – Mini Smart Air Conditioner  
**Key files:** `file.tsx` and `Final_project.py`

The final project of the workshop was a **mini smart air-conditioning system** controlled through a mobile application.  
Its core features include:

- temperature reading via a **temperature sensor**
- a **servo motor** used to adjust airflow direction
- a **DC motor / fan** with multiple speed levels
- mobile-app control for ON/OFF, fan speed, and servo movement
- **automatic shutdown** when the measured temperature reaches the user-defined target
- communication between the mobile app and the Pico for real-time control

This project demonstrates the integration of hardware components (sensor, servo, fan) with both Python logic on the microcontroller and a TypeScript/TSX front-end for mobile interaction.

## 📁 Repository Contents

- LED experiments and buzzer test programs  
- scripts demonstrating basic Pico functionality  
- the complete smart air-conditioning project  
- Python source files for hardware control  
- TypeScript/TSX files for the mobile interface

---

If you would like improvements, images, or a more professional README style with badges and diagrams, let me know!
