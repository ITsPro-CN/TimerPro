import time
import threading
import win32gui  # pyright: ignore[reportMissingModuleSource]
from counter import Timer


def is_presentation_running():
    def callback(hwnd, windows):
        title = win32gui.GetWindowText(hwnd)
        if "幻灯片放映" in title:
            windows.append(hwnd)

    try:
        windows = []
        win32gui.EnumWindows(callback, windows)
        return len(windows) > 0
    except:
        return False


class PPTMonitor:
    def __init__(self):
        self.timer = Timer()
        threading.Thread(target=self.monitor_loop, daemon=True).start()
        self.timer.loop()

    def monitor_loop(self):
        while True:
            if is_presentation_running():
                if self.timer.isStart != 1:
                    print("开始计时")
                    self.timer.start()
            else:
                if self.timer.isStart:
                    print("结束计时")
                    self.timer.stop()
            time.sleep(1)


monitor = PPTMonitor()
