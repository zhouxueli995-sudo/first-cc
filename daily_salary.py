"""
按日结算薪资计算器
每天上班打开查看今日赚取金额
"""
import tkinter as tk
from tkinter import font
import json
import os
from datetime import datetime, date


class DailySalaryTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("今日赚了多少钱？")
        self.root.geometry("420x520")
        self.root.resizable(False, False)
        self.root.overrideredirect(True)  # 无边框窗口
        self.root.attributes("-topmost", True)  # 始终置顶

        # 配色方案（蓝紫色渐变）
        self.bg_color = "#1a1a2e"
        self.card_bg = "#16213e"
        self.text_primary = "#ffffff"
        self.text_secondary = "#b8c5d6"
        self.accent_color = "#7c3aed"  # 紫色
        self.accent_light = "#a78bfa"
        self.green_color = "#10b981"  # 金色/绿色
        self.gold_color = "#fbbf24"
        self.border_color = "#2d3748"

        # 工资设置
        self.daily_salary_probation = 225.85  # 试用期日薪
        self.daily_salary_regular = 295.45    # 转正后日薪
        self.probation_end = date(2026, 5, 10)  # 转正日期
        self.start_use_date = date(2026, 5, 27) # 开始使用日期

        # 数据文件路径
        self.data_file = "salary_data.json"

        # 加载今日数据
        self.load_today_data()

        # 创建界面
        self.create_widgets()

        # 启动计时器
        self.start_timer()

    def create_widgets(self):
        # 主背景
        self.root.configure(bg=self.bg_color)

        # 创建带边框的主容器
        main_frame = tk.Frame(self.root, bg=self.bg_color, highlightbackground=self.border_color, highlightthickness=1)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 标题栏
        title_bar = tk.Frame(main_frame, bg=self.bg_color)
        title_bar.pack(fill=tk.X, pady=(10, 20))

        title_label = tk.Label(
            title_bar,
            text="今日赚了多少钱？",
            font=("Microsoft YaHei", 16, "bold"),
            bg=self.bg_color,
            fg=self.text_primary
        )
        title_label.pack(side=tk.LEFT, padx=20)

        # 退出按钮
        exit_btn = tk.Button(
            title_bar,
            text="×",
            font=("Microsoft YaHei", 14),
            bg=self.bg_color,
            fg=self.text_secondary,
            command=self.close_app,
            relief="flat",
            cursor="hand2",
            width=2
        )
        exit_btn.pack(side=tk.RIGHT, padx=10)

        # 日期显示
        today = datetime.now()
        date_str = today.strftime("%Y年%m月%d日 %A")
        date_label = tk.Label(
            main_frame,
            text=date_str,
            font=("Microsoft YaHei", 11),
            bg=self.bg_color,
            fg=self.text_secondary
        )
        date_label.pack(pady=(0, 25))

        # 核心卡片
        card = tk.Frame(main_frame, bg=self.card_bg, highlightbackground=self.accent_color, highlightthickness=1)
        card.pack(fill=tk.X, padx=20, pady=15)

        # 今日赚取金额
        tk.Label(
            card,
            text="今日已赚",
            font=("Microsoft YaHei", 10),
            bg=self.card_bg,
            fg=self.text_secondary
        ).pack(pady=(20, 5))

        self.salary_label = tk.Label(
            card,
            text="¥ 0.00",
            font=("Microsoft YaHei UI", 42, "bold"),
            bg=self.card_bg,
            fg=self.gold_color
        )
        self.salary_label.pack(pady=(0, 5))

        # 状态标签
        self.status_label = tk.Label(
            card,
            text="正在计时中...",
            font=("Microsoft YaHei", 9),
            bg=self.card_bg,
            fg=self.text_secondary
        )
        self.status_label.pack(pady=(0, 20))

        # 信息卡片
        info_frame = tk.Frame(main_frame, bg=self.bg_color)
        info_frame.pack(fill=tk.X, padx=20, pady=15)

        # 状态指示
        status_color = self.green_color if self.is_working else "#ef4444"
        self.working_label = tk.Label(
            info_frame,
            text=f"{'● 工作中' if self.is_working else '○ 已暂停'}",
            font=("Microsoft YaHei", 10, "bold"),
            bg=self.bg_color,
            fg=status_color
        )
        self.working_label.pack(side=tk.LEFT)

        # 工作时长
        self.work_time_label = tk.Label(
            info_frame,
            text=f"工作时长: {self.format_duration(self.total_seconds)}",
            font=("Microsoft YaHei", 10),
            bg=self.bg_color,
            fg=self.text_secondary
        )
        self.work_time_label.pack(side=tk.RIGHT)

        # 当日总薪资显示
        tk.Label(
            main_frame,
            text=f"全天预计: ¥ {self.daily_salary_probation if datetime.now().date() < self.probation_end else self.daily_salary_regular:.2f}",
            font=("Microsoft YaHei", 10),
            bg=self.bg_color,
            fg=self.text_secondary
        ).pack(pady=(15, 10))

        # 进度条背景
        progress_bg = tk.Frame(main_frame, bg=self.border_color, height=6)
        progress_bg.pack(fill=tk.X, padx=20, pady=(0, 20))

        # 进度条
        self.progress_bar = tk.Frame(progress_bg, bg=self.accent_color, height=6)
        self.progress_bar.pack(side=tk.LEFT)

        # 按钮区
        button_frame = tk.Frame(main_frame, bg=self.bg_color)
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        self.toggle_button = tk.Button(
            button_frame,
            text="暂停",
            font=("Microsoft YaHei", 10),
            bg=self.accent_color,
            fg=self.text_primary,
            command=self.toggle_work,
            relief="flat",
            cursor="hand2",
            padx=30,
            pady=10
        )
        self.toggle_button.pack(side=tk.LEFT)

        reset_button = tk.Button(
            button_frame,
            text="重置",
            font=("Microsoft YaHei", 10),
            bg=self.card_bg,
            fg=self.text_secondary,
            command=self.reset_day,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=10
        )
        reset_button.pack(side=tk.RIGHT)

        # 窗口拖拽
        self.root.bind("<Button-1>", self.start_drag)
        self.root.bind("<B1-Motion>", self.do_drag)

        # 记录窗口位置
        self.drag_start_x = 0
        self.drag_start_y = 0

    def start_drag(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def do_drag(self, event):
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def load_today_data(self):
        """加载今日数据"""
        today_str = datetime.now().strftime("%Y-%m-%d")

        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = {}

        # 检查是否是今天的数据
        if data.get("date") == today_str:
            self.total_seconds = data.get("total_seconds", 0)
            self.is_working = data.get("is_working", True)
        else:
            # 新的一天，重置数据
            self.total_seconds = 0
            self.is_working = True

    def save_data(self):
        """保存数据"""
        today_str = datetime.now().strftime("%Y-%m-%d")
        data = {
            "date": today_str,
            "total_seconds": self.total_seconds,
            "is_working": self.is_working
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_daily_salary(self):
        """获取当日日薪"""
        today = datetime.now().date()
        return self.daily_salary_probation if today < self.probation_end else self.daily_salary_regular

    def calculate_salary(self):
        """计算已赚取金额"""
        daily_salary = self.get_daily_salary()
        hours_per_day = 9  # 假设每天工作9小时
        seconds_per_day = hours_per_day * 3600
        return (self.total_seconds / seconds_per_day) * daily_salary

    def format_duration(self, seconds):
        """格式化时长"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def toggle_work(self):
        """切换工作状态"""
        self.is_working = not self.is_working
        self.toggle_button.config(text="继续" if not self.is_working else "暂停")
        status_color = self.green_color if self.is_working else "#ef4444"
        self.working_label.config(
            text=f"{'● 工作中' if self.is_working else '○ 已暂停'}",
            fg=status_color
        )
        self.status_label.config(
            text="正在计时中..." if self.is_working else "已暂停计时"
        )
        self.save_data()

    def reset_day(self):
        """重置当日数据"""
        import tkinter.messagebox as messagebox
        if messagebox.askyesno("确认", "确定要重置今日数据吗？"):
            self.total_seconds = 0
            self.is_working = True
            self.update_display()
            self.save_data()

    def update_display(self):
        """更新显示"""
        salary = self.calculate_salary()
        self.salary_label.config(text=f"¥ {salary:.2f}")
        self.work_time_label.config(text=f"工作时长: {self.format_duration(self.total_seconds)}")

        # 更新进度条
        hours_per_day = 9
        seconds_per_day = hours_per_day * 3600
        progress = min(100, (self.total_seconds / seconds_per_day) * 100)
        self.progress_bar.config(width=progress * 3.6)  # 卡片宽度约360px

    def start_timer(self):
        """启动计时器"""
        if self.is_working:
            self.total_seconds += 1
            self.update_display()
            self.save_data()

        self.root.after(1000, self.start_timer)

    def close_app(self):
        """关闭应用"""
        self.save_data()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = DailySalaryTracker(root)

    # 窗口居中显示在右上角
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = root.winfo_screenwidth() - width - 30
    y = 50
    root.geometry(f"+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()