import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Optional, List, Dict, Any
import random
import os

from models import DataManager, Word, WrongWord
from config import Colors, Fonts, Sizes, Levels, Messages


FIELD_NAMES_CN = {
    "word": "单词",
    "phonetic": "音标",
    "meaning": "中文释义",
    "example": "例句",
    "difficulty": "难度",
    "category": "类别"
}


class ImportPreviewDialog(ctk.CTkToplevel):
    def __init__(self, parent, preview_data: Dict, file_path: str, data_manager: DataManager, on_import_complete=None):
        super().__init__(parent)
        
        self.preview_data = preview_data
        self.file_path = file_path
        self.data_manager = data_manager
        self.on_import_complete = on_import_complete
        self.result = None
        
        self.title("导入预览")
        self.geometry("800x600")
        self.minsize(700, 500)
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def _create_ui(self):
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        title_frame = ctk.CTkFrame(main_frame, fg_color=Colors.PRIMARY, corner_radius=Sizes.CARD_RADIUS)
        title_frame.pack(fill="x", pady=(0, 15))
        
        title_inner = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_inner.pack(padx=20, pady=15)
        
        title_label = ctk.CTkLabel(
            title_inner,
            text="📋 导入预览",
            font=Fonts.LARGE,
            text_color="white"
        )
        title_label.pack(anchor="w")
        
        info_text = f"共检测到 {self.preview_data.get('total_rows', 0)} 条数据"
        detected_fields = self.preview_data.get('fields', [])
        if detected_fields:
            fields_text = "、".join([FIELD_NAMES_CN.get(f, f) for f in detected_fields])
            info_text += f" | 识别到字段：{fields_text}"
        
        info_label = ctk.CTkLabel(
            title_inner,
            text=info_text,
            font=Fonts.SMALL,
            text_color=Colors.PRIMARY_LIGHT
        )
        info_label.pack(anchor="w", pady=(5, 0))
        
        preview_frame = ctk.CTkFrame(main_frame, fg_color=Colors.BG_SECONDARY, corner_radius=Sizes.CARD_RADIUS)
        preview_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        preview_label = ctk.CTkLabel(
            preview_frame,
            text="前 5 条数据预览：",
            font=Fonts.MEDIUM,
            text_color=Colors.TEXT_PRIMARY
        )
        preview_label.pack(anchor="w", padx=20, pady=(15, 10))
        
        scroll_frame = ctk.CTkScrollableFrame(
            preview_frame,
            fg_color="transparent",
            corner_radius=0
        )
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        preview_rows = self.preview_data.get('preview_rows', [])
        if not preview_rows:
            empty_label = ctk.CTkLabel(
                scroll_frame,
                text="暂无预览数据",
                font=Fonts.NORMAL,
                text_color=Colors.TEXT_SECONDARY
            )
            empty_label.pack(pady=20)
        else:
            for idx, row_data in enumerate(preview_rows, 1):
                card = ctk.CTkFrame(
                    scroll_frame,
                    fg_color=Colors.BG_TERTIARY,
                    corner_radius=Sizes.CARD_RADIUS
                )
                card.pack(fill="x", pady=(0, 10))
                
                inner = ctk.CTkFrame(card, fg_color="transparent")
                inner.pack(padx=15, pady=12, fill="x")
                
                header_frame = ctk.CTkFrame(inner, fg_color="transparent")
                header_frame.pack(fill="x")
                
                num_frame = ctk.CTkFrame(
                    header_frame,
                    fg_color=Colors.BG_SECONDARY,
                    corner_radius=6
                )
                num_frame.pack(side="left", padx=(0, 10))
                
                num_label = ctk.CTkLabel(
                    num_frame,
                    text=f"第 {idx} 条",
                    font=Fonts.SMALL,
                    text_color=Colors.PRIMARY
                )
                num_label.pack(padx=8, pady=2)
                
                word_text = row_data.get('word', '')
                if word_text:
                    word_label = ctk.CTkLabel(
                        header_frame,
                        text=word_text,
                        font=Fonts.LARGE,
                        text_color=Colors.TEXT_PRIMARY
                    )
                    word_label.pack(side="left")
                
                right_info_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
                right_info_frame.pack(side="right")
                
                difficulty_text = row_data.get('difficulty', '')
                if difficulty_text:
                    diff_frame = ctk.CTkFrame(
                        right_info_frame,
                        fg_color=Colors.INFO,
                        corner_radius=4
                    )
                    diff_frame.pack(side="left", padx=(0, 8))
                    diff_label = ctk.CTkLabel(
                        diff_frame,
                        text=f"难度 {difficulty_text}",
                        font=Fonts.TINY,
                        text_color="white"
                    )
                    diff_label.pack(padx=6, pady=2)
                
                category_text = row_data.get('category', '')
                if category_text:
                    cat_frame = ctk.CTkFrame(
                        right_info_frame,
                        fg_color=Colors.SECONDARY,
                        corner_radius=4
                    )
                    cat_frame.pack(side="left")
                    cat_label = ctk.CTkLabel(
                        cat_frame,
                        text=category_text,
                        font=Fonts.TINY,
                        text_color="white"
                    )
                    cat_label.pack(padx=6, pady=2)
                
                details_frame = ctk.CTkFrame(inner, fg_color="transparent")
                details_frame.pack(fill="x", pady=(10, 0))
                
                meaning_text = row_data.get('meaning', '')
                if meaning_text:
                    meaning_label = ctk.CTkLabel(
                        details_frame,
                        text=f"释义：{meaning_text}",
                        font=Fonts.NORMAL,
                        text_color=Colors.TEXT_SECONDARY,
                        justify="left"
                    )
                    meaning_label.pack(anchor="w")
                
                phonetic_text = row_data.get('phonetic', '')
                if phonetic_text:
                    phonetic_label = ctk.CTkLabel(
                        details_frame,
                        text=f"音标：{phonetic_text}",
                        font=Fonts.SMALL,
                        text_color=Colors.TEXT_LIGHT,
                        justify="left"
                    )
                    phonetic_label.pack(anchor="w", pady=(4, 0))
                
                example_text = row_data.get('example', '')
                if example_text:
                    if len(example_text) > 50:
                        example_text = example_text[:47] + "..."
                    example_label = ctk.CTkLabel(
                        details_frame,
                        text=f"例句：{example_text}",
                        font=Fonts.SMALL,
                        text_color=Colors.TEXT_LIGHT,
                        justify="left",
                        wraplength=600
                    )
                    example_label.pack(anchor="w", pady=(4, 0))
        
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="取消",
            font=Fonts.MEDIUM,
            height=45,
            width=120,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BORDER,
            command=self._on_cancel
        )
        cancel_btn.pack(side="left")
        
        confirm_btn = ctk.CTkButton(
            button_frame,
            text="确认导入",
            font=Fonts.MEDIUM,
            height=45,
            width=120,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=self._on_confirm
        )
        confirm_btn.pack(side="right")
    
    def _on_cancel(self):
        self.result = False
        self.destroy()
    
    def _on_confirm(self):
        try:
            result = self.data_manager.import_csv(self.file_path)
            
            if len(result) == 3:
                count, error_rows, error_details = result
            else:
                count, error_rows = result
                error_details = []
            
            self.result = (count, error_rows, error_details)
            self.destroy()
            
            if self.on_import_complete:
                self.on_import_complete(count, error_rows, error_details)
                
        except Exception as e:
            messagebox.showerror("导入失败", Messages.IMPORT_ERROR.format(str(e)))
            self.result = False
            self.destroy()


class DailyGoalDialog(ctk.CTkToplevel):
    def __init__(self, parent, current_goal: int, on_save=None):
        super().__init__(parent)
        
        self.current_goal = current_goal
        self.on_save = on_save
        self.result = None
        
        self.title("设置每日学习目标")
        self.geometry("400x250")
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def _create_ui(self):
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        title_label = ctk.CTkLabel(
            main_frame,
            text="🎯 设置每日学习目标",
            font=Fonts.LARGE,
            text_color=Colors.TEXT_PRIMARY
        )
        title_label.pack(pady=(0, 20))
        
        desc_label = ctk.CTkLabel(
            main_frame,
            text="设置每天计划练习的单词数量",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        desc_label.pack(pady=(0, 20))
        
        input_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        input_frame.pack(fill="x", pady=(0, 20))
        
        input_frame.columnconfigure(0, weight=1)
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(2, weight=1)
        
        self.goal_var = ctk.StringVar(value=str(self.current_goal))
        
        minus_btn = ctk.CTkButton(
            input_frame,
            text="-",
            font=Fonts.HUGE,
            height=50,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BORDER,
            command=self._decrease
        )
        minus_btn.grid(row=0, column=0, padx=5, sticky="nsew")
        
        self.goal_entry = ctk.CTkEntry(
            input_frame,
            textvariable=self.goal_var,
            font=Fonts.BIG_TITLE,
            height=50,
            corner_radius=Sizes.INPUT_RADIUS,
            justify="center",
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY
        )
        self.goal_entry.grid(row=0, column=1, padx=5, sticky="nsew")
        
        plus_btn = ctk.CTkButton(
            input_frame,
            text="+",
            font=Fonts.HUGE,
            height=50,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BORDER,
            command=self._increase
        )
        plus_btn.grid(row=0, column=2, padx=5, sticky="nsew")
        
        unit_label = ctk.CTkLabel(
            main_frame,
            text="个单词/天",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        unit_label.pack(pady=(0, 20))
        
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="取消",
            font=Fonts.MEDIUM,
            height=40,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BORDER,
            command=self._on_cancel
        )
        cancel_btn.pack(side="left")
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="保存",
            font=Fonts.MEDIUM,
            height=40,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=self._on_save
        )
        save_btn.pack(side="right")
    
    def _decrease(self):
        try:
            val = int(self.goal_var.get())
            if val > 1:
                self.goal_var.set(str(val - 1))
        except ValueError:
            self.goal_var.set("20")
    
    def _increase(self):
        try:
            val = int(self.goal_var.get())
            if val < 100:
                self.goal_var.set(str(val + 1))
        except ValueError:
            self.goal_var.set("20")
    
    def _on_cancel(self):
        self.result = False
        self.destroy()
    
    def _on_save(self):
        try:
            goal = int(self.goal_var.get())
            if goal < 1 or goal > 100:
                messagebox.showwarning("提示", "请输入1-100之间的数字")
                return
            
            self.result = goal
            if self.on_save:
                self.on_save(goal)
            self.destroy()
        except ValueError:
            messagebox.showwarning("提示", "请输入有效的数字")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("四六级单词记忆闯关")
        self.geometry(f"{Sizes.WINDOW_WIDTH}x{Sizes.WINDOW_HEIGHT}")
        self.minsize(Sizes.WINDOW_WIDTH, Sizes.WINDOW_HEIGHT)
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.data_manager = DataManager()
        
        self.current_page = None
        self.sidebar_buttons: Dict[str, ctk.CTkButton] = {}
        
        self._create_sidebar()
        self._create_content_area()
        
        self.show_page("home")
    
    def _create_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=Sizes.SIDEBAR_WIDTH,
            corner_radius=0,
            fg_color=Colors.PRIMARY
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(pady=(40, 50), padx=20)
        
        logo_label = ctk.CTkLabel(
            logo_frame,
            text="📚",
            font=("Segoe UI Emoji", 40),
            text_color="white"
        )
        logo_label.pack()
        
        title_label = ctk.CTkLabel(
            logo_frame,
            text="四六级单词记忆",
            font=Fonts.LARGE,
            text_color="white"
        )
        title_label.pack(pady=(10, 2))
        
        subtitle_label = ctk.CTkLabel(
            logo_frame,
            text="闯关学习版",
            font=Fonts.TINY,
            text_color=Colors.PRIMARY_LIGHT
        )
        subtitle_label.pack()
        
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.pack(pady=0, padx=15, fill="x")
        
        nav_items = [
            ("home", "🏠", "首页"),
            ("game", "🎮", "闯关学习"),
            ("wrong", "📝", "错题本"),
        ]
        
        for page_id, icon, text in nav_items:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {text}",
                font=Fonts.NORMAL,
                height=50,
                corner_radius=Sizes.BUTTON_RADIUS,
                fg_color="transparent",
                text_color="white",
                hover_color=Colors.PRIMARY_DARK,
                anchor="w",
                command=lambda pid=page_id: self.show_page(pid)
            )
            btn.pack(pady=5, fill="x")
            self.sidebar_buttons[page_id] = btn
        
        bottom_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bottom_frame.pack(side="bottom", pady=30, padx=15, fill="x")
        
        import_btn = ctk.CTkButton(
            bottom_frame,
            text="📁 导入单词本",
            font=Fonts.NORMAL,
            height=45,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color="white",
            text_color=Colors.PRIMARY,
            hover_color=Colors.BG_TERTIARY,
            command=self._import_csv
        )
        import_btn.pack(fill="x")
    
    def _create_content_area(self):
        self.content_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_PRIMARY,
            corner_radius=0
        )
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        self.pages: Dict[str, ctk.CTkFrame] = {}
    
    def show_page(self, page_id: str):
        for pid, btn in self.sidebar_buttons.items():
            if pid == page_id:
                btn.configure(fg_color=Colors.PRIMARY_DARK)
            else:
                btn.configure(fg_color="transparent")
        
        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].pack_forget()
        
        if page_id not in self.pages:
            if page_id == "home":
                self.pages[page_id] = HomePage(self.content_frame, self.data_manager, self)
            elif page_id == "game":
                self.pages[page_id] = GamePage(self.content_frame, self.data_manager, self)
            elif page_id == "wrong":
                self.pages[page_id] = WrongPage(self.content_frame, self.data_manager, self)
        
        self.pages[page_id].pack(fill="both", expand=True)
        self.current_page = page_id
        
        if hasattr(self.pages[page_id], "refresh"):
            self.pages[page_id].refresh()
    
    def _import_csv(self):
        file_path = filedialog.askopenfilename(
            title="选择单词本文件",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            preview_data = DataManager.preview_csv(file_path)
            
            if not preview_data.get("success"):
                error_msg = preview_data.get("error", "无法读取文件")
                messagebox.showerror("预览失败", f"无法预览文件：{error_msg}")
                return
            
            if not preview_data.get("fields") or "word" not in preview_data.get("fields", []):
                messagebox.showwarning("警告", "未检测到单词列，请确保CSV包含'word'或'单词'列")
                return
            
            dialog = ImportPreviewDialog(
                self,
                preview_data,
                file_path,
                self.data_manager,
                on_import_complete=self._on_import_complete
            )
            self.wait_window(dialog)
            
        except Exception as e:
            messagebox.showerror("导入失败", Messages.IMPORT_ERROR.format(str(e)))
    
    def _on_import_complete(self, count: int, error_rows: List[str], error_details: List[Dict]):
        if error_rows:
            error_msg = "导入完成，但以下行有问题：\n\n"
            for err in error_rows[:10]:
                error_msg += f"• {err}\n"
            if len(error_rows) > 10:
                error_msg += f"\n... 还有 {len(error_rows) - 10} 个问题行"
            
            if count > 0:
                error_msg += f"\n\n成功导入 {count} 个单词"
                
                if error_details:
                    from tkinter import messagebox as mb
                    result = mb.askyesno("部分导入", error_msg + "\n\n是否导出错误行？")
                    if result:
                        self._export_error_rows(error_details)
                else:
                    messagebox.showwarning("部分导入", error_msg)
                    
                self._refresh_all_pages()
            else:
                if error_details:
                    result = messagebox.askyesno("导入失败", error_msg + "\n\n是否导出错误行？")
                    if result:
                        self._export_error_rows(error_details)
                else:
                    messagebox.showerror("导入失败", error_msg)
        elif count > 0:
            messagebox.showinfo("导入成功", Messages.IMPORT_SUCCESS.format(count))
            self._refresh_all_pages()
        else:
            messagebox.showinfo("提示", Messages.IMPORT_NO_NEW)
    
    def _export_error_rows(self, error_details: List[Dict]):
        if not error_details:
            return
        
        save_path = filedialog.asksaveasfilename(
            title="保存错误行文件",
            defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")],
            initialfile="import_errors.csv"
        )
        
        if save_path:
            success = self.data_manager.export_error_rows(error_details, save_path)
            if success:
                messagebox.showinfo("导出成功", f"错误行已导出到：\n{save_path}")
            else:
                messagebox.showerror("导出失败", "无法导出错误行")
    
    def _open_daily_goal_settings(self):
        current_goal = self.data_manager.get_daily_goal()
        
        def on_save(goal: int):
            self.data_manager.set_daily_goal(goal)
            self._refresh_all_pages()
            messagebox.showinfo("设置成功", f"每日学习目标已设置为 {goal} 个单词")
        
        dialog = DailyGoalDialog(self, current_goal, on_save=on_save)
        self.wait_window(dialog)
    
    def _refresh_all_pages(self):
        for page in self.pages.values():
            if hasattr(page, "refresh"):
                page.refresh()
    
    def refresh_home_page(self):
        if "home" in self.pages:
            self.pages["home"].refresh()
    
    def navigate_to(self, page_id: str):
        self.show_page(page_id)


class HomePage(ctk.CTkFrame):
    def __init__(self, parent, data_manager: DataManager, app: App):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY)
        
        self.data_manager = data_manager
        self.app = app
        
        self._create_ui()
    
    def _create_ui(self):
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        welcome_frame = ctk.CTkFrame(
            main_container,
            fg_color=Colors.PRIMARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        welcome_frame.pack(fill="x", pady=(0, 30))
        
        welcome_inner = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        welcome_inner.pack(padx=30, pady=25)
        
        title_label = ctk.CTkLabel(
            welcome_inner,
            text="欢迎回来！继续你的单词之旅",
            font=Fonts.HUGE,
            text_color="white"
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            welcome_inner,
            text="坚持学习，每天进步一点点",
            font=Fonts.SMALL,
            text_color=Colors.PRIMARY_LIGHT
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
        
        self.daily_goal_frame = ctk.CTkFrame(welcome_inner, fg_color="transparent")
        self.daily_goal_frame.pack(anchor="w", pady=(15, 0), fill="x")
        
        goal_left_frame = ctk.CTkFrame(self.daily_goal_frame, fg_color="transparent")
        goal_left_frame.pack(side="left", fill="x", expand=True)
        
        self.goal_progress_label = ctk.CTkLabel(
            goal_left_frame,
            text="今日目标：0 / 20",
            font=Fonts.MEDIUM,
            text_color="white"
        )
        self.goal_progress_label.pack(anchor="w")
        
        self.goal_progress_bar = ctk.CTkProgressBar(
            goal_left_frame,
            height=8,
            corner_radius=4,
            progress_color="white",
            fg_color=Colors.PRIMARY_DARK
        )
        self.goal_progress_bar.pack(anchor="w", fill="x", pady=(8, 0))
        self.goal_progress_bar.set(0)
        
        goal_btn_frame = ctk.CTkFrame(self.daily_goal_frame, fg_color="transparent")
        goal_btn_frame.pack(side="right")
        
        self.set_goal_btn = ctk.CTkButton(
            goal_btn_frame,
            text="⚙️ 设置目标",
            font=Fonts.SMALL,
            height=35,
            width=100,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color="white",
            text_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_LIGHT,
            command=self.app._open_daily_goal_settings
        )
        self.set_goal_btn.pack(side="right")
        
        stats_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 30))
        
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x")
        
        stats_grid.columnconfigure(0, weight=1)
        stats_grid.columnconfigure(1, weight=1)
        stats_grid.columnconfigure(2, weight=1)
        stats_grid.columnconfigure(3, weight=1)
        
        self.stats_cards = [
            ("总单词数", "📚", Colors.INFO, "total"),
            ("已掌握", "✅", Colors.SUCCESS, "mastered"),
            ("待复习", "📝", Colors.WARNING, "wrong"),
            ("今日练习", "🔥", Colors.PRIMARY, "today"),
        ]
        
        self.stat_labels = {}
        
        for idx, (title, icon, color, key) in enumerate(self.stats_cards):
            card = ctk.CTkFrame(
                stats_grid,
                fg_color=Colors.BG_SECONDARY,
                corner_radius=Sizes.CARD_RADIUS
            )
            card.grid(row=0, column=idx, padx=8 if idx > 0 else 0, sticky="nsew")
            
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=24, pady=24)
            
            icon_frame = ctk.CTkFrame(
                inner,
                fg_color=color,
                corner_radius=12,
                width=48,
                height=48
            )
            icon_frame.pack(anchor="w")
            icon_frame.pack_propagate(False)
            
            icon_label = ctk.CTkLabel(
                icon_frame,
                text=icon,
                font=("Segoe UI Emoji", 20),
                text_color="white"
            )
            icon_label.pack(expand=True)
            
            value_label = ctk.CTkLabel(
                inner,
                text="0",
                font=Fonts.BIG_TITLE,
                text_color=Colors.TEXT_PRIMARY
            )
            value_label.pack(anchor="w", pady=(16, 4))
            self.stat_labels[key] = value_label
            
            title_label = ctk.CTkLabel(
                inner,
                text=title,
                font=Fonts.SMALL,
                text_color=Colors.TEXT_SECONDARY
            )
            title_label.pack(anchor="w")
        
        action_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        action_frame.pack(fill="both", expand=True)
        
        action_frame.columnconfigure(0, weight=2)
        action_frame.columnconfigure(1, weight=1)
        
        start_card = ctk.CTkFrame(
            action_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        start_card.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        start_inner = ctk.CTkFrame(start_card, fg_color="transparent")
        start_inner.pack(padx=30, pady=30, fill="both", expand=True)
        
        start_title = ctk.CTkLabel(
            start_inner,
            text="开始闯关学习",
            font=Fonts.LARGE,
            text_color=Colors.TEXT_PRIMARY
        )
        start_title.pack(anchor="w")
        
        start_desc = ctk.CTkLabel(
            start_inner,
            text="每关随机抽取单词，答题解锁更多内容",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        start_desc.pack(anchor="w", pady=(8, 20))
        
        start_btn = ctk.CTkButton(
            start_inner,
            text="🎮 开始学习",
            font=Fonts.MEDIUM,
            height=50,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=lambda: self.app.navigate_to("game")
        )
        start_btn.pack(side="left")
        
        wrong_card = ctk.CTkFrame(
            action_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        wrong_card.grid(row=0, column=1, sticky="nsew")
        
        wrong_inner = ctk.CTkFrame(wrong_card, fg_color="transparent")
        wrong_inner.pack(padx=30, pady=30, fill="both", expand=True)
        
        wrong_title = ctk.CTkLabel(
            wrong_inner,
            text="复习错题",
            font=Fonts.LARGE,
            text_color=Colors.TEXT_PRIMARY
        )
        wrong_title.pack(anchor="w")
        
        wrong_desc = ctk.CTkLabel(
            wrong_inner,
            text="巩固错题，避免重复犯错",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        wrong_desc.pack(anchor="w", pady=(8, 20))
        
        wrong_btn = ctk.CTkButton(
            wrong_inner,
            text="📝 查看错题",
            font=Fonts.MEDIUM,
            height=50,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.WARNING,
            hover_color=Colors.WARNING_DARK,
            command=lambda: self.app.navigate_to("wrong")
        )
        wrong_btn.pack(side="left")
    
    def refresh(self):
        progress = self.data_manager.get_progress()
        
        self.stat_labels["total"].configure(text=str(progress.total_words))
        self.stat_labels["mastered"].configure(text=str(progress.mastered_words))
        self.stat_labels["wrong"].configure(text=str(progress.wrong_words))
        self.stat_labels["today"].configure(text=str(progress.today_practice))
        
        daily_goal = progress.daily_goal
        today_practice = progress.today_practice
        
        if daily_goal > 0:
            goal_progress = min(today_practice / daily_goal, 1.0)
        else:
            goal_progress = 0.0
        
        self.goal_progress_label.configure(
            text=f"今日目标：{today_practice} / {daily_goal}"
        )
        self.goal_progress_bar.set(goal_progress)
        
        if today_practice >= daily_goal:
            self.goal_progress_label.configure(text=f"🎉 今日目标已完成！{today_practice} / {daily_goal}")


class GamePage(ctk.CTkFrame):
    def __init__(self, parent, data_manager: DataManager, app: App):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY)
        
        self.data_manager = data_manager
        self.app = app
        
        self.current_words: List[Word] = []
        self.current_word_index = 0
        self.current_score = 0
        self.current_streak = 0
        self.is_practice_mode = False
        self.answered = False
        
        self._create_ui()
    
    def _create_ui(self):
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        back_btn = ctk.CTkButton(
            header_frame,
            text="← 返回首页",
            font=Fonts.NORMAL,
            height=40,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BG_TERTIARY,
            command=lambda: self.app.navigate_to("home")
        )
        back_btn.pack(side="left")
        
        self.level_label = ctk.CTkLabel(
            header_frame,
            text="第 1 关",
            font=Fonts.HUGE,
            text_color=Colors.TEXT_PRIMARY
        )
        self.level_label.pack(side="left", padx=30)
        
        stats_header_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        stats_header_frame.pack(side="right")
        
        score_frame = ctk.CTkFrame(stats_header_frame, fg_color="transparent")
        score_frame.pack(side="left", padx=20)
        
        score_title = ctk.CTkLabel(
            score_frame,
            text="分数",
            font=Fonts.TINY,
            text_color=Colors.TEXT_SECONDARY
        )
        score_title.pack(anchor="e")
        
        self.score_label = ctk.CTkLabel(
            score_frame,
            text="0",
            font=Fonts.LARGE,
            text_color=Colors.PRIMARY
        )
        self.score_label.pack(anchor="e")
        
        streak_frame = ctk.CTkFrame(stats_header_frame, fg_color="transparent")
        streak_frame.pack(side="left")
        
        streak_title = ctk.CTkLabel(
            streak_frame,
            text="连胜",
            font=Fonts.TINY,
            text_color=Colors.TEXT_SECONDARY
        )
        streak_title.pack(anchor="e")
        
        self.streak_label = ctk.CTkLabel(
            streak_frame,
            text="0",
            font=Fonts.LARGE,
            text_color=Colors.WARNING
        )
        self.streak_label.pack(anchor="e")
        
        self.progress_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=(0, 30))
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            height=8,
            corner_radius=4,
            progress_color=Colors.PRIMARY,
            fg_color=Colors.BORDER
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="0 / 10",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        self.progress_label.pack(anchor="e", pady=(5, 0))
        
        self.start_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        self.start_frame.pack(fill="both", expand=True)
        
        start_card = ctk.CTkFrame(
            self.start_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        start_card.pack(expand=True)
        
        start_inner = ctk.CTkFrame(start_card, fg_color="transparent")
        start_inner.pack(padx=80, pady=60)
        
        start_icon = ctk.CTkLabel(
            start_inner,
            text="🎮",
            font=("Segoe UI Emoji", 60)
        )
        start_icon.pack()
        
        start_title = ctk.CTkLabel(
            start_inner,
            text="准备好开始学习了吗？",
            font=Fonts.HUGE,
            text_color=Colors.TEXT_PRIMARY
        )
        start_title.pack(pady=(30, 10))
        
        start_desc = ctk.CTkLabel(
            start_inner,
            text="选择一种学习模式，开始你的单词闯关之旅",
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_SECONDARY
        )
        start_desc.pack(pady=(0, 40))
        
        btns_frame = ctk.CTkFrame(start_inner, fg_color="transparent")
        btns_frame.pack()
        
        normal_btn = ctk.CTkButton(
            btns_frame,
            text="🚀 普通模式",
            font=Fonts.MEDIUM,
            height=55,
            width=180,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=lambda: self.start_game(practice_mode=False)
        )
        normal_btn.pack(side="left", padx=10)
        
        review_btn = ctk.CTkButton(
            btns_frame,
            text="📝 错题复习",
            font=Fonts.MEDIUM,
            height=55,
            width=180,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.WARNING,
            hover_color=Colors.WARNING_DARK,
            command=lambda: self.start_game(practice_mode=True)
        )
        review_btn.pack(side="left", padx=10)
        
        self.game_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        
        self._create_question_card()
        
        self.result_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        
        result_card = ctk.CTkFrame(
            self.result_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        result_card.pack(expand=True)
        
        result_inner = ctk.CTkFrame(result_card, fg_color="transparent")
        result_inner.pack(padx=80, pady=60)
        
        self.result_icon = ctk.CTkLabel(
            result_inner,
            text="🎉",
            font=("Segoe UI Emoji", 60)
        )
        self.result_icon.pack()
        
        self.result_title = ctk.CTkLabel(
            result_inner,
            text="关卡完成！",
            font=Fonts.HUGE,
            text_color=Colors.TEXT_PRIMARY
        )
        self.result_title.pack(pady=(30, 10))
        
        self.result_score_label = ctk.CTkLabel(
            result_inner,
            text="获得 100 分",
            font=Fonts.LARGE,
            text_color=Colors.PRIMARY
        )
        self.result_score_label.pack(pady=(0, 40))
        
        result_btns_frame = ctk.CTkFrame(result_inner, fg_color="transparent")
        result_btns_frame.pack()
        
        continue_btn = ctk.CTkButton(
            result_btns_frame,
            text="继续下一关",
            font=Fonts.MEDIUM,
            height=50,
            width=160,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=lambda: self.start_game(practice_mode=self.is_practice_mode)
        )
        continue_btn.pack(side="left", padx=10)
        
        home_btn_result = ctk.CTkButton(
            result_btns_frame,
            text="返回首页",
            font=Fonts.MEDIUM,
            height=50,
            width=160,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BORDER,
            command=lambda: self.app.navigate_to("home")
        )
        home_btn_result.pack(side="left", padx=10)
    
    def _create_question_card(self):
        question_card = ctk.CTkFrame(
            self.game_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        question_card.pack(fill="both", expand=True)
        
        question_inner = ctk.CTkFrame(question_card, fg_color="transparent")
        question_inner.pack(padx=60, pady=50, fill="both", expand=True)
        
        self.feedback_frame = ctk.CTkFrame(question_inner, fg_color="transparent")
        self.feedback_frame.pack(fill="x", pady=(0, 20))
        
        self.feedback_label = ctk.CTkLabel(
            self.feedback_frame,
            text="",
            font=Fonts.LARGE,
            text_color=Colors.SUCCESS
        )
        self.feedback_label.pack(anchor="center")
        
        word_info_frame = ctk.CTkFrame(question_inner, fg_color="transparent")
        word_info_frame.pack(pady=(0, 40))
        
        self.word_label = ctk.CTkLabel(
            word_info_frame,
            text="",
            font=Fonts.BIG_TITLE,
            text_color=Colors.TEXT_PRIMARY
        )
        self.word_label.pack()
        
        self.phonetic_label = ctk.CTkLabel(
            word_info_frame,
            text="",
            font=Fonts.MEDIUM,
            text_color=Colors.TEXT_SECONDARY
        )
        self.phonetic_label.pack(pady=(8, 0))
        
        self.example_label = ctk.CTkLabel(
            word_info_frame,
            text="",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_LIGHT,
            wraplength=600
        )
        self.example_label.pack(pady=(15, 0))
        
        hint_label = ctk.CTkLabel(
            question_inner,
            text="选择正确的中文释义",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        hint_label.pack(pady=(0, 20))
        
        options_frame = ctk.CTkFrame(question_inner, fg_color="transparent")
        options_frame.pack(fill="x")
        
        options_frame.columnconfigure(0, weight=1)
        options_frame.columnconfigure(1, weight=1)
        
        self.option_buttons: List[ctk.CTkButton] = []
        
        for i in range(4):
            btn = ctk.CTkButton(
                options_frame,
                text="",
                font=Fonts.NORMAL,
                height=60,
                corner_radius=Sizes.BUTTON_RADIUS,
                fg_color=Colors.BG_TERTIARY,
                text_color=Colors.TEXT_PRIMARY,
                hover_color=Colors.PRIMARY_LIGHT,
                anchor="center",
                command=lambda idx=i: self.select_option(idx)
            )
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            self.option_buttons.append(btn)
        
        next_frame = ctk.CTkFrame(question_inner, fg_color="transparent")
        next_frame.pack(pady=(30, 0))
        
        self.next_btn = ctk.CTkButton(
            next_frame,
            text="下一题 →",
            font=Fonts.MEDIUM,
            height=50,
            width=150,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=self.next_question
        )
        self.next_btn.pack(side="right")
        self.next_btn.pack_forget()
    
    def start_game(self, practice_mode: bool = False):
        self.is_practice_mode = practice_mode
        
        if practice_mode:
            self.current_words = self.data_manager.get_wrong_words_for_practice(Levels.WORDS_PER_LEVEL)
            if not self.current_words:
                messagebox.showinfo("提示", Messages.NO_WRONG_WORDS)
                return
        else:
            if not self.data_manager.has_words():
                messagebox.showinfo("提示", Messages.NO_WORDS)
                return
            self.current_words = self.data_manager.get_words_for_level(
                self.data_manager.get_progress().current_level,
                Levels.WORDS_PER_LEVEL
            )
        
        self.current_word_index = 0
        self.current_score = 0
        self.current_streak = 0
        self.answered = False
        
        progress = self.data_manager.get_progress()
        self.level_label.configure(text=f"第 {progress.current_level} 关")
        self.score_label.configure(text="0")
        self.streak_label.configure(text="0")
        
        self.start_frame.pack_forget()
        self.result_frame.pack_forget()
        self.game_frame.pack(fill="both", expand=True)
        
        self.show_question()
    
    def show_question(self):
        if self.current_word_index >= len(self.current_words):
            self.show_result()
            return
        
        word = self.current_words[self.current_word_index]
        self.answered = False
        
        progress = (self.current_word_index + 1) / len(self.current_words)
        self.progress_bar.set(progress)
        self.progress_label.configure(text=f"{self.current_word_index + 1} / {len(self.current_words)}")
        
        self.word_label.configure(text=word.word)
        self.phonetic_label.configure(text=word.phonetic if word.phonetic else "")
        self.example_label.configure(text=word.example if word.example else "")
        
        self.feedback_label.configure(text="")
        
        correct_meaning = word.meaning
        all_meanings = self.data_manager.get_all_meanings()
        
        wrong_meanings = [m for m in all_meanings if m != correct_meaning]
        random.shuffle(wrong_meanings)
        
        options = [correct_meaning]
        options.extend(wrong_meanings[:3])
        random.shuffle(options)
        
        self.current_options = options
        self.correct_index = options.index(correct_meaning)
        
        for i, btn in enumerate(self.option_buttons):
            display_text = options[i]
            if len(display_text) > 25:
                display_text = display_text[:22] + "..."
            btn.configure(
                text=display_text,
                fg_color=Colors.BG_TERTIARY,
                text_color=Colors.TEXT_PRIMARY,
                state="normal"
            )
        
        self.next_btn.pack_forget()
    
    def select_option(self, index: int):
        if self.answered:
            return
        
        self.answered = True
        word = self.current_words[self.current_word_index]
        
        for btn in self.option_buttons:
            btn.configure(state="disabled")
        
        if index == self.correct_index:
            self.option_buttons[index].configure(
                fg_color=Colors.SUCCESS,
                text_color="white"
            )
            
            self.current_streak += 1
            score = Levels.get_score(self.current_streak)
            self.current_score += score
            
            self.data_manager.answer_correct(word, score)
            
            feedback_text = Messages.ANSWER_CORRECT
            if self.current_streak >= 3:
                feedback_text += f" 🔥 {Messages.ANSWER_STREAK.format(self.current_streak)}"
            
            self.feedback_label.configure(
                text=feedback_text,
                text_color=Colors.SUCCESS
            )
            
            self.score_label.configure(text=str(self.current_score))
            self.streak_label.configure(text=str(self.current_streak))
        else:
            self.option_buttons[index].configure(
                fg_color=Colors.DANGER,
                text_color="white"
            )
            self.option_buttons[self.correct_index].configure(
                fg_color=Colors.SUCCESS,
                text_color="white"
            )
            
            self.current_streak = 0
            self.data_manager.answer_wrong(word)
            
            correct_text = self.current_options[self.correct_index]
            if len(correct_text) > 15:
                correct_text = correct_text[:12] + "..."
            
            self.feedback_label.configure(
                text=f"{Messages.ANSWER_WRONG}，正确答案是：{correct_text}",
                text_color=Colors.DANGER
            )
            
            self.streak_label.configure(text="0")
        
        self.next_btn.pack(side="right")
        self.app.refresh_home_page()
    
    def next_question(self):
        self.current_word_index += 1
        self.show_question()
    
    def show_result(self):
        self.game_frame.pack_forget()
        self.result_frame.pack(fill="both", expand=True)
        
        self.result_score_label.configure(text=f"获得 {self.current_score} 分")
        
        progress = self.data_manager.get_progress()
        progress.current_level += 1
    
    def refresh(self):
        pass


class WrongPage(ctk.CTkFrame):
    def __init__(self, parent, data_manager: DataManager, app: App):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY)
        
        self.data_manager = data_manager
        self.app = app
        
        self._create_ui()
    
    def _create_ui(self):
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 30))
        
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📝 错题本",
            font=Fonts.HUGE,
            text_color=Colors.TEXT_PRIMARY
        )
        title_label.pack(anchor="w")
        
        desc_label = ctk.CTkLabel(
            title_frame,
            text="复习错题，巩固记忆",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        desc_label.pack(anchor="w", pady=(5, 0))
        
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
        practice_btn = ctk.CTkButton(
            actions_frame,
            text="🎮 开始复习",
            font=Fonts.MEDIUM,
            height=45,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.WARNING,
            hover_color=Colors.WARNING_DARK,
            command=self._start_practice
        )
        practice_btn.pack(side="right", padx=(10, 0))
        
        self.scroll_frame = ctk.CTkScrollableFrame(
            main_container,
            fg_color="transparent",
            corner_radius=Sizes.CARD_RADIUS
        )
        self.scroll_frame.pack(fill="both", expand=True)
        
        self.empty_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        
        empty_card = ctk.CTkFrame(
            self.empty_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Sizes.CARD_RADIUS
        )
        empty_card.pack(expand=True)
        
        empty_inner = ctk.CTkFrame(empty_card, fg_color="transparent")
        empty_inner.pack(padx=80, pady=60)
        
        empty_icon = ctk.CTkLabel(
            empty_inner,
            text="🎉",
            font=("Segoe UI Emoji", 60)
        )
        empty_icon.pack()
        
        empty_title = ctk.CTkLabel(
            empty_inner,
            text="太棒了！",
            font=Fonts.HUGE,
            text_color=Colors.TEXT_PRIMARY
        )
        empty_title.pack(pady=(30, 10))
        
        empty_desc = ctk.CTkLabel(
            empty_inner,
            text=Messages.NO_WRONG_WORDS,
            font=Fonts.NORMAL,
            text_color=Colors.TEXT_SECONDARY
        )
        empty_desc.pack(pady=(0, 30))
        
        go_study_btn = ctk.CTkButton(
            empty_inner,
            text="去学习新单词",
            font=Fonts.MEDIUM,
            height=50,
            corner_radius=Sizes.BUTTON_RADIUS,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=lambda: self.app.navigate_to("game")
        )
        go_study_btn.pack()
    
    def refresh(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        wrong_words = self.data_manager.get_all_wrong_words()
        
        if not wrong_words:
            self.scroll_frame.pack_forget()
            self.empty_frame.pack(fill="both", expand=True)
            return
        
        self.empty_frame.pack_forget()
        self.scroll_frame.pack(fill="both", expand=True)
        
        for ww in wrong_words:
            card = ctk.CTkFrame(
                self.scroll_frame,
                fg_color=Colors.BG_SECONDARY,
                corner_radius=Sizes.CARD_RADIUS
            )
            card.pack(fill="x", pady=(0, 15))
            
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=25, pady=20, fill="x")
            
            left_frame = ctk.CTkFrame(inner, fg_color="transparent")
            left_frame.pack(side="left", fill="x", expand=True)
            
            word_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
            word_frame.pack(anchor="w")
            
            word_label = ctk.CTkLabel(
                word_frame,
                text=ww.word,
                font=Fonts.LARGE,
                text_color=Colors.TEXT_PRIMARY
            )
            word_label.pack(side="left")
            
            if ww.phonetic:
                phonetic_label = ctk.CTkLabel(
                    word_frame,
                    text=f"  {ww.phonetic}",
                    font=Fonts.SMALL,
                    text_color=Colors.TEXT_SECONDARY
                )
                phonetic_label.pack(side="left")
            
            meaning_label = ctk.CTkLabel(
                left_frame,
                text=ww.meaning,
                font=Fonts.NORMAL,
                text_color=Colors.TEXT_SECONDARY
            )
            meaning_label.pack(anchor="w", pady=(8, 0))
            
            if ww.example:
                example_label = ctk.CTkLabel(
                    left_frame,
                    text=f"例句：{ww.example}",
                    font=Fonts.TINY,
                    text_color=Colors.TEXT_LIGHT,
                    wraplength=500
                )
                example_label.pack(anchor="w", pady=(8, 0))
            
            right_frame = ctk.CTkFrame(inner, fg_color="transparent")
            right_frame.pack(side="right", anchor="center")
            
            wrong_count_frame = ctk.CTkFrame(
                right_frame,
                fg_color=Colors.DANGER_LIGHT,
                corner_radius=8
            )
            wrong_count_frame.pack(side="left", padx=(0, 15))
            
            count_label = ctk.CTkLabel(
                wrong_count_frame,
                text=f"错误 {ww.wrong_count} 次",
                font=Fonts.SMALL,
                text_color="white"
            )
            count_label.pack(padx=12, pady=6)
            
            remove_btn = ctk.CTkButton(
                right_frame,
                text="移除",
                font=Fonts.SMALL,
                height=35,
                width=70,
                corner_radius=Sizes.BUTTON_RADIUS,
                fg_color=Colors.BG_TERTIARY,
                text_color=Colors.TEXT_SECONDARY,
                hover_color=Colors.BORDER,
                command=lambda word=ww.word: self._remove_wrong_word(word)
            )
            remove_btn.pack(side="left")
    
    def _remove_wrong_word(self, word_text: str):
        if messagebox.askyesno("确认", Messages.CONFIRM_CLEAR_WRONG):
            self.data_manager.clear_wrong_word(word_text)
            self.refresh()
            self.app.refresh_home_page()
    
    def _start_practice(self):
        self.app.navigate_to("game")
        if "game" in self.app.pages:
            self.app.pages["game"].start_game(practice_mode=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()
