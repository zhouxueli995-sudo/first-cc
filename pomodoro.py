"""
简单番茄钟软件
使用 tkinter 实现桌面端番茄钟
"""
import tkinter as tk
from tkinter import messagebox
import time
import threading


class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("400x350")
        self.root.resizable(False, False)

        # 番茄钟设置
        self.work_time = 25 * 60  # 25分钟
        self.break_time = 5 * 60  # 5分钟
        self.remaining_time = self.work_time

        # 计时器状态
        self.is_running = False
        self.timer_thread = None
        self.stop_timer = False

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        # 标题
        title_label = tk.Label(
            self.root,
            text="番茄钟",
            font=("Microsoft YaHei", 24, "bold"),
            fg="#FF6B6B"
        )
        title_label.pack(pady=20)

        # 时间显示
        self.time_label = tk.Label(
            self.root,
            text=self.format_time(self.remaining_time),
            font=("Consolas", 48, "bold"),
            fg="#333333"
        )
        self.time_label.pack(pady=20)

        # 模式显示
        self.mode_label = tk.Label(
            self.root,
            text="工作模式",
            font=("Microsoft YaHei", 12),
            fg="#666666"
        )
        self.mode_label.pack(pady=5)

        # 按钮容器
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=30)

        # 开始/暂停按钮
        self.start_button = tk.Button(
            button_frame,
            text="开始",
            font=("Microsoft YaHei", 12),
            bg="#4CAF50",
            fg="white",
            width=10,
            height=2,
            command=self.toggle_timer,
            relief="flat",
            cursor="hand2"
        )
        self.start_button.pack(side=tk.LEFT, padx=10)

        # 重置按钮
        self.reset_button = tk.Button(
            button_frame,
            text="重置",
            font=("Microsoft YaHei", 12),
            bg="#f44336",
            fg="white",
            width=10,
            height=2,
            command=self.reset_timer,
            relief="flat",
            cursor="hand2"
        )
        self.reset_button.pack(side=tk.LEFT, padx=10)

        # 模式切换按钮
        self.mode_button = tk.Button(
            self.root,
            text="切换到休息模式",
            font=("Microsoft YaHei", 10),
            bg="#2196F3",
            fg="white",
            width=20,
            height=1,
            command=self.toggle_mode,
            relief="flat",
            cursor="hand2"
        )
        self.mode_button.pack(pady=10)

        # 状态栏
        self.status_label = tk.Label(
            self.root,
            text="准备就绪",
            font=("Microsoft YaHei", 10),
            fg="#999999"
        )
        self.status_label.pack(side=tk.BOTTOM, pady=10)

    def format_time(self, seconds):
        """将秒数格式化为 MM:SS"""
        minutes, seconds = divmod(int(seconds), 60)
        return f"{minutes:02d}:{seconds:02d}"

    def toggle_timer(self):
        """开始/暂停计时器"""
        if self.is_running:
            self.pause_timer()
        else:
            self.start_timer()

    def start_timer(self):
        """启动计时器"""
        self.is_running = True
        self.start_button.config(text="暂停", bg="#FF9800")
        self.status_label.config(text="计时中...")

        if self.timer_thread is None or not self.timer_thread.is_alive():
            self.stop_timer = False
            self.timer_thread = threading.Thread(target=self.run_timer)
            self.timer_thread.daemon = True
            self.timer_thread.start()

    def pause_timer(self):
        """暂停计时器"""
        self.is_running = False
        self.start_button.config(text="继续", bg="#4CAF50")
        self.status_label.config(text="已暂停")

    def reset_timer(self):
        """重置计时器"""
        self.is_running = False
        self.stop_timer = True

        # 根据当前模式重置时间
        if self.mode_label.cget("text") == "工作模式":
            self.remaining_time = self.work_time
        else:
            self.remaining_time = self.break_time

        self.time_label.config(text=self.format_time(self.remaining_time))
        self.start_button.config(text="开始", bg="#4CAF50")
        self.status_label.config(text="已重置")

        # 等待线程结束
        if self.timer_thread and self.timer_thread.is_alive():
            self.timer_thread.join(timeout=0.5)

    def toggle_mode(self):
        """切换工作/休息模式"""
        if self.is_running:
            if not messagebox.askyesno("确认", "计时中，确定要切换模式吗？"):
                return

        if self.mode_label.cget("text") == "工作模式":
            self.mode_label.config(text="休息模式", fg="#4CAF50")
            self.remaining_time = self.break_time
            self.mode_button.config(text="切换到工作模式")
            self.time_label.config(fg="#4CAF50")
        else:
            self.mode_label.config(text="工作模式", fg="#FF6B6B")
            self.remaining_time = self.work_time
            self.mode_button.config(text="切换到休息模式")
            self.time_label.config(fg="#333333")

        self.reset_timer()

    def run_timer(self):
        """计时器主循环"""
        while self.remaining_time > 0 and not self.stop_timer:
            time.sleep(1)
            if self.stop_timer:
                break

            self.remaining_time -= 1

            # 更新界面（在主线程中）
            self.root.after(0, self.update_time_display)

        # 计时结束
        if self.remaining_time <= 0 and not self.stop_timer:
            self.root.after(0, self.timer_complete)

    def update_time_display(self):
        """更新时间显示"""
        self.time_label.config(text=self.format_time(self.remaining_time))

    def timer_complete(self):
        """计时结束处理"""
        self.is_running = False
        self.start_button.config(text="开始", bg="#4CAF50")
        self.status_label.config(text="计时结束")

        # 播放提示音（Windows系统自带）
        self.root.bell()

        # 显示提示框
        mode = self.mode_label.cget("text")
        if mode == "工作模式":
            message = "专注时间结束！该休息一下了~"
        else:
            message = "休息时间结束！继续专注吧！"

        messagebox.showinfo("番茄钟", message)

        # 播放更多提示音
        for _ in range(2):
            self.root.bell()
            self.root.after(200)


def main():
    root = tk.Tk()
    app = PomodoroTimer(root)

    # 设置窗口居中
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()