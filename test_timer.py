import sys
import time

# Mock modules for UI dependencies not needed for logic tests
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from pomodoro.timer import PomodoroTimer, TimerState

def test_timer_logic():
    settings = {
        "work_duration": 1, 
        "short_break_duration": 1,
        "long_break_duration": 2
    }
    
    ticks = 0
    cycle_ends = []
    
    def on_tick():
        nonlocal ticks
        ticks += 1
        
    def on_cycle_end(new_state):
        cycle_ends.append(new_state)
        
    timer = PomodoroTimer(settings, on_tick, on_cycle_end)
    
    print(f"Initial state: {timer.state}")
    
    # We will override time_left to a very small amount to speed up test
    timer.time_left = 1 
    timer.start()
    
    # Wait for the background thread to finish its tick
    time.sleep(1.5)
    
    # Should have completed one cycle and transitioned to short break
    assert not timer.is_running, "Timer should auto-pause after a cycle"
    assert len(cycle_ends) == 1, "Should have 1 recorded cycle end"
    assert cycle_ends[0] == TimerState.SHORT_BREAK, f"Expected {TimerState.SHORT_BREAK}, got {cycle_ends[0]}"
    assert timer.state == TimerState.SHORT_BREAK, f"Timer state expected {TimerState.SHORT_BREAK}, got {timer.state}"
    assert timer.pomodoros_completed == 1, "Should have 1 pomodoro completed"
    
    print("Test 1 passed: Work -> Short Break transition")
    
    # Test Short Break -> Work
    timer.time_left = 1
    timer.start()
    
    time.sleep(1.5)
    
    assert not timer.is_running
    assert len(cycle_ends) == 2
    assert cycle_ends[1] == TimerState.WORK
    assert timer.state == TimerState.WORK
    
    print("Test 2 passed: Short Break -> Work transition")
    
    # Let's fast forward to long break 
    timer.pomodoros_completed = 3 # Next one will be the 4th
    timer.time_left = 1
    timer.start()
    
    time.sleep(1.5)
    
    assert not timer.is_running
    assert len(cycle_ends) == 3
    assert cycle_ends[2] == TimerState.LONG_BREAK
    assert timer.state == TimerState.LONG_BREAK
    assert timer.pomodoros_completed == 4
    
    print("Test 3 passed: 4th Work -> Long Break transition")
    print("\n✅ All timer state machine tests passed successfully!")

if __name__ == "__main__":
    test_timer_logic()
