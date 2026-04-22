import tkinter as tk
from tkinter import font
import threading
import time
import os
import sys

# ===================== 配置 =====================
WORK_TIME = 25 * 60
SHORT_BREAK = 5 * 60
LONG_BREAK = 15 * 60

COLORS = {
    'bg': '#1a1a1a',
    'fg': '#ffffff',
    'accent': '#e74c3c',
    'inactive': '#888888',
    'border': '#2d2d2d',
}

# ===================== 番茄钟逻辑 =====================
class PomodoroTimer:
    def __init__(self, app):
        self.app = app
        self.current_mode = 'work'
        self.time_left = WORK_TIME
        self.is_running = False
        self.pomodoro_count = 0
        self.timer_thread = None

    def get_duration(self, mode):
        return {'work': WORK_TIME, 'short': SHORT_BREAK, 'long': LONG_BREAK}[mode]

    def get_mode_label(self, mode):
        return {'work': 'WORK', 'short': 'SHORT BREAK', 'long': 'LONG BREAK'}[mode]

    def start_pause(self):
        if self.is_running:
            self.pause()
        else:
            self.start()

    def start(self):
        self.is_running = True
        self.app.btn_start.config(text='❚❚')
        self.app.timer_display.config(fg=COLORS['accent'])
        self.app.timer_ring.config(fg=COLORS['accent'])
        self.update_ring()
        self.timer_thread = threading.Thread(target=self._run_timer, daemon=True)
        self.timer_thread.start()

    def pause(self):
        self.is_running = False
        self.app.btn_start.config(text='▶')
        self.app.timer_display.config(fg=COLORS['fg'])
        self.app.timer_ring.config(fg=COLORS['border'])

    def reset(self):
        self.pause()
        self.time_left = self.get_duration(self.current_mode)
        self.update_display()
        self.update_ring()

    def switch_mode(self, mode):
        self.pause()
        self.current_mode = mode
        self.time_left = self.get_duration(mode)
        self.update_mode_tabs()
        self.update_display()
        self.update_ring()

    def _run_timer(self):
        while self.is_running and self.time_left > 0:
            time.sleep(1)
            if self.is_running:
                self.time_left -= 1
                self.app.after(0, self.update_display)
                self.app.after(0, self.update_ring)
        if self.is_running and self.time_left <= 0:
            self.app.after(0, self.on_timer_complete)

    def on_timer_complete(self):
        self.is_running = False
        self.app.btn_start.config(text='▶')
        self.app.timer_display.config(fg=COLORS['fg'])
        self.app.timer_ring.config(fg=COLORS['border'])

        # 弹窗通知
        msg = '时间到！该休息了' if self.current_mode == 'work' else '休息结束！继续工作'
        self.app.show_notification(msg)

        # 更新计数
        if self.current_mode == 'work':
            self.pomodoro_count += 1
            self.app.pomodoro_count.config(text=f'🍅 × {self.pomodoro_count}')

        # 自动切换模式
        if self.current_mode == 'work':
            self.current_mode = 'long' if self.pomodoro_count % 4 == 0 else 'short'
        else:
            self.current_mode = 'work'

        self.time_left = self.get_duration(self.current_mode)
        self.update_mode_tabs()
        self.update_display()
        self.update_ring()

    def update_display(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.app.timer_display.config(text=f'{minutes:02d}:{seconds:02d}')

    def update_mode_tabs(self):
        for mode, tab in self.app.mode_tabs.items():
            tab.config(fg=COLORS['fg'] if mode == self.current_mode else COLORS['inactive'])

    def update_ring(self):
        total = self.get_duration(self.current_mode)
        progress = self.time_left / total
        angle = 360 * progress
        self.app.canvas.itemconfig(self.app.ring_arc, extent=angle)


# ===================== 界面 =====================
class PomodoroApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('番茄钟')
        self.root.configure(bg=COLORS['bg'])
        self.root.geometry('320x420')
        self.root.resizable(False, False)

        # 居中
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 320) // 2
        y = (self.root.winfo_screenheight() - 420) // 2
        self.root.geometry(f'320x420+{x}+{y}')

        # 关闭按钮直接退出
        self.root.protocol('WM_DELETE_WINDOW', self.on_close)

        self.timer = PomodoroTimer(self)
        self.create_widgets()
        self.timer.update_display()
        self.timer.update_ring()

    def create_widgets(self):
        # 模式切换
        self.mode_tabs = {}
        tab_frame = tk.Frame(self.root, bg=COLORS['bg'])
        tab_frame.pack(pady=(20, 0))

        for mode, label in [('work', 'WORK'), ('short', 'SHORT BREAK'), ('long', 'LONG BREAK')]:
            btn = tk.Label(tab_frame, text=label, font=font.Font(size=10),
                          fg=COLORS['inactive'], bg=COLORS['bg'], cursor='hand')
            btn.pack(side='left', padx=10)
            btn.bind('<Button-1>', lambda e, m=mode: self.timer.switch_mode(m))
            self.mode_tabs[mode] = btn

        # 计时器区域
        self.timer_frame = tk.Frame(self.root, bg=COLORS['bg'])
        self.timer_frame.pack(expand=True)

        # 画布圆形
        self.canvas = tk.Canvas(self.timer_frame, width=220, height=220,
                                bg=COLORS['bg'], highlightthickness=0)
        self.canvas.pack()
        self.ring_arc = self.canvas.create_arc(10, 10, 210, 210,
                                               start=90, extent=0,
                                               outline=COLORS['accent'], width=6,
                                               style='arc')

        # 时间显示
        self.timer_display = tk.Label(self.timer_frame, text='25:00',
                                      font=font.Font(size=48, weight='light'),
                                      fg=COLORS['fg'], bg=COLORS['bg'])
        self.timer_display.place(relx=0.5, rely=0.5, anchor='center')

        # 控制按钮
        btn_frame = tk.Frame(self.root, bg=COLORS['bg'])
        btn_frame.pack(pady=20)

        self.btn_reset = tk.Button(btn_frame, text='↺', font=font.Font(size=18),
                                    width=3, height=1, bg=COLORS['border'],
                                    fg=COLORS['inactive'], bd=0, cursor='hand',
                                    command=self.timer.reset)
        self.btn_reset.pack(side='left', padx=15)

        self.btn_start = tk.Button(btn_frame, text='▶', font=font.Font(size=20),
                                   width=5, height=2, bg=COLORS['accent'],
                                   fg=COLORS['fg'], bd=0, cursor='hand',
                                   command=self.timer.start_pause)
        self.btn_start.pack(side='left', padx=15)

        # 番茄计数
        self.pomodoro_count = tk.Label(self.root, text='🍅 × 0',
                                       font=font.Font(size=12),
                                       fg=COLORS['inactive'], bg=COLORS['bg'])
        self.pomodoro_count.pack(pady=10)

    def show_notification(self, message):
        try:
            # Windows 通知
            if sys.platform == 'win32':
                from win10toast import ToastNotifier
                ToastNotifier().show_toast('番茄钟', message, duration=5)
            else:
                # 备用：弹窗
                popup = tk.Toplevel(self.root)
                popup.title('番茄钟')
                popup.configure(bg=COLORS['accent'])
                popup.geometry('250x80')
                popup.attributes('-topmost', True)
                label = tk.Label(popup, text=message, font=font.Font(size=14),
                                fg=COLORS['fg'], bg=COLORS['accent'])
                label.pack(expand=True, fill='both')
                popup.after(3000, popup.destroy)
        except:
            # 通知失败就用弹窗
            popup = tk.Toplevel(self.root)
            popup.title('番茄钟')
            popup.configure(bg=COLORS['accent'])
            popup.geometry('250x80')
            popup.attributes('-topmost', True)
            label = tk.Label(popup, text=message, font=font.Font(size=14),
                            fg=COLORS['fg'], bg=COLORS['accent'])
            label.pack(expand=True, fill='both')
            popup.after(3000, popup.destroy)

    def on_close(self):
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ===================== 入口 =====================
if __name__ == '__main__':
    app = PomodoroApp()
    app.run()
