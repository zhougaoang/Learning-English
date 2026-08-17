# -*- coding: utf-8 -*-
"""Ogden 850 词表工具:逐词校验 / 随机选词(供 ogden-practice skill 出题用)

用法:
  python check.py "I want a box"    逐词校验是否在 850 词表内,输出音标+中文
  python check.py --random          随机出一个词(含中文/音标/分类)
  python check.py --random pt       指定分类随机(gt/pt/op/qg/qo)
"""
import os
import random
import re
import sqlite3
import sys

# 优先用技能目录内的词表(自包含,便于分享);找不到则回退到旧路径
_DB_CANDIDATES = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "ogden850.db"),
    r"F:\STUDY  ENGLISH\ogden850.db",
]
DB = next((p for p in _DB_CANDIDATES if os.path.exists(p)), _DB_CANDIDATES[0])

# 语法功能词 / 10 个句式模板固定词:不在 850 词表内也算正常,不标超纲
FUNCTION_WORDS = {
    # 10 个句式模板词
    "am", "have", "want", "need", "like", "think", "know", "can", "will", "there", "is",
    # 代词 / 冠词 / 指示词
    "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "us", "them",
    "my", "your", "his", "her", "our", "their", "its",
    "a", "an", "the", "this", "that", "these", "those",
    # 助动词 / 情态动词 / 系动词
    "be", "been", "being", "was", "were", "are",
    "do", "does", "did",
    "would", "could", "shall", "should", "may", "might", "must",
    # 介词 / 连词 / 其他功能词
    "to", "of", "in", "on", "at", "for", "with", "from", "by", "about",
    "and", "or", "but", "not", "no", "yes", "as", "if", "when", "than",
}

# 强制 UTF-8 输出,避免 Windows 控制台 GBK 编码报错
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout = __import__("io").TextIOWrapper(
        sys.stdout.buffer, encoding="utf-8", errors="replace"
    )


def _conn():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def _write(s):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()


def lookup(word):
    con = _conn()
    row = con.execute(
        "SELECT word, zh, ipa_us, category FROM words WHERE lower(word) = lower(?)",
        (word,),
    ).fetchone()
    con.close()
    return row


def check_sentence(text):
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        _write("(未识别到英文单词)")
        return
    con = _conn()
    rows = {
        r["word"].lower(): r
        for r in con.execute("SELECT word, zh, ipa_us FROM words").fetchall()
    }
    con.close()
    for w in words:
        key = w.lower()
        if key in rows:
            r = rows[key]
            _write(f"[✓] {w}   {r['ipa_us'] or '-'}  {r['zh']}")
        elif key in FUNCTION_WORDS:
            _write(f"[·] {w}   (语法词/模板词,不算超纲)")
        else:
            _write(f"[⚠️] {w}   (不在 850 词表内)")


# op 分类中真正可作"动作/助动词"的词(原版 100 operations 里的动词部分),
# 出题时 --random op 只从这里选,避免抽到介词/连词/副词
OP_VERBS = {
    "come", "get", "give", "go", "keep", "let", "make", "put",
    "seem", "take", "say", "see", "send", "be", "do", "have",
}


def random_word(category=None):
    con = _conn()
    if category:
        if category not in ("gt", "pt", "op", "qg", "qo"):
            _write(f"未知分类: {category}(可用 gt/pt/op/qg/qo)")
            con.close()
            return
        if category == "op":
            # 只用 op 类里的动词,避免抽到介词/连词/副词
            ph = ",".join("?" * len(OP_VERBS))
            rows = con.execute(
                f"SELECT word, zh, ipa_us, category FROM words "
                f"WHERE category = 'op' AND lower(word) IN ({ph})",
                tuple(OP_VERBS),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT word, zh, ipa_us, category FROM words WHERE category = ?",
                (category,),
            ).fetchall()
    else:
        rows = con.execute(
            "SELECT word, zh, ipa_us, category FROM words"
        ).fetchall()
    con.close()
    if not rows:
        _write("(该分类无词)")
        return
    r = random.choice(rows)
    _write(f"{r['word']} | {r['zh']} | {r['ipa_us'] or '-'} | {r['category']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--random":
        random_word(args[1] if len(args) > 1 else None)
    else:
        check_sentence(" ".join(args))
