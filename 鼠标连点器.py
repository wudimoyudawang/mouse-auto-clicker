import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import keyboard
import pyautogui

pyautogui.FAILSAFE = True


class MouseAutoClicker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("鼠标连点器")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        self.positions = []
        self.interval = tk.DoubleVar(value=1.0)
        self.cycle_interval = tk.DoubleVar(value=0.5)
        self.click_type = tk.StringVar(value="left")
        self.loop_mode = tk.BooleanVar(value=True)
        self.current_index = 0
        self.running = False
        self._stop_event = threading.Event()
        self.thread = None
        self.recording = False

        self._build_ui()
        self._center_window()

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        pos_frame = ttk.LabelFrame(main_frame, text="点击位置列表", padding=10)
        pos_frame.pack(fill=tk.X, pady=(0, 8))

        list_frame = ttk.Frame(pos_frame)
        list_frame.pack(fill=tk.X)
        self.listbox = tk.Listbox(list_frame, height=6, selectmode=tk.SINGLE)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        list_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=list_scroll.set)

        btn_row1 = ttk.Frame(pos_frame)
        btn_row1.pack(fill=tk.X, pady=(8, 0))
        self.record_btn = ttk.Button(btn_row1, text="📌 添加位置 (F5)", command=self.start_record)
        self.record_btn.pack(side=tk.LEFT)
        ttk.Button(btn_row1, text="📋 立即捕获", command=self.get_current_pos).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_row1, text="🗑 删除选中", command=self.delete_selected).pack(side=tk.LEFT)
        ttk.Button(btn_row1, text="✖ 清空全部", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        click_frame = ttk.LabelFrame(main_frame, text="点击设置", padding=10)
        click_frame.pack(fill=tk.X, pady=(0, 8))

        row2 = ttk.Frame(click_frame)
        row2.pack(fill=tk.X)
        ttk.Label(row2, text="点击间隔(秒):").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.interval, width=6).pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="轮次间隔(秒):").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.cycle_interval, width=6).pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="按键:").pack(side=tk.LEFT, padx=(10, 0))
        combo = ttk.Combobox(row2, textvariable=self.click_type, values=["left", "right", "middle"], width=6, state="readonly")
        combo.pack(side=tk.LEFT, padx=5)

        ttk.Checkbutton(row2, text="循环", variable=self.loop_mode).pack(side=tk.LEFT, padx=(10, 0))

        ctrl_frame = ttk.Frame(main_frame)
        ctrl_frame.pack(fill=tk.X, pady=(5, 0))

        self.start_btn = ttk.Button(ctrl_frame, text="▶ 开始连点 (F6)", command=self.toggle)
        self.start_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.stop_btn = ttk.Button(ctrl_frame, text="■ 停止连点 (F7)", command=self.stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        self.status_label = ttk.Label(main_frame, text="状态: 已停止 | 位置数: 0", foreground="gray")
        self.status_label.pack(pady=(8, 0))

        tip_frame = ttk.LabelFrame(main_frame, text="使用说明", padding=8)
        tip_frame.pack(fill=tk.X, pady=(8, 0))
        tips = (
            "1. 按 F5 或点击「添加位置」捕获鼠标坐标（3秒倒计时）\n"
            "2. 重复添加多个位置，顺序点击\n"
            "3. 设置间隔时间，按 F6 开始 / F7 停止"
        )
        ttk.Label(tip_frame, text=tips, foreground="gray").pack(anchor=tk.W)

        keyboard.add_hotkey("F5", self.start_record)
        keyboard.add_hotkey("F6", self.toggle)
        keyboard.add_hotkey("F7", self.stop)

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"+{x}+{y}")

    def _update_status(self):
        count = len(self.positions)
        state = "运行中 ▶" if self.running else "已停止"
        color = "green" if self.running else "gray"
        self.status_label.config(
            text=f"状态: {state} | 位置数: {count}",
            foreground=color
        )

    def get_current_pos(self):
        x, y = pyautogui.position()
        self.positions.append((x, y))
        self.listbox.insert(tk.END, f"  ({x}, {y})")
        self._update_status()

    def start_record(self):
        if self.recording:
            return
        self.recording = True
        self.record_btn.config(text="⏳ 3秒后捕获鼠标位置...")
        self.root.update()
        threading.Thread(target=self._delayed_record, daemon=True).start()

    def _delayed_record(self):
        for i in range(3, 0, -1):
            if not self.recording:
                self.root.after(0, lambda: self.record_btn.config(text="📌 添加位置 (F5)"))
                return
            self.root.after(0, lambda t=i: self.record_btn.config(text=f"⏳ {t}秒后捕获..."))
            time.sleep(1)
        x, y = pyautogui.position()
        self.positions.append((x, y))
        self.root.after(0, lambda: self.listbox.insert(tk.END, f"  ({x}, {y})"))
        self.recording = False
        self.root.after(0, lambda: self.record_btn.config(text="📌 添加位置 (F5)"))
        self.root.after(0, self._update_status)

    def delete_selected(self):
        sel = self.listbox.curselection()
        if sel:
            idx = sel[0]
            self.listbox.delete(idx)
            del self.positions[idx]
            self._update_status()

    def clear_all(self):
        self.positions.clear()
        self.listbox.delete(0, tk.END)
        self._update_status()

    def _click_loop(self):
        btn = self.click_type.get()
        interval = self.interval.get()
        cycle_interval = self.cycle_interval.get()
        loop = self.loop_mode.get()
        self.current_index = 0

        while not self._stop_event.is_set() and self.positions:
            x, y = self.positions[self.current_index]
            pyautogui.click(x, y, button=btn)
            self.current_index += 1

            if self.current_index >= len(self.positions):
                if not loop:
                    self.root.after(0, self.stop)
                    return
                self.current_index = 0
                if self._stop_event.wait(cycle_interval):
                    return
            else:
                if self._stop_event.wait(interval):
                    return

    def toggle(self, *args):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self, *args):
        if self.running:
            return
        if not self.positions:
            messagebox.showwarning("警告", "请先添加至少一个点击位置")
            return
        try:
            interval = self.interval.get()
            cycle_interval = self.cycle_interval.get()
            if interval <= 0 or cycle_interval < 0:
                messagebox.showwarning("警告", "间隔时间必须大于等于0秒")
                return
        except Exception:
            messagebox.showwarning("警告", "请输入有效的间隔时间")
            return

        self._stop_event.clear()
        self.running = True
        self.thread = threading.Thread(target=self._click_loop, daemon=True)
        self.thread.start()

        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self._update_status()

    def stop(self, *args):
        self._stop_event.set()
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
            self.thread = None

        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self._update_status()

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self._stop_event.set()
        self.running = False
        keyboard.unhook_all()
        self.root.destroy()


if __name__ == "__main__":
    app = MouseAutoClicker()
    app.run()
