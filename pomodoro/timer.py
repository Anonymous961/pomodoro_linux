import time
import threading

class TimerState:
    WORK = "Work"
    SHORT_BREAK = "Short Break"
    LONG_BREAK = "Long Break"

class PomodoroTimer:
    def __init__(self, settings, tick_callback, cycle_end_callback):
        self.settings = settings
        self.tick_callback = tick_callback
        self.cycle_end_callback = cycle_end_callback
        
        self.state = TimerState.WORK
        self.pomodoros_completed = 0
        self.time_left = self.settings["work_duration"] * 60
        self.is_running = False
        
        # Threading for the timer loop
        self.thread = None
        self.stop_event = threading.Event()

    def start(self):
        if not self.is_running:
            self.is_running = True
            self.stop_event.clear()
            self.thread = threading.Thread(target=self._run_timer, daemon=True)
            self.thread.start()

    def pause(self):
        self.is_running = False
        if self.thread:
            self.stop_event.set()
            if threading.current_thread() != self.thread:
                self.thread.join()

    def reset(self):
        self.pause()
        self.state = TimerState.WORK
        self.pomodoros_completed = 0
        self.time_left = self.settings["work_duration"] * 60
        self.tick_callback()

    def set_settings(self, new_settings):
        was_running = self.is_running
        self.pause()
        self.settings = new_settings
        
        # Adjust time_left based on current state and new duration
        if self.state == TimerState.WORK:
            self.time_left = self.settings["work_duration"] * 60
        elif self.state == TimerState.SHORT_BREAK:
            self.time_left = self.settings["short_break_duration"] * 60
        elif self.state == TimerState.LONG_BREAK:
            self.time_left = self.settings["long_break_duration"] * 60
            
        self.tick_callback()
        if was_running:
            self.start()

    def play_next_state(self):
        if self.state == TimerState.WORK:
            self.pomodoros_completed += 1
            if self.pomodoros_completed % 4 == 0:
                self.state = TimerState.LONG_BREAK
                self.time_left = self.settings["long_break_duration"] * 60
            else:
                self.state = TimerState.SHORT_BREAK
                self.time_left = self.settings["short_break_duration"] * 60
        else:
            self.state = TimerState.WORK
            self.time_left = self.settings["work_duration"] * 60
            
    def _run_timer(self):
        while not self.stop_event.is_set():
            time.sleep(1)
            if self.stop_event.is_set():
                break
                
            self.time_left -= 1
            if self.time_left <= 0:
                self.play_next_state()
                self.cycle_end_callback(self.state)
                
            self.tick_callback()
