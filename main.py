import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Optional, List, Dict, Any
import random
import os

from models import DataManager, Word, WrongWord
from config import Colors, Fonts, Sizes, Levels, Messages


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
            count, error_rows = self.data_manager.import_csv(file_path)
            
            if error_rows:
                error_msg = "导入完成，但以下行有问题：\n\n"
                for err in error_rows[:10]:
                    error_msg += f"• {err}\n"
                if len(error_rows) > 10:
                    error_msg += f"\n... 还有 {len(error_rows) - 10} 个问题行"
                
                if count > 0:
                    error_msg += f"\n\n成功导入 {count} 个单词"
                    messagebox.showwarning("部分导入", error_msg)
                    self._refresh_all_pages()
                else:
                    messagebox.showerror("导入失败", error_msg)
            elif count > 0:
                messagebox.showinfo("导入成功", Messages.IMPORT_SUCCESS.format(count))
                self._refresh_all_pages()
            else:
                messagebox.showinfo("提示", Messages.IMPORT_NO_NEW)
        except Exception as e:
            messagebox.showerror("导入失败", Messages.IMPORT_ERROR.format(str(e)))
    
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
