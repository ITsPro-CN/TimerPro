import tkinter as tk
import time
import threading
import os
import pygame
from settings import WebSettingManager
from monitor import PPTMonitor


class Timer:
    def __init__(self):
        self.width = 200
        self.bg_color = "#ff0000"
        self.text_color = "#ffffff"
        self.time = self.remain = 300
        self.audio = "1.mp3"
        self.auto_start = True
        self.thread = None
        self.isStart = 0  # 0-未启动，1-启动中，2-已结束
        self.isAudioPlaying = False
        self.monitor = PPTMonitor(self)
        self.config = WebSettingManager(self)
        self.__init()
        pygame.mixer.init()

    def __init(self):
        # 主窗口
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.label = tk.Label(self.root, fg=self.text_color, cursor="hand2")
        self.label.pack(expand=True, fill=tk.BOTH)
        self.label.bind("<Button-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.on_drag)
        self.label.bind("<MouseWheel>", self.on_mousewheel)
        self.label.bind("<Button-3>", self.show_context_menu)
        # 右键菜单
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="设置 (Settings)", command=self.config.open)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="退出 (Exit)", command=self.root.quit)
        self.update()

    def start_drag(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def on_drag(self, event):
        x = self.root.winfo_pointerx() - self.drag_start_x
        y = self.root.winfo_pointery() - self.drag_start_y
        self.root.geometry(f"+{x}+{y}")

    def on_mousewheel(self, event=None):
        if event and event.state & 0x4:  # Ctrl键按下
            if event.delta > 0:
                self.width = min(self.width + 10, 400)
            else:
                self.width = max(self.width - 10, 50)
            self.update()

    def show_context_menu(self, event):
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def time_str(self):
        return f"{self.remain // 60:02d}:{self.remain % 60:02d}"

    def update(self, config=None):
        if config:
            time_old = self.time
            for c in config:
                setattr(self, c, config[c])
            if self.remain == time_old:
                self.remain = self.time
            if config["auto_start"]:
                self.monitor.start()
            else:
                self.monitor.stop()
        try:
            self.root.geometry(f"{self.width}x{self.width//2}")
            self.label.config(font=("Arial", self.width // 4, "bold"), text=self.time_str())
            self.label.configure(bg=self.bg_color, fg=self.text_color)
            self.root.update_idletasks()
        except:
            pass

    def start(self, time=None):
        self.stop_audio()
        if time:
            self.remain = time
        elif self.isStart == 2 or self.time == 0:
            self.remain = self.time
        self.isStart = 1
        self.update()
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()

    def stop(self, reset=True):
        self.stop_audio()
        self.isStart = 0
        if self.thread is not None and self.thread.is_alive():
            self.thread.join()
        self.thread = None
        if reset:
            self.remain = self.time
        self.update()

    def loop(self):
        self.root.mainloop()

    def stop_audio(self):
        self.isAudioPlaying = False
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

    def play_audio(self, file=None):
        file = file or self.audio
        if not file:
            return
        audio_path = os.path.join(os.path.dirname(__file__), "audio", file)
        if os.path.exists(audio_path):
            self.isAudioPlaying = True
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy() and self.isAudioPlaying:
                time.sleep(0.1)
            if self.isAudioPlaying:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()

    def run(self):
        try:
            while self.isStart == 1 and self.remain > 0:
                self.remain -= 1
                self.root.after(0, self.update)
                if self.remain == 0:
                    self.isStart = 2
                    self.play_audio()
                time.sleep(1)
        finally:
            if self.isStart == 2:
                pass
            else:
                self.isStart = 0


Timer().loop()
