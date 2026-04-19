import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

class StatusPopup(Gtk.Window):
    def __init__(self, on_start_pause=None, on_reset=None, on_settings=None):
        super().__init__(title="Pomodoro Status")
        self.on_start_pause = on_start_pause
        self.on_reset = on_reset
        self.on_settings = on_settings
        self.set_default_size(280, 180)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_type_hint(gi.repository.Gdk.WindowTypeHint.DIALOG)
        self.set_keep_above(True)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)

        # Style context for padding/background
        self.set_border_width(20)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)

        self.state_label = Gtk.Label()
        self.state_label.set_markup("<span size='x-large' weight='bold'>Work</span>")
        vbox.pack_start(self.state_label, True, True, 0)

        self.time_label = Gtk.Label()
        self.time_label.set_markup("<span size='xx-large'>25:00</span>")
        vbox.pack_start(self.time_label, True, True, 0)

        self.cycles_label = Gtk.Label(label="Completed Pomodoros: 0")
        vbox.pack_start(self.cycles_label, False, False, 0)
        
        self.stats_label = Gtk.Label(label="Lifetime focus: 0 | App starts: 0")
        self.stats_label.set_markup("<span size='small' foreground='gray'>Lifetime focus: 0 | App starts: 0</span>")
        vbox.pack_start(self.stats_label, False, False, 0)
        
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        
        self.start_btn = Gtk.Button(label="Start")
        self.start_btn.connect("clicked", self._handle_start)
        hbox.pack_start(self.start_btn, True, True, 0)

        self.reset_btn = Gtk.Button(label="Reset")
        self.reset_btn.connect("clicked", self._handle_reset)
        hbox.pack_start(self.reset_btn, True, True, 0)
        
        settings_btn = Gtk.Button(label="Settings")
        settings_btn.connect("clicked", self._handle_settings)
        hbox.pack_start(settings_btn, True, True, 0)

        close_btn = Gtk.Button(label="Hide")
        close_btn.connect("clicked", self.on_close_clicked)
        hbox.pack_start(close_btn, True, True, 0)
        
        vbox.pack_start(hbox, False, False, 0)

    def _handle_start(self, widget):
        if self.on_start_pause: self.on_start_pause(widget)
        
    def _handle_reset(self, widget):
        if self.on_reset: self.on_reset(widget)
        
    def _handle_settings(self, widget):
        if self.on_settings: self.on_settings(widget)

    def update_status(self, state, time_left, completed, lifetime_completed, total_uses, is_running):
        minutes, seconds = divmod(time_left, 60)
        time_str = f"{minutes:02d}:{seconds:02d}"
        
        color = "#e74c3c"
        if state == "Short Break" or state == "Long Break":
            color = "#2ecc71"

        self.state_label.set_markup(f"<span size='x-large' weight='bold' foreground='{color}'>{state}</span>")
        self.time_label.set_markup(f"<span size='xx-large'>{time_str}</span>")
        self.cycles_label.set_text(f"Session Pomodoros: {completed}")
        self.stats_label.set_markup(f"<span size='small' foreground='gray'>Lifetime focus: {lifetime_completed} | App starts: {total_uses}</span>")
        self.start_btn.set_label("Pause" if is_running else "Start")

    def on_close_clicked(self, widget):
        self.hide()
        return True

    def toggle_visibility(self):
        if self.is_visible():
            self.hide()
        else:
            self.show_all()
            self.present()

