# Ubuntu Pomodoro Timer

A fully-featured, native GNOME Pomodoro timer built with Python and GTK. Designed heavily to integrate naturally with an Ubuntu desktop environment.

**Supported Operating Systems:**
This application is designed exclusively for **Linux**. It is tailored for **Ubuntu** and other Debian-based or GNOME-based desktop distributions. It relies on Linux-specific packages (GTK3 bindings, libnotify, app indicators, and audio players like `aplay`) and uses an `apt`-based setup script, so it will not run natively on Windows or macOS.

## Features
- **System Tray Icon**: A sleek app indicator that changes colored SVGs based on your current state (Working, Break, Paused). *(Requires Ubuntu desktop app indicators)*.
- **Floating Status Widget**: A dedicated, draggable overlay widget for checking the exact seconds remaining, completed phases, and lifetime statistics. Easily hideable!
- **Dynamic System Notifications**: Relays breaks and state completions through GNOME's native notification server.
- **Customizable Durations**: Complete control over your Work Sprint, Short Break, and Long Break configurations.
- **Ringtone Audio Integration**: Set an `.mp3` or `.wav` file within settings, and have it gracefully chime whenever a cycle ends!
- **Progress Tracking**: Tracks your total lifetime launches and successfully completed Pomodoros persistently.
- **Autostart Support**: Optionally instruct the Timer to fire up passively in the background every time you log in.

## Installation

### Dependencies
The installation relies heavily on Ubuntu's GTK and object introspection bindings:
- `python3-gi`
- `gir1.2-gtk-3.0`
- `gir1.2-notify-0.7`
- `gir1.2-ayatanaappindicator3-0.1`

### Running the install script
For convenience, an installer script handles both system packages and the deployment of the global `.desktop` icon so the Pomodoro timer naturally shows up in your launcher.
```bash
cd pomodoro
./install.sh
```

*(Note: the script leverages `sudo apt-get update`. Depending on your package mirrors, if it freezes, you could comment out the `apt-get update` line).*

## Usage
Simply launch **"Pomodoro Timer"** from the Application grid or execute:
```bash
python3 pomodoro/main.py
```

### Advanced Settings
Click the "Settings" button located inside the Popup window, or click on the system tray indicator and navigate to Settings.
Within the Settings Dialog, you are capable of:
1. Configuring lengths of work and break timers.
2. Setting an optional Start up on login hook.
3. Defining your **Notification Ringtone**. Select any local desktop `.wav`, `.mp3` or `.ogg` sound effect file to serve as your alarm!
