import csv
import json
import os
import random
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Dict, Optional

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
    
    def import_csv(self, csv_path: str) -> tuple:
        imported_count = 0
        error_rows = []
        existing_words = {w.word for w in self.words}
        
        field_mappings = {
            "word": ["word", "单词"],
            "phonetic": ["phonetic", "音标"],
            "meaning": ["meaning", "中文释义", "释义"],
            "example": ["example", "例句"],
            "difficulty": ["difficulty", "难度"],
            "category": ["category", "所属类别", "类别"]
        }
        
        def _clean_key(key: str) -> str:
            if key is None:
                return ""
            key = key.strip()
            key = key.encode('ascii', 'ignore').decode('ascii')
            key = ''.join(c for c in key if c.isprintable())
            return key.strip()
        
        def _is_empty_row(row: Dict) -> bool:
            if not row:
                return True
            for key, value in row.items():
                if value and str(value).strip():
                    return False
            return True
        
        def _get_field(row: Dict, field_name: str) -> str:
            if not row:
                return ""
            
            row_clean = {}
            for key, value in row.items():
                clean_key = _clean_key(key)
                if clean_key:
                    row_clean[clean_key] = value
            
            aliases = field_mappings.get(field_name, [field_name])
            for alias in aliases:
                if alias in row_clean:
                    val = row_clean[alias]
                    if val is not None:
                        return str(val).strip()
                
                for row_key in row_clean.keys():
                    if _clean_key(row_key) == _clean_key(alias):
                        val = row_clean[row_key]
                        if val is not None:
                            return str(val).strip()
            
            return ""
        
        try:
            with open(csv_path, "r", encoding="utf-8-sig") as f:
                content = f.read()
            
            import io
            reader = csv.DictReader(io.StringIO(content))
            
            actual_fields = []
            if reader.fieldnames:
                for fn in reader.fieldnames:
                    if fn is not None:
                        cleaned = _clean_key(fn)
                        if cleaned:
                            actual_fields.append(cleaned)
            
            for row_num, row in enumerate(reader, start=2):
                try:
                    if _is_empty_row(row):
                        continue
                    
                    word_text = _get_field(row, "word")
                    if not word_text:
                        error_rows.append(f"第 {row_num} 行：单词为空")
                        continue
                    if word_text in existing_words:
                        continue
                    
                    difficulty_str = _get_field(row, "difficulty")
                    try:
                        difficulty = int(difficulty_str) if difficulty_str else 1
                        if difficulty < 1 or difficulty > 5:
                            difficulty = 1
                    except (ValueError, TypeError):
                        difficulty = 1
                    
                    word = Word(
                        word=word_text,
                        phonetic=_get_field(row, "phonetic"),
                        meaning=_get_field(row, "meaning"),
                        example=_get_field(row, "example"),
                        difficulty=difficulty,
                        category=_get_field(row, "category") or "四级"
                    )
                    self.words.append(word)
                    existing_words.add(word_text)
                    imported_count += 1
                except Exception as e:
                    error_rows.append(f"第 {row_num} 行：{str(e)}")
        except Exception as e:
            error_rows.append(f"文件读取错误：{str(e)}")
        
        if imported_count > 0:
            self._save_words()
            self.progress.total_words = len(self.words)
            self._save_progress()
        
        return imported_count, error_rows
    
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
