import csv
import json
import os
import random
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any

@dataclass
class Word:
    word: str
    phonetic: str = ""
    meaning: str = ""
    example: str = ""
    difficulty: int = 1
    category: str = "四级"
    is_mastered: bool = False
    wrong_count: int = 0

@dataclass
class LearningProgress:
    total_words: int = 0
    mastered_words: int = 0
    wrong_words: int = 0
    today_practice: int = 0
    current_level: int = 1
    total_score: int = 0
    streak: int = 0
    last_practice_date: str = ""
    daily_goal: int = 20

@dataclass
class WrongWord:
    word: str
    phonetic: str
    meaning: str
    example: str
    difficulty: int
    category: str
    wrong_count: int
    first_wrong_date: str
    last_wrong_date: str

class DataManager:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        self.data_dir = data_dir
        self.words_file = os.path.join(data_dir, "words.json")
        self.progress_file = os.path.join(data_dir, "progress.json")
        self.wrong_words_file = os.path.join(data_dir, "wrong_words.json")
        
        self.words: List[Word] = []
        self.progress: LearningProgress = LearningProgress()
        self.wrong_words: Dict[str, WrongWord] = {}
        
        self._ensure_data_dir()
        self._load_data()
        self._check_today()
    
    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _check_today(self):
        today = datetime.now().strftime("%Y-%m-%d")
        if self.progress.last_practice_date != today:
            self.progress.today_practice = 0
            self.progress.streak = 0
            self._save_progress()
    
    def _load_data(self):
        if os.path.exists(self.words_file):
            with open(self.words_file, "r", encoding="utf-8") as f:
                words_data = json.load(f)
                self.words = [Word(**w) for w in words_data]
        
        if os.path.exists(self.progress_file):
            with open(self.progress_file, "r", encoding="utf-8") as f:
                progress_data = json.load(f)
                self.progress = LearningProgress(**progress_data)
        
        if os.path.exists(self.wrong_words_file):
            with open(self.wrong_words_file, "r", encoding="utf-8") as f:
                wrong_data = json.load(f)
                self.wrong_words = {k: WrongWord(**v) for k, v in wrong_data.items()}
    
    def _save_words(self):
        with open(self.words_file, "w", encoding="utf-8") as f:
            json.dump([asdict(w) for w in self.words], f, ensure_ascii=False, indent=2)
    
    def _save_progress(self):
        with open(self.progress_file, "w", encoding="utf-8") as f:
            json.dump(asdict(self.progress), f, ensure_ascii=False, indent=2)
    
    def _save_wrong_words(self):
        with open(self.wrong_words_file, "w", encoding="utf-8") as f:
            json.dump({k: asdict(v) for k, v in self.wrong_words.items()}, f, ensure_ascii=False, indent=2)
    
    FIELD_MAPPINGS = {
        "word": ["word", "单词", "英文单词", "词汇"],
        "phonetic": ["phonetic", "音标", "发音", "读音"],
        "meaning": ["meaning", "中文释义", "释义", "意思", "中文", "解释"],
        "example": ["example", "例句", "例子", "示例"],
        "difficulty": ["difficulty", "难度", "等级"],
        "category": ["category", "所属类别", "类别", "分类", "等级"]
    }
    
    @staticmethod
    def _clean_field_key(key: str) -> str:
        if key is None:
            return ""
        key = key.strip()
        key = key.lower()
        key = key.replace(" ", "").replace("\t", "")
        return key
    
    @classmethod
    def _match_field(cls, header: str, field_name: str) -> bool:
        clean_header = cls._clean_field_key(header)
        aliases = cls.FIELD_MAPPINGS.get(field_name, [field_name])
        for alias in aliases:
            clean_alias = cls._clean_field_key(alias)
            if clean_header == clean_alias:
                return True
            if clean_alias in clean_header or clean_header in clean_alias:
                return True
        return False
    
    @classmethod
    def _read_csv_with_encoding(cls, csv_path: str):
        encodings = ["utf-8-sig", "utf-8", "gbk", "gb2312", "gb18030", "cp1252"]
        last_error = None
        
        for encoding in encodings:
            try:
                with open(csv_path, "r", encoding=encoding) as f:
                    content = f.read()
                return content, encoding
            except UnicodeDecodeError as e:
                last_error = e
                continue
            except Exception as e:
                last_error = e
                continue
        
        raise last_error or Exception("无法识别文件编码，请确保文件为UTF-8或GBK编码")
    
    @classmethod
    def _parse_csv_rows(cls, content: str):
        import io
        
        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(content[:1024])
        except:
            dialect = csv.excel
        
        reader = csv.reader(io.StringIO(content), dialect=dialect)
        rows = list(reader)
        
        if not rows:
            return [], []
        
        headers = rows[0]
        data_rows = rows[1:]
        
        return headers, data_rows
    
    @classmethod
    def _get_field_from_row(cls, headers: List[str], row: List[str], field_name: str) -> str:
        for idx, header in enumerate(headers):
            if cls._match_field(header, field_name):
                if idx < len(row):
                    val = row[idx]
                    if val is not None:
                        return str(val).strip()
        return ""
    
    @classmethod
    def preview_csv(cls, csv_path: str) -> Dict[str, Any]:
        result = {
            "success": False,
            "error": None,
            "fields": [],
            "preview_rows": [],
            "total_rows": 0
        }
        
        try:
            content, encoding = cls._read_csv_with_encoding(csv_path)
            headers, data_rows = cls._parse_csv_rows(content)
            
            detected_fields = []
            for field_name in ["word", "phonetic", "meaning", "example", "difficulty", "category"]:
                for header in headers:
                    if cls._match_field(header, field_name):
                        detected_fields.append(field_name)
                        break
            
            result["fields"] = detected_fields
            result["total_rows"] = len(data_rows)
            
            preview_rows = []
            for row in data_rows[:5]:
                preview_data = {
                    "word": cls._get_field_from_row(headers, row, "word"),
                    "phonetic": cls._get_field_from_row(headers, row, "phonetic"),
                    "meaning": cls._get_field_from_row(headers, row, "meaning"),
                    "example": cls._get_field_from_row(headers, row, "example"),
                    "difficulty": cls._get_field_from_row(headers, row, "difficulty"),
                    "category": cls._get_field_from_row(headers, row, "category"),
                }
                preview_rows.append(preview_data)
            
            result["preview_rows"] = preview_rows
            result["success"] = True
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def import_csv(self, csv_path: str) -> tuple:
        imported_count = 0
        error_details = []
        existing_words = {w.word for w in self.words}
        
        try:
            content, encoding = self._read_csv_with_encoding(csv_path)
            headers, data_rows = self._parse_csv_rows(content)
            
            has_word_field = False
            for header in headers:
                if self._match_field(header, "word"):
                    has_word_field = True
                    break
            
            if not has_word_field:
                return 0, ["未找到单词列，请确保CSV包含'word'或'单词'列"]
            
            for row_num, row in enumerate(data_rows, start=2):
                try:
                    if not row or all(not cell.strip() for cell in row):
                        continue
                    
                    word_text = self._get_field_from_row(headers, row, "word")
                    if not word_text:
                        error_details.append({
                            "row_num": row_num,
                            "error": "单词为空",
                            "row_data": row
                        })
                        continue
                    
                    if word_text in existing_words:
                        continue
                    
                    difficulty_str = self._get_field_from_row(headers, row, "difficulty")
                    try:
                        difficulty = int(difficulty_str) if difficulty_str else 1
                        if difficulty < 1 or difficulty > 5:
                            difficulty = 1
                    except (ValueError, TypeError):
                        difficulty = 1
                    
                    word = Word(
                        word=word_text,
                        phonetic=self._get_field_from_row(headers, row, "phonetic"),
                        meaning=self._get_field_from_row(headers, row, "meaning"),
                        example=self._get_field_from_row(headers, row, "example"),
                        difficulty=difficulty,
                        category=self._get_field_from_row(headers, row, "category") or "四级"
                    )
                    self.words.append(word)
                    existing_words.add(word_text)
                    imported_count += 1
                    
                except Exception as e:
                    error_details.append({
                        "row_num": row_num,
                        "error": str(e),
                        "row_data": row
                    })
                    
        except Exception as e:
            return 0, [f"文件读取错误：{str(e)}"]
        
        if imported_count > 0:
            self._save_words()
            self.progress.total_words = len(self.words)
            self.progress.mastered_words = len([w for w in self.words if w.is_mastered])
            self._save_progress()
        
        error_rows = []
        for err in error_details:
            error_rows.append(f"第 {err['row_num']} 行：{err['error']}")
        
        return imported_count, error_rows, error_details
    
    def export_error_rows(self, error_details: List[Dict], output_path: str):
        if not error_details:
            return False
        
        try:
            with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["行号", "错误信息", "原始数据"])
                
                for err in error_details:
                    row_data_str = " | ".join(str(c) for c in err.get("row_data", []))
                    writer.writerow([
                        err.get("row_num", ""),
                        err.get("error", ""),
                        row_data_str
                    ])
            return True
        except Exception:
            return False
    
    def set_daily_goal(self, goal: int):
        if goal >= 1 and goal <= 100:
            self.progress.daily_goal = goal
            self._save_progress()
            return True
        return False
    
    def get_daily_goal(self) -> int:
        return self.progress.daily_goal
    
    def get_words_for_level(self, level: int, count: int = 10) -> List[Word]:
        available_words = [w for w in self.words if not w.is_mastered]
        
        if len(available_words) < count:
            available_words = self.words.copy()
        
        random.shuffle(available_words)
        return available_words[:count]
    
    def get_wrong_words_for_practice(self, count: int = 10) -> List[Word]:
        wrong_word_list = list(self.wrong_words.values())
        random.shuffle(wrong_word_list)
        
        words = []
        for ww in wrong_word_list[:count]:
            word = Word(
                word=ww.word,
                phonetic=ww.phonetic,
                meaning=ww.meaning,
                example=ww.example,
                difficulty=ww.difficulty,
                category=ww.category,
                wrong_count=ww.wrong_count
            )
            words.append(word)
        
        return words
    
    def answer_correct(self, word: Word, score: int):
        word.is_mastered = True
        self.progress.mastered_words = len([w for w in self.words if w.is_mastered])
        self.progress.total_score += score
        self.progress.streak += 1
        self.progress.today_practice += 1
        self.progress.last_practice_date = datetime.now().strftime("%Y-%m-%d")
        
        if word.word in self.wrong_words:
            del self.wrong_words[word.word]
            self.progress.wrong_words = len(self.wrong_words)
        
        self._save_words()
        self._save_progress()
        self._save_wrong_words()
    
    def answer_wrong(self, word: Word):
        word.wrong_count += 1
        self.progress.streak = 0
        self.progress.today_practice += 1
        self.progress.last_practice_date = datetime.now().strftime("%Y-%m-%d")
        
        today = datetime.now().strftime("%Y-%m-%d")
        if word.word in self.wrong_words:
            self.wrong_words[word.word].wrong_count += 1
            self.wrong_words[word.word].last_wrong_date = today
        else:
            self.wrong_words[word.word] = WrongWord(
                word=word.word,
                phonetic=word.phonetic,
                meaning=word.meaning,
                example=word.example,
                difficulty=word.difficulty,
                category=word.category,
                wrong_count=1,
                first_wrong_date=today,
                last_wrong_date=today
            )
        
        self.progress.wrong_words = len(self.wrong_words)
        
        self._save_words()
        self._save_progress()
        self._save_wrong_words()
    
    def get_all_wrong_words(self) -> List[WrongWord]:
        return list(self.wrong_words.values())
    
    def clear_wrong_word(self, word_text: str):
        if word_text in self.wrong_words:
            del self.wrong_words[word_text]
            self.progress.wrong_words = len(self.wrong_words)
            self._save_progress()
            self._save_wrong_words()
    
    def get_progress(self) -> LearningProgress:
        return self.progress
    
    def get_total_words(self) -> int:
        return len(self.words)
    
    def has_words(self) -> bool:
        return len(self.words) > 0
    
    def get_all_meanings(self) -> List[str]:
        return [w.meaning for w in self.words]
