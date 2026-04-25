class Colors:
    PRIMARY = "#6366F1"
    PRIMARY_LIGHT = "#818CF8"
    PRIMARY_DARK = "#4F46E5"
    
    SECONDARY = "#10B981"
    SECONDARY_LIGHT = "#34D399"
    SECONDARY_DARK = "#059669"
    
    DANGER = "#EF4444"
    DANGER_LIGHT = "#F87171"
    DANGER_DARK = "#DC2626"
    
    WARNING = "#F59E0B"
    WARNING_LIGHT = "#FBBF24"
    WARNING_DARK = "#D97706"
    
    BG_PRIMARY = "#F8FAFC"
    BG_SECONDARY = "#FFFFFF"
    BG_TERTIARY = "#F1F5F9"
    
    TEXT_PRIMARY = "#1E293B"
    TEXT_SECONDARY = "#64748B"
    TEXT_LIGHT = "#94A3B8"
    
    BORDER = "#E2E8F0"
    BORDER_LIGHT = "#F1F5F9"
    
    SUCCESS = "#10B981"
    ERROR = "#EF4444"
    INFO = "#3B82F6"

class Fonts:
    FAMILY = "Microsoft YaHei UI"
    
    TINY = ("Microsoft YaHei UI", 10)
    SMALL = ("Microsoft YaHei UI", 11)
    NORMAL = ("Microsoft YaHei UI", 12)
    MEDIUM = ("Microsoft YaHei UI", 14)
    LARGE = ("Microsoft YaHei UI", 16)
    HUGE = ("Microsoft YaHei UI", 20)
    TITLE = ("Microsoft YaHei UI", 24)
    BIG_TITLE = ("Microsoft YaHei UI", 32)

class Sizes:
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 800
    
    SIDEBAR_WIDTH = 240
    CONTENT_WIDTH = 960
    
    CARD_RADIUS = 16
    BUTTON_RADIUS = 12
    INPUT_RADIUS = 10
    
    PADDING_SMALL = 8
    PADDING = 16
    PADDING_LARGE = 24
    PADDING_XL = 32

class Levels:
    WORDS_PER_LEVEL = 10
    SCORE_PER_WORD = 10
    BONUS_STREAK_MULTIPLIER = 1.5
    
    @staticmethod
    def get_score(streak: int) -> int:
        base = Levels.SCORE_PER_WORD
        if streak >= 5:
            return int(base * Levels.BONUS_STREAK_MULTIPLIER)
        return base

class Messages:
    IMPORT_SUCCESS = "导入成功！共导入 {} 个单词"
    IMPORT_NO_NEW = "没有新单词需要导入"
    IMPORT_ERROR = "导入失败：{}"
    
    NO_WORDS = "暂无单词，请先导入单词本"
    NO_WRONG_WORDS = "暂无错题，继续加油！"
    
    ANSWER_CORRECT = "回答正确！"
    ANSWER_WRONG = "回答错误"
    ANSWER_STREAK = "连续答对 {} 题！"
    
    LEVEL_COMPLETE = "关卡完成！获得 {} 分"
    
    CONFIRM_CLEAR_WRONG = "确定要从错题本中移除这个单词吗？"
    CONFIRM_CLEAR_ALL_WRONG = "确定要清空错题本吗？"
