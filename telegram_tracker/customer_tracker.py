#!/usr/bin/env python3
"""Analyze Telegram chat exports (HTML or JSON) and build a daily customer report.

Usage:
    python3 customer_tracker.py [input_dir] [-o report.md] [--json status.json] [--me NAME ...]
"""
import argparse
import json
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Optional

# (stage, keywords) — later stages win when several match.
STAGES = [
    ("初步接洽", ["介紹", "了解", "詢問", "諮詢", "合作", "hello", "你好"]),
    ("需求確認", ["需求", "規格", "功能", "確認", "demo", "測試", "api", "串接"]),
    ("提案", ["提案", "方案", "proposal", "簡報"]),
    ("報價", ["報價", "價格", "費用", "預算", "折扣", "議價", "quote"]),
    ("合約", ["合約", "簽約", "條款", "契約", "contract", "nda"]),
    ("成交", ["成交", "付款", "匯款", "下單", "訂單", "發票", "已簽"]),
    ("執行", ["上線", "進度", "交付", "驗收", "部署", "排程", "開工"]),
    ("售後", ["售後", "維修", "客訴", "退款", "保固", "問題回報", "故障"]),
]

DEPARTMENTS = {
    "法務": ["合約", "條款", "契約", "法務", "nda", "違約", "智財"],
    "財務": ["付款", "匯款", "發票", "請款", "帳款", "收據", "退款", "稅"],
    "技術": ["api", "bug", "錯誤", "串接", "系統", "技術", "部署", "故障", "壞掉"],
    "產品": ["功能", "規格", "需求", "客製", "roadmap", "介面"],
    "採購": ["採購", "供應", "訂單", "交期", "庫存", "料"],
    "客服": ["客訴", "投訴", "不滿", "抱怨", "售後", "維修", "保固"],
    "業務主管": ["折扣", "議價", "特價", "升級", "主管", "高層", "預算"],
}

BLOCKER_WORDS = ["卡住", "卡關", "問題", "無法", "失敗", "延遲", "等待", "尚未", "還沒", "不行", "錯誤", "bug", "不滿"]
URGENT_WORDS = ["急", "盡快", "今天", "明天", "asap", "馬上", "立刻", "截止"]
QUESTION_RE = re.compile(r"[?？]|請問|可以嗎|是否|能否|嗎")


@dataclass
class Message:
    sender: str
    text: str
    date: Optional[datetime]


@dataclass
class Customer:
    name: str
    source: str
    stage: str = "初步接洽"
    last_date: Optional[str] = None
    days_idle: Optional[int] = None
    last_sender: str = ""
    last_message: str = ""
    status: str = "正常"
    blockers: list = field(default_factory=list)
    departments: list = field(default_factory=list)
    next_step: str = ""
    priority: int = 0
    message_count: int = 0


def parse_date(value: Any) -> Optional[datetime]:
    if not value:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    text = str(value).strip()
    m = re.match(r"(\d{2}\.\d{2}\.\d{4} \d{2}:\d{2}:\d{2})(?: UTC([+-]\d{2}):?(\d{2}))?$", text)
    if m:  # Telegram HTML: "13.08.2026 10:35:00 UTC+08:00"
        dt = datetime.strptime(m.group(1), "%d.%m.%Y %H:%M:%S")
        if m.group(2):
            sign = -1 if m.group(2).startswith("-") else 1
            offset = timedelta(hours=abs(int(m.group(2))), minutes=int(m.group(3)))
            return dt.replace(tzinfo=timezone(sign * offset))
        return dt.replace(tzinfo=timezone.utc)
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


class TelegramHTMLParser(HTMLParser):
    """Reads messages from Telegram Desktop HTML exports.

    Message blocks contain several nested <div>s, so every <div> is depth-counted;
    a message (or captured field) ends only when its own opening div closes.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.messages: list = []
        self.chat_name = ""
        self.depth = 0            # global div depth
        self.msg_depth = None     # depth of the open message div
        self.cap = None           # "sender" | "text" | "chat"
        self.cap_depth = None
        self.msg: Optional[dict] = None
        self.in_header = False
        self.header_depth = None
        self.last_sender = "未知"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag == "br" and self.cap == "text":
            self.msg["text"] += "\n"
        if tag != "div":
            return
        self.depth += 1
        if self.msg is None:
            if "page_header" in classes and not self.chat_name:
                self.in_header, self.header_depth = True, self.depth
            elif self.in_header and "bold" in classes and self.cap is None:
                self.cap, self.cap_depth = "chat", self.depth
            elif "message" in classes and "service" not in classes:
                self.msg = {"sender": "", "text": "", "date": None}
                self.msg_depth = self.depth
            return
        if self.cap is not None:
            return
        if "from_name" in classes:
            self.cap, self.cap_depth = "sender", self.depth
        elif "text" in classes:
            self.cap, self.cap_depth = "text", self.depth
        elif "date" in classes and a.get("title"):
            self.msg["date"] = parse_date(a["title"])

    def handle_endtag(self, tag):
        if tag != "div":
            return
        if self.cap is not None and self.depth == self.cap_depth:
            self.cap = None
        if self.msg is not None and self.depth == self.msg_depth:
            text = re.sub(r"\s+", " ", self.msg["text"]).strip()
            sender = re.sub(r"\s+", " ", self.msg["sender"]).strip()
            if sender:
                self.last_sender = sender
            if text:
                self.messages.append(Message(sender or self.last_sender, text, self.msg["date"]))
            self.msg = self.msg_depth = None
        if self.in_header and self.depth == self.header_depth:
            self.in_header = False
        self.depth -= 1

    def handle_data(self, data):
        if self.cap == "chat":
            self.chat_name += data
        elif self.cap in ("sender", "text") and self.msg is not None:
            self.msg[self.cap] += data


def flatten_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(p if isinstance(p, str) else p.get("text", "") for p in value)
    return ""


def load_json(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    chats = [data] if "messages" in data else data.get("chats", {}).get("list", [])
    name = chats[0].get("name") if chats else None
    messages = []
    for chat in chats:
        for m in chat.get("messages", []):
            if m.get("type", "message") != "message":
                continue
            text = re.sub(r"\s+", " ", flatten_text(m.get("text"))).strip()
            if text:
                messages.append(Message(m.get("from") or "未知",
                                        text, parse_date(m.get("date_unixtime") or m.get("date"))))
    return name or path.stem, messages


def load_html(path: Path):
    p = TelegramHTMLParser()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    name = re.sub(r"\s+", " ", p.chat_name).strip() or path.parent.name or path.stem
    return name, p.messages


def load_chat(path: Path):
    name, messages = load_html(path) if path.suffix.lower() in (".html", ".htm") else load_json(path)
    floor = datetime.min.replace(tzinfo=timezone.utc)
    messages.sort(key=lambda m: m.date or floor)
    return name, messages


def hits(text: str, words) -> int:
    low = text.lower()
    return sum(1 for w in words if w in low)


def analyze(path: Path, now: datetime, me: list) -> Optional[Customer]:
    try:
        name, messages = load_chat(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"略過 {path}: {exc}")
        return None
    if not messages:
        print(f"略過 {path}: 沒有讀到訊息")
        return None

    recent = messages[-30:]
    blob = "\n".join(m.text for m in recent)
    last = messages[-1]
    c = Customer(name=name, source=str(path), message_count=len(messages))

    # Stage: the latest message that clearly belongs to a stage decides; else frequency.
    scores = {s: hits(blob, kw) for s, kw in STAGES}
    for m in reversed(recent[-5:]):
        found = [s for s, kw in STAGES if hits(m.text, kw)]
        if found:
            c.stage = found[-1]
            break
    else:
        c.stage = max(scores, key=lambda s: scores[s]) if any(scores.values()) else "初步接洽"

    c.last_message = last.text[:120]
    c.last_sender = last.sender
    if last.date:
        c.last_date = last.date.astimezone().strftime("%Y-%m-%d %H:%M")
        c.days_idle = max(0, (now - last.date).days)

    recent_text = "\n".join(m.text for m in recent[-8:])
    c.blockers = [m.text[:80] for m in recent[-8:] if hits(m.text, BLOCKER_WORDS)][-3:]
    c.departments = [d for d, kw in DEPARTMENTS.items() if hits(recent_text, kw)] or ["業務"]

    waiting_on_us = bool(me) and last.sender not in me
    asked = bool(QUESTION_RE.search(last.text))
    urgent = hits(recent_text, URGENT_WORDS) > 0

    if c.blockers:
        c.status = "卡關"
    elif c.days_idle is not None and c.days_idle >= 7:
        c.status = "逾期未跟進"
    elif waiting_on_us:
        c.status = "待我方回覆"
    else:
        c.status = "正常"

    if c.status == "卡關":
        c.next_step = f"先釐清卡關原因，並聯繫：{'、'.join(c.departments)}"
    elif c.status == "逾期未跟進":
        c.next_step = f"已 {c.days_idle} 天沒動靜，主動關心並確認「{c.stage}」是否還有進展"
    elif c.status == "待我方回覆" or asked:
        c.next_step = "客戶最後一則在等回覆，今天內回覆"
    else:
        c.next_step = f"持續推進「{c.stage}」，預約下次聯絡時間"

    c.priority = ((40 if c.status == "卡關" else 25 if c.status == "逾期未跟進" else 20 if c.status == "待我方回覆" else 0)
                  + (15 if urgent else 0) + (10 if asked else 0) + min(c.days_idle or 0, 14))
    return c


def render_markdown(customers: list, now: datetime) -> str:
    lines = [f"# 每日客戶進度報告 {now.astimezone().strftime('%Y-%m-%d %H:%M')}", "",
             f"客戶數：{len(customers)}　卡關：{sum(c.status == '卡關' for c in customers)}　"
             f"逾期：{sum(c.status == '逾期未跟進' for c in customers)}　"
             f"待回覆：{sum(c.status == '待我方回覆' for c in customers)}", ""]
    if not customers:
        return "\n".join(lines + ["目前沒有客戶資料，請把 Telegram 匯出檔放進 inbox/。"]) + "\n"
    lines += ["| 優先 | 客戶 | 階段 | 狀態 | 閒置天數 | 應找部門 |", "|---|---|---|---|---|---|"]
    for c in customers:
        idle = "-" if c.days_idle is None else c.days_idle
        lines.append(f"| {c.priority} | {c.name} | {c.stage} | {c.status} | {idle} | {'、'.join(c.departments)} |")
    for c in customers:
        lines += ["", f"## {c.name}", f"- 階段：{c.stage}　狀態：{c.status}",
                  f"- 最新動態（{c.last_date or '未知時間'}，{c.last_sender}）：{c.last_message}"]
        if c.blockers:
            lines.append("- 卡關原因：" + "；".join(c.blockers))
        lines += [f"- 下一步：{c.next_step}", f"- 應找：{'、'.join(c.departments)}"]
    return "\n".join(lines) + "\n"


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_dir", nargs="?", type=Path, default=here / "inbox")
    ap.add_argument("-o", "--output", type=Path, default=here / "outputs" / "daily_customer_report.md")
    ap.add_argument("--json", type=Path, default=here / "outputs" / "customer_status.json")
    ap.add_argument("--me", nargs="*", default=[], help="我方人員在 Telegram 的顯示名稱，用來判斷誰在等回覆")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    paths = sorted(p for p in args.input_dir.rglob("*") if p.suffix.lower() in (".json", ".html", ".htm"))
    customers = [c for p in paths if (c := analyze(p, now, args.me))]
    customers.sort(key=lambda c: c.priority, reverse=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_markdown(customers, now), encoding="utf-8")
    args.json.write_text(json.dumps([asdict(c) for c in customers], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已分析 {len(customers)} 位客戶 → {args.output}")


if __name__ == "__main__":
    main()
