from flask import Flask, render_template, request, jsonify
import json
import os
import sys
import threading
import socket
import ipaddress
import webbrowser
import glob

CONFIG_FILE = "TimerPro.config.json"
DEFAULT_CONFIG = {"time": 300, "bg_color": "#ff0000", "text_color": "#ffffff", "auto_start": True, "audio": "1.mp3"}


def get_local_ip():
    ip_list = []
    for addr in socket.getaddrinfo(socket.gethostname(), None):
        ip = addr[4][0]
        addr = ipaddress.ip_address(ip)
        if addr.version == 4:  # 检查是否为IPv4
            ip_list.append(ip)
    return ip_list


def find_available_port(start_port):
    port = start_port
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("0.0.0.0", port))
                return port
        except OSError:
            port += 1
            if port > 65535:
                raise Exception("无法找到可用端口")


class WebSettingManager:
    def __init__(self, timer):
        self.app = Flask(__name__, template_folder="templates")
        self.timer = timer
        self.ip = get_local_ip()
        self.port = find_available_port(10000)
        self.setup_routes()
        self.thread = threading.Thread(target=self.app.run, daemon=True, kwargs={"host": "0.0.0.0", "port": self.port})
        self.thread.start()
        self.save(self.load())

    def load(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return {**DEFAULT_CONFIG, **json.load(f)}
        return DEFAULT_CONFIG.copy()

    def save(self, config):
        config = {**DEFAULT_CONFIG, **config}
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        self.timer.update(config)
        return True

    def refresh(self):
        self.save(self.load())

    def open(self):
        webbrowser.open(f"http://{self.ip[0]}:{self.port}")

    def setup_routes(self):
        @self.app.route("/")
        def index():
            return render_template("index.html")

        @self.app.route("/api/config", methods=["GET"])
        def get():
            config = self.load()
            return jsonify(config)

        @self.app.route("/api/config", methods=["POST"])
        def update():
            try:
                config = request.get_json()
                if not all(key in config for key in ["bg_color", "text_color", "time", "audio", "auto_start"]):
                    return jsonify({"error": "缺少必要参数"}), 400
                if config["time"] < 1:
                    return jsonify({"error": "时间必须大于0"}), 400
                if self.save(config):
                    return jsonify({"success": True, "message": "配置保存成功"})
                else:
                    return jsonify({"error": "保存配置失败"}), 500
            except Exception as e:
                return jsonify({"error": str(e)}), 500

        @self.app.route("/api/status", methods=["GET"])
        def status():
            """获取计时器状态API"""
            return jsonify({"time_str": self.timer.time_str(), "time": self.timer.remain, "status": self.timer.isStart})

        @self.app.route("/api/timer/start", methods=["POST"])
        def start():
            data = request.get_json()
            self.timer.start(data["time"] or None)
            return jsonify({"success": True})

        @self.app.route("/api/timer/stop", methods=["POST"])
        def stop():
            data = request.get_json()
            self.timer.stop(data["reset"])
            return jsonify({"success": True})

        @self.app.route("/api/timer/play_audio", methods=["POST"])
        def play_audio():
            self.timer.play_audio()
            return jsonify({"success": True})

        @self.app.route("/api/audio/files", methods=["GET"])
        def get_audio_files():
            try:
                files = [{"name": "", "display_name": "不播放提示音", "type": "bundled", "path": ""}]
                audio_dirs = []
                if hasattr(sys, "_MEIPASS"):
                    audio_dirs.append(os.path.join(sys._MEIPASS, "audio"))
                else:
                    audio_dirs.append(os.path.join(os.path.dirname(__file__), "audio"))
                for audio_dir in audio_dirs:
                    if not os.path.exists(audio_dir):
                        continue
                    for file_path in glob.glob(os.path.join(audio_dir, "*.mp3")) + glob.glob(os.path.join(audio_dir, "*.wav")):
                        filename = os.path.basename(file_path)
                        is_bundled = (hasattr(sys, "_MEIPASS") and sys._MEIPASS in file_path) or (not hasattr(sys, "_MEIPASS") and "src" in file_path)
                        if is_bundled:
                            display_name = f"[内置] {filename}"
                            file_type = "bundled"
                        else:
                            rel_path = os.path.relpath(file_path, os.getcwd())
                            display_name = rel_path
                            file_type = "custom"
                        files.append({"name": filename, "display_name": display_name, "type": file_type, "path": filename})
                return jsonify({"files": files})
            except Exception as e:
                return jsonify({"error": str(e)}), 500
