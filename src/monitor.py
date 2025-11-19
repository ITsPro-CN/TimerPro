import time
import threading
import win32gui  # pyright: ignore[reportMissingModuleSource]


class PPTMonitor:
    def __init__(self, timer):
        self.timer = timer
        self.thread = None
        self.isStart = 0

    def monitor_loop(self):
        while self.isStart:
            if self.is_presentation_running():
                if self.timer.isStart != 1:
                    self.timer.start()
            else:
                if self.timer.isStart:
                    self.timer.stop()
            time.sleep(1)

    def start(self):
        if self.isStart:
            return
        self.isStart = 1
        self.thread = threading.Thread(target=self.monitor_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.isStart = 0
        if self.thread is not None and self.thread.is_alive():
            self.thread.join()

    def is_presentation_running(self):
        def callback(hwnd, windows):
            title = win32gui.GetWindowText(hwnd)
            if "幻灯片放映" in title or "WPS Presentation Slide" in title:
                windows.append(hwnd)

        try:
            windows = []
            win32gui.EnumWindows(callback, windows)
            return len(windows) > 0
        except:
            return False
