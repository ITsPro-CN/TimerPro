import tkinter as tk
import time
import threading


class Timer:
    def __init__(self):
        self.width = 200
        self.time = 5
        self.thread = None
        self.isStart = 0  # 0-未启动，1-启动中，2-已结束

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.configure(bg="#1a1a1a")
        self.root.attributes("-topmost", True)
        self.root.update_idletasks()
        self.label = tk.Label(self.root, fg="#ffffff", bg="#1a1a1a", cursor="hand2")
        self.label.pack(expand=True, fill=tk.BOTH)
        self.label.bind("<Button-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.on_drag)
        self.label.bind("<MouseWheel>", self.on_mousewheel)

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

    def update(self):
        self.root.geometry(f"{self.width}x{self.width//2}")
        self.label.config(font=("Arial", self.width // 4, "bold"), text=f"{self.time // 60:02d}:{self.time % 60:02d}")

    def start(self):
        self.isStart = 1
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def stop(self):
        self.isStart = 0
        if self.thread is not None and self.thread.is_alive():
            self.thread.join()

    def loop(self):
        self.root.mainloop()

    def run(self):
        while self.isStart == 1 and self.time > 0:
            self.time -= 1
            self.root.after(0, self.update)
            if self.time == 0:
                self.isStart = 2
                try:
                    self.root.bell()
                except:
                    pass
            time.sleep(1)
