import json
import os

CONFIG_DIR = os.path.expanduser("~/.config/pomodoro")
CONFIG_FILE = os.path.join(CONFIG_DIR, "settings.json")

DEFAULT_SETTINGS = {
    "work_duration": 25,
    "short_break_duration": 5,
    "long_break_duration": 15,
    "autostart": False,
    "ringtone": "",
    "total_uses": 0,
    "total_pomodoros_completed": 0
}

def load_settings():
    if not os.path.exists(CONFIG_FILE):
        return DEFAULT_SETTINGS.copy()
    
    try:
        with open(CONFIG_FILE, "r") as f:
            data = json.load(f)
            settings = DEFAULT_SETTINGS.copy()
            settings.update(data)
            return settings
    except Exception as e:
        print(f"Error loading settings: {e}")
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump(settings, f, indent=4)
            
        # Manage autostart
        desktop_file = os.path.expanduser("~/.local/share/applications/pomodoro-timer.desktop")
        autostart_dir = os.path.expanduser("~/.config/autostart")
        autostart_file = os.path.join(autostart_dir, "pomodoro-timer.desktop")
        
        if settings.get("autostart"):
            if os.path.exists(desktop_file):
                os.makedirs(autostart_dir, exist_ok=True)
                # Create a symlink or copy to autostart
                if not os.path.exists(autostart_file):
                    os.system(f"cp {desktop_file} {autostart_file}")
        else:
            if os.path.exists(autostart_file):
                os.remove(autostart_file)
                
    except Exception as e:
        print(f"Error saving settings: {e}")
