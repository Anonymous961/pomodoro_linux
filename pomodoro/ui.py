import os
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Notify', '0.7')
try:
    gi.require_version('AyatanaAppIndicator3', '0.1')
    from gi.repository import AyatanaAppIndicator3 as AppIndicator
    has_appindicator = True
except ValueError:
    try:
        gi.require_version('AppIndicator3', '0.1')
        from gi.repository import AppIndicator3 as AppIndicator
        has_appindicator = True
    except ValueError:
        print("AyatanaAppIndicator3 or AppIndicator3 not found.")
        has_appindicator = False

from gi.repository import Gtk, GLib, Notify
from pomodoro.timer import PomodoroTimer, TimerState
from pomodoro.settings import load_settings, save_settings
from pomodoro.popup import StatusPopup

class SettingsDialog(Gtk.Dialog):
    def __init__(self, parent_ui, current_settings):
        super().__init__(title="Pomodoro Settings", flags=0)
        self.parent_ui = parent_ui
        self.current_settings = current_settings
        
        self.set_default_size(300, 250)
        self.set_position(Gtk.WindowPosition.CENTER)
        
        box = self.get_content_area()
        box.set_spacing(10)
        box.set_border_width(10)
        
        grid = Gtk.Grid(row_spacing=10, column_spacing=10)
        box.pack_start(grid, True, True, 0)
        
        # Work Duration
        grid.attach(Gtk.Label(label="Work Duration (mins):"), 0, 0, 1, 1)
        self.work_spin = Gtk.SpinButton()
        self.work_spin.set_adjustment(Gtk.Adjustment(value=current_settings["work_duration"], lower=1, upper=120, step_increment=1))
        grid.attach(self.work_spin, 1, 0, 1, 1)
        
        # Short Break Duration
        grid.attach(Gtk.Label(label="Short Break (mins):"), 0, 1, 1, 1)
        self.short_break_spin = Gtk.SpinButton()
        self.short_break_spin.set_adjustment(Gtk.Adjustment(value=current_settings["short_break_duration"], lower=1, upper=60, step_increment=1))
        grid.attach(self.short_break_spin, 1, 1, 1, 1)
        
        # Long Break Duration
        grid.attach(Gtk.Label(label="Long Break (mins):"), 0, 2, 1, 1)
        self.long_break_spin = Gtk.SpinButton()
        self.long_break_spin.set_adjustment(Gtk.Adjustment(value=current_settings["long_break_duration"], lower=1, upper=120, step_increment=1))
        grid.attach(self.long_break_spin, 1, 2, 1, 1)
        
        # Autostart Toggle
        self.autostart_check = Gtk.CheckButton(label="Start on Login")
        self.autostart_check.set_active(current_settings.get("autostart", False))
        grid.attach(self.autostart_check, 0, 3, 2, 1)
        
        # Ringtone
        grid.attach(Gtk.Label(label="Notification Ringtone:"), 0, 4, 1, 1)
        self.ringtone_btn = Gtk.FileChooserButton(title="Select Ringtone", action=Gtk.FileChooserAction.OPEN)
        
        audio_filter = Gtk.FileFilter()
        audio_filter.set_name("Audio files")
        audio_filter.add_mime_type("audio/mpeg")
        audio_filter.add_mime_type("audio/ogg")
        audio_filter.add_mime_type("audio/wav")
        audio_filter.add_mime_type("audio/x-wav")
        audio_filter.add_pattern("*.mp3")
        audio_filter.add_pattern("*.wav")
        audio_filter.add_pattern("*.ogg")
        self.ringtone_btn.add_filter(audio_filter)
        
        if current_settings.get("ringtone"):
            self.ringtone_btn.set_filename(current_settings.get("ringtone"))
        grid.attach(self.ringtone_btn, 1, 4, 1, 1)
        
        # Buttons
        self.add_button("Cancel", Gtk.ResponseType.CANCEL)
        self.add_button("Save", Gtk.ResponseType.OK)
        
        self.show_all()


class PomodoroAppUI:
    def __init__(self):
        self.settings = load_settings()
        
        # Increment usage count
        self.settings["total_uses"] = self.settings.get("total_uses", 0) + 1
        save_settings(self.settings)
        
        # Asset paths
        basedir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.icon_work = os.path.join(basedir, "assets", "work.svg")
        self.icon_break = os.path.join(basedir, "assets", "break.svg")
        self.icon_paused = os.path.join(basedir, "assets", "paused.svg")
        
        # Setup Notify
        Notify.init("PomodoroTimer")
        
        # Setup Popup
        self.popup = StatusPopup(
            on_start_pause=self.on_start_pause_clicked,
            on_reset=self.on_reset_clicked,
            on_settings=self.on_settings_clicked
        )

        # Setup Timer
        self.timer = PomodoroTimer(
            self.settings,
            tick_callback=self.on_timer_tick,
            cycle_end_callback=self.on_cycle_end
        )
        
        # Setup AppIndicator
        self.indicator_id = "pomodoro-indicator"
        if has_appindicator:
            self.indicator = AppIndicator.Indicator.new(
                self.indicator_id,
                self.icon_paused,
                AppIndicator.IndicatorCategory.APPLICATION_STATUS
            )
            self.indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
            self.indicator.set_menu(self.build_menu())
        else:
            print("Running without system tray. Will use popup only.")
            self.popup.show_all()
        
        # Initial status update
        self.update_ui_state()

    def build_menu(self):
        menu = Gtk.Menu()
        
        # Status Label
        self.menu_status_item = Gtk.MenuItem(label="State: Paused")
        self.menu_status_item.set_sensitive(False)
        menu.append(self.menu_status_item)
        
        # Time Label
        self.menu_time_item = Gtk.MenuItem(label="Time left: 00:00")
        self.menu_time_item.set_sensitive(False)
        menu.append(self.menu_time_item)
        
        menu.append(Gtk.SeparatorMenuItem())
        
        # Controls
        self.start_pause_item = Gtk.MenuItem(label="Start")
        self.start_pause_item.connect("activate", self.on_start_pause_clicked)
        menu.append(self.start_pause_item)
        
        reset_item = Gtk.MenuItem(label="Reset")
        reset_item.connect("activate", self.on_reset_clicked)
        menu.append(reset_item)
        
        menu.append(Gtk.SeparatorMenuItem())
        
        # Popup Window
        popup_item = Gtk.MenuItem(label="Show Status Window")
        popup_item.connect("activate", lambda w: self.popup.toggle_visibility())
        menu.append(popup_item)
        
        # Settings
        settings_item = Gtk.MenuItem(label="Settings...")
        settings_item.connect("activate", self.on_settings_clicked)
        menu.append(settings_item)
        
        menu.append(Gtk.SeparatorMenuItem())
        
        # Quit
        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", self.on_quit_clicked)
        menu.append(quit_item)
        
        menu.show_all()
        return menu

    def on_timer_tick(self):
        # Update UI safely from main thread
        GLib.idle_add(self.update_ui_state)

    def on_cycle_end(self, new_state):
        # Trigger desktop notification
        title = "Pomodoro Timer"
        body = ""
        icon = self.icon_work
        
        if new_state == TimerState.WORK:
            body = "Break is over. Back to work!"
            icon = self.icon_work
        elif new_state == TimerState.SHORT_BREAK:
            body = "Work session complete! Take a short break."
            icon = self.icon_break
            self.settings["total_pomodoros_completed"] = self.settings.get("total_pomodoros_completed", 0) + 1
            save_settings(self.settings)
        elif new_state == TimerState.LONG_BREAK:
            body = "Four pomodoros completed! Take a long break."
            icon = self.icon_break
            self.settings["total_pomodoros_completed"] = self.settings.get("total_pomodoros_completed", 0) + 1
            save_settings(self.settings)
            
        GLib.idle_add(self.show_notification, title, body, icon)
        GLib.idle_add(self.popup.present)
        GLib.idle_add(self.update_ui_state)

    def show_notification(self, title, body, icon):
        notification = Notify.Notification.new(title, body, icon)
        notification.set_timeout(Notify.EXPIRES_NEVER) # Use default timeout roughly 5s
        notification.show()
        
        ringtone = self.settings.get("ringtone")
        if ringtone and os.path.exists(ringtone):
            import subprocess
            try:
                # Use standard Ubuntu/Linux audio players in a non-blocking process
                subprocess.Popen(["paplay", ringtone], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                try:
                    subprocess.Popen(["aplay", ringtone], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception:
                    pass

    def update_ui_state(self):
        # Calculate time
        time_left = self.timer.time_left
        minutes, seconds = divmod(time_left, 60)
        time_str = f"{minutes:02d}:{seconds:02d}"
        
        # Update menu items
        if has_appindicator:
            self.menu_status_item.set_label(f"State: {self.timer.state}")
            self.menu_time_item.set_label(f"Time left: {time_str}")
            
            # Indicator Text (AppIndicator label, doesn't always show up well depending on GNOME extensions)
            self.indicator.set_label(time_str, "Pomodoro Timer")
            
            # Update Icon and Label
            if not self.timer.is_running:
                self.indicator.set_icon_full(self.icon_paused, "Paused")
                self.start_pause_item.set_label("Start")
            else:
                self.start_pause_item.set_label("Pause")
                if self.timer.state == TimerState.WORK:
                    self.indicator.set_icon_full(self.icon_work, "Working")
                else:
                    self.indicator.set_icon_full(self.icon_break, "Break")
        
        # Update Popup window
        self.popup.update_status(
            self.timer.state, 
            time_left, 
            self.timer.pomodoros_completed,
            self.settings.get("total_pomodoros_completed", 0),
            self.settings.get("total_uses", 0),
            self.timer.is_running
        )

    def on_start_pause_clicked(self, widget):
        if self.timer.is_running:
            self.timer.pause()
        else:
            self.timer.start()
        self.update_ui_state()

    def on_reset_clicked(self, widget):
        self.timer.reset()
        self.update_ui_state()

    def on_settings_clicked(self, widget):
        dialog = SettingsDialog(self, self.settings)
        response = dialog.run()
        
        if response == Gtk.ResponseType.OK:
            # Save new settings
            new_settings = {
                "work_duration": int(dialog.work_spin.get_value()),
                "short_break_duration": int(dialog.short_break_spin.get_value()),
                "long_break_duration": int(dialog.long_break_spin.get_value()),
                "autostart": dialog.autostart_check.get_active(),
                "ringtone": dialog.ringtone_btn.get_filename() or "",
                "total_uses": self.settings.get("total_uses", 0),
                "total_pomodoros_completed": self.settings.get("total_pomodoros_completed", 0)
            }
            save_settings(new_settings)
            self.settings = new_settings
            self.timer.set_settings(new_settings)
            self.update_ui_state()
            
        dialog.destroy()

    def on_quit_clicked(self, widget):
        self.timer.pause()
        Notify.uninit()
        app = self.popup.get_application()
        if app:
            app.quit()
        else:
            import sys
            sys.exit(0)
