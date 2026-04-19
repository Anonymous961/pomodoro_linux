import sys
import os
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gio

# Add the parent directory to Python path if executed directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pomodoro.ui import PomodoroAppUI

class PomodoroApplication(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.github.ark845612.pomodoro", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.ui = None

    def do_startup(self):
        Gtk.Application.do_startup(self)

    def do_activate(self):
        # Only start the UI loop once per process
        if not self.ui:
            self.ui = PomodoroAppUI()
            # Register the window to the Gtk.Application
            self.add_window(self.ui.popup)
        else:
            # If arriving here, it implies it's a new launch of an ALREADY RUNNING instance
            # Gtk.Application passes the activation to the primary instance!
            pass
            
        # Present the existing window
        self.ui.popup.show_all()
        self.ui.popup.present()

def main():
    # Make sure we can catch Ctrl+C
    import signal
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    
    app = PomodoroApplication()
    exit_status = app.run(sys.argv)
    sys.exit(exit_status)

if __name__ == '__main__':
    main()
