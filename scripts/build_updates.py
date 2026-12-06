#!/usr/bin/env python3
"""Build data/updates.json and embed incremental logs into index.html from notes/."""

from __future__ import annotations

import hashlib
import json
import re
import tarfile
from datetime import datetime, timedelta, timezone
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
NOTES_DIR = ROOT / "notes"
OUTPUT_JSON = ROOT / "data" / "updates.json"

CST = timezone(timedelta(hours=8))

COMPANY_ALIASES = [
    (r"^(字节跳动|字节)", "字节跳动"),
    (r"^(阿里巴巴|阿里云|阿里|钉钉|淘天|蚂蚁集团|蚂蚁)", None),
    (r"^(京东科技|京东)", "京东"),
    (r"^(百度)", "百度"),
    (r"^(小红书)", "小红书"),
    (r"^(美团)", "美团"),
    (r"^(腾讯)", "腾讯"),
    (r"^(快手)", "快手"),
    (r"^(拼多多|pdd)", "拼多多"),
    (r"^(作业帮)", "作业帮"),
    (r"^(九坤投资|九坤)", "九坤投资"),
    (r"^(博世)", "博世"),
    (r"^(拓竹)", "拓竹"),
    (r"^(momenta)", "Momenta"),
    (r"^(虾皮|shopee)", "虾皮Shopee"),
]

AI_CHAT_TAIL_RE = re.compile(
    r"^(?:如果你[需要想要]|要不要我|需要我顺便|我可以(?:单独|再)把).*$"
)


def normalize_company(raw_name: str) -> str:
    """Normalize company prefixes to match canonical company names in index.html."""
    s = raw_name.strip()
    low = s.lower()
    if low.startswith(("阿里云", "阿里", "淘天", "钉钉")):
        return "阿里巴巴"
    if low.startswith("蚂蚁"):
        return "蚂蚁集团"
    for pattern, canonical in COMPANY_ALIASES:
        if canonical and re.match(pattern, s, re.I):
            return canonical
    return s[:20] or "未命名公司"


def detect_round(title: str) -> str:
    if re.search(r"笔试", title):
        return "笔试"
    if re.search(r"终面|hr面|\bhr\b", title, re.I):
        return "终面/HR"
    if re.search(r"三面", title):
        return "三面"
    if re.search(r"二面", title):
        return "二面"
    if re.search(r"一面", title):
        return "一面"
    return "技术面"


def detect_job_type(title: str) -> str:
    if re.search(r"实习", title):
        return "实习"
    if re.search(r"社招", title):
        return "社招"
    if re.search(r"校招|秋招|春招|应届", title):
        return "校招"
    return "未标注"


def extract_title_meta(raw_title: str, fallback_date: str | None = None) -> tuple[str, str, str, str, str]:
    """Extract (company, role, round, date, job_type) from a heading or doc title."""
    title = re.sub(r"\\([\\`*_{}\[\]()#+\-.!])", r"\1", raw_title).strip()
    date_m = re.search(r"(20\d{2}[-./]\d{1,2}[-./]\d{1,2})", title)
    if date_m:
        parts = re.split(r"[-./]", date_m.group(1))
        date_str = f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
        rest = title.replace(date_m.group(0), "").strip(" ·-—:：")
    else:
        date_str = fallback_date or datetime.now(CST).strftime("%Y-%m-%d")
        rest = title

    head_token = re.split(r"[\s·\-—/]+", rest)[0] if rest else title
    company = normalize_company(head_token)
    role = rest or title
    return company, role, detect_round(title), date_str, detect_job_type(title)


def load_embedded_bundle() -> tuple[list[str], list[str], list[str], set[str]]:
    """Load CATS, TAGS, CANONS and existing log signatures from index.html."""
    html = INDEX_HTML.read_text(encoding="utf-8")
    m = re.search(
        r'<script id="embedded-dataset" type="application/json">(.*?)</script>',
        html,
        re.S,
    )
    if not m:
        raise RuntimeError("Could not find #embedded-dataset in index.html")
    bundle = json.loads(m.group(1))
    sigs = {f"{l['d']}|{l['c']}|{l['r']}" for l in bundle.get("logs", [])}
    return bundle["cats"], bundle["tags"], bundle["canons"], sigs


def classify_question(
    text: str, cats: list[str], tags: list[str], canons: list[str]
) -> tuple[int, int, list[int]]:
    """Infer (canon_idx, cat_idx, tag_ids) from question text keywords."""
    q = text.lower()
    cat_idx_map = {name: i for i, name in enumerate(cats)}
    tag_idx_map = {name: i for i, name in enumerate(tags)}
    canon_idx_map = {name: i for i, name in enumerate(canons)}

    def has(*kws: str) -> bool:
        return any(k in q for k in kws)

    matched_tags: list[str] = []
    if has("rag", "agent", "llm", "mcp", "skill", "embedding", "向量", "大模型", "幻觉", "prompt", "rerank", "重排", "意图", "chunk", "langchain", "spring ai", "记忆", "多智能体", "ai编程", "ai工具", "cline", "codex", "sse"):
        matched_tags.append("AI / Agent")
    if has("mysql", "sql", "mvcc", "innodb", "b+树", "b加树", "索引", "事务", "隔离级别", "binlog", "redo", "undo", "回表", "canal", "分库分表", "for update", "数据表", "落库"):
        matched_tags.append("MySQL")
    if has("redis", "zset", "lua", "布隆过滤器", "缓存", "红黑树", "跳表", "redisson", "主从", "哨兵", "pubsub"):
        matched_tags.append("Redis")
    if has("java", "jvm", "hashmap", "concurrenthashmap", "spring", "bean", "ioc", "aop", "注解", "线程池", "forkjoin", "synchronized", "lock", "volatile", "cas", "threadlocal", "gc", "反射", "juc", "arrays"):
        matched_tags.append("Java 与并发")
    if has("golang", "gmp", "goroutine", "channel", "slice") or re.search(r"\bgo\b", q):
        matched_tags.append("Golang")
    if has("tcp", "udp", "http", "https", "websocket", "进程", "线程", "协程", "epoll", "linux", "docker", "k8s", "io", "c++", "unordered_map", "constexpr", "指针", "引用", "atomic"):
        matched_tags.append("网络与 OS")
    if has("mq", "rocketmq", "kafka", "rabbitmq", "秒杀", "限流", "分布式锁", "幂等", "压测", "qps", "tps", "消息堆积", "负载均衡", "准入", "批处理", "断点恢复", "对账", "责任链", "优惠券", "状态机", "熔断", "多实例", "集群"):
        matched_tags.append("系统设计与 MQ")
    if has("手撕", "手写", "算法", "笔试", "排序", "lru", "敏感词", "双指针", "复杂度", "弹幕", "代码题"):
        matched_tags.append("算法手撕")
    if not matched_tags:
        matched_tags.append("项目与综合")

    # Category inference
    if "算法手撕" in matched_tags:
        cat_name = "算法"
    elif "AI / Agent" in matched_tags and not has("秒杀", "rocketmq", "kafka", "mysql", "spring"):
        cat_name = "AI/Agent"
    elif has("设计", "秒杀", "高并发", "架构", "限流", "排查", "压测", "负载", "堆积", "宕机", "断点", "对账", "分库", "主从"):
        cat_name = "系统设计"
    elif "项目与综合" in matched_tags or has("自我介绍", "反问", "实习", "项目背景", "为什么", "收获", "亮点", "难点", "规划"):
        cat_name = "项目/综合"
    else:
        cat_name = "八股"

    # Canonical hotspot matching
    canon_idx = -1
    canon_rules = [
        ("手撕 LRU 缓存机制", has("lru")),
        ("Redis 缓存穿透 / 击穿 / 雪崩", has("穿透", "击穿", "雪崩", "布隆过滤器", "空值缓存")),
        ("Redis 与 MySQL 缓存一致性（含延迟双删）", has("缓存一致性", "延迟双删", "异步更新缓存") or (has("redis") and has("mysql", "db", "数据库") and has("一致"))),
        ("Redis 分布式锁与 Redisson 看门狗", has("分布式锁", "redisson")),
        ("Redis 持久化机制 (RDB 与 AOF)", has("rdb", "aof", "持久化")),
        ("Redis 常用数据结构与 ZSet 跳表底层", has("zset", "跳表") or (has("redis") and has("数据结构", "hash结构"))),
        ("Redis 集群架构（主从 / 哨兵 / Cluster）", has("redis") and has("主从", "哨兵", "集群", "cluster")),
        ("MySQL 索引底层原理与 B+ 树优势", has("b+树", "b加树", "回表", "聚簇索引") or (has("索引") and has("原理", "底层", "哪些"))),
        ("MySQL MVCC 原理与事务隔离级别", has("mvcc", "隔离级别", "幻读", "隔离性")),
        ("MySQL 慢 SQL 排查与索引失效场景", has("慢sql", "索引失效")),
        ("MySQL 三大日志 (redo log / undo log / binlog)", has("binlog", "redo log", "undo log")),
        ("Java HashMap / ConcurrentHashMap 底层与扩容", has("hashmap", "concurrenthashmap")),
        ("Java 线程池核心参数与工作流程", has("线程池", "forkjoinpool")),
        ("CAS 原理、ABA 问题与 volatile", has("volatile") or (has("cas") and not has("go"))),
        ("JVM 内存模型、垃圾回收 (GC) 与 OOM 排查", has("jvm", "full gc", "oom", "垃圾回收")),
        ("Spring IOC / AOP、Bean 生命周期与循环依赖", has("ioc", "aop", "bean", "spring boot", "spring容器", "切面")),
        ("Spring 事务 (@Transactional) 失效与传播机制", has("transactional") or (has("spring") and has("事务"))),
        ("HTTP / HTTPS 原理与版本演进 (1.1/2/3)", has("https", "sse", "websocket")),
        ("进程、线程与协程的区别", has("进程", "线程", "协程") and has("区别", "通信")),
        ("消息队列 (Kafka / RocketMQ / RabbitMQ) 可靠性与积压", has("rocketmq", "kafka", "mq") and has("重发", "重投", "堆积", "消费者", "队列", "幂等", "原理", "机制", "用法")),
        ("秒杀系统防超卖与高并发架构设计", has("秒杀", "预扣库存", "库存补偿", "超卖")),
        ("RAG 检索流程、文档分块与 Rerank 优化", has("rag", "向量检索", "chunk", "rerank", "双路召回", "多路检索")),
        ("MCP、Skill 与 Function Calling 对比与实践", has("mcp", "function calling") or (has("skill") and has("ai", "agent", "开发"))),
        ("AI Agent 架构 (ReAct / Plan) 与上下文记忆管理", has("多agent", "多智能体", "对话记忆", "记忆压缩", "agent")),
        ("Go 语言 GMP 调度模型与 Channel / Slice", has("gmp", "channel", "slice")),
        ("C++ 智能指针、多态与虚函数原理", has("c++") and has("指针", "constexpr", "unordered_map")),
        ("线上 CPU 飙高 / 接口超时排查思路", has("线上问题", "排查", "瓶颈") and has("线程", "死锁", "cpu", "超时")),
    ]
    for cname, cond in canon_rules:
        if cond and cname in canon_idx_map:
            canon_idx = canon_idx_map[cname]
            break

    tag_ids = [tag_idx_map[t] for t in matched_tags if t in tag_idx_map]
    return canon_idx, cat_idx_map.get(cat_name, 0), tag_ids


def extract_lake_questions(html_body: str) -> list[str]:
    """Parse Yuque lake HTML body into clean question/note lines."""
    tokens = re.split(r"(<[^>]+>)", html_body or "")
    items: list[tuple[str, int, str]] = []
    cur_tag: str | None = None
    cur_level = 0
    ul_level = 0
    buf: list[str] = []

    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("<"):
            low = tok.lower()
            m_ul = re.match(r"<ul\b[^>]*ne-level=[\"'](\d+)[\"']", low)
            if m_ul:
                ul_level = int(m_ul.group(1))
            elif low.startswith("<ul") or low.startswith("<ol"):
                if "ne-level" not in low:
                    ul_level = 0
            elif low.startswith("</ul>") or low.startswith("</ol>"):
                ul_level = 0
            elif re.match(r"<(h[1-4]|li|p)\b", low):
                tag_name = re.match(r"<(h[1-4]|li|p)\b", low).group(1)
                if cur_tag is None or (cur_tag != "li"):
                    cur_tag = tag_name
                    cur_level = ul_level if tag_name == "li" else 0
                    buf = []
            elif re.match(r"</(h[1-4]|li|p)>", low):
                end_name = re.match(r"</(h[1-4]|li|p)>", low).group(1)
                if cur_tag == end_name:
                    txt = re.sub(r"\s+", " ", "".join(buf)).strip()
                    if txt:
                        items.append((cur_tag, cur_level, txt))
                    cur_tag = None
                    buf = []
        else:
            if cur_tag is not None:
                from html import unescape
                buf.append(unescape(tok))

    merged: list[str] = []
    pending_subs: list[str] = []

    def flush_subs() -> None:
        if pending_subs and merged:
            stem = merged[-1].rstrip("：: ")
            merged[-1] = f"{stem}：{'；'.join(pending_subs)}"
            pending_subs.clear()

    for kind, level, txt in items:
        if kind in ("h1", "h2", "h3", "h4"):
            flush_subs()
            continue
        if AI_CHAT_TAIL_RE.match(txt):
            continue
        txt = re.sub(r"^\d+[.)、]\s*", "", txt).strip()
        if not txt or len(txt) < 2:
            continue
        if level > 0 and merged:
            pending_subs.append(txt.rstrip("；;"))
        else:
            flush_subs()
            merged.append(txt)
    flush_subs()
    return merged


def parse_lakebook(path: Path, cats: list[str], tags: list[str], canons: list[str]) -> list[dict]:
    logs: list[dict] = []
    with tarfile.open(path, "r:*") as tf:
        for member in tf.getmembers():
            if not member.isfile() or not member.name.endswith(".json") or member.name.endswith("$meta.json"):
                continue
            f = tf.extractfile(member)
            if not f:
                continue
            data = json.load(f)
            doc = data.get("doc", data)
            title = (doc.get("title") or "").strip()
            body = doc.get("body") or ""
            if not title or not body.strip():
                continue
            created = doc.get("created_at") or ""
            fallback_date = None
            if created:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(CST)
                fallback_date = dt.strftime("%Y-%m-%d")
            company, role, round_name, date_str, job_type = extract_title_meta(title, fallback_date)
            questions = extract_lake_questions(body)
            if not questions:
                continue
            sig_hash = hashlib.sha1(f"{date_str}|{company}|{role}".encode()).hexdigest()[:10]
            q_tuples = [[q, *classify_question(q, cats, tags, canons)] for q in questions]
            logs.append({
                "id": f"log-ext-{sig_hash}",
                "c": company,
                "r": role,
                "rd": round_name,
                "d": date_str,
                "jt": job_type,
                "src": path.name,
                "q": q_tuples,
            })
    return logs


def parse_markdown(path: Path, cats: list[str], tags: list[str], canons: list[str]) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    sections: list[dict] = []
    cur: dict | None = None
    cur_questions: list[str] = []

    def flush() -> None:
        if cur and cur_questions:
            cur["q"] = [[q, *classify_question(q, cats, tags, canons)] for q in cur_questions]
            sections.append(cur)

    for raw_line in lines:
        stripped = raw_line.strip()
        h1 = re.match(r"^#\s+(.+)$", stripped)
        if h1:
            flush()
            cur_questions = []
            company, role, round_name, date_str, job_type = extract_title_meta(h1.group(1))
            sig_hash = hashlib.sha1(f"{date_str}|{company}|{role}".encode()).hexdigest()[:10]
            cur = {
                "id": f"log-ext-{sig_hash}",
                "c": company,
                "r": role,
                "rd": round_name,
                "d": date_str,
                "jt": job_type,
                "src": path.name,
            }
        elif cur is not None and stripped:
            if stripped.startswith(("##", ">", "---")):
                continue
            qm = re.match(r"^(?:[-*+]|\d+[.)、])\s+(.+)$", stripped)
            q_text = qm.group(1) if qm else stripped
            q_text = re.sub(r"\\([\\`*_{}\[\]()#+\-.!])", r"\1", q_text).strip()
            if AI_CHAT_TAIL_RE.match(q_text):
                continue
            if len(q_text) >= 2:
                cur_questions.append(q_text)
    flush()
    return sections


def main() -> None:
    cats, tags, canons, existing_sigs = load_embedded_bundle()
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    collected: list[dict] = []
    seen_sigs = set(existing_sigs)

    if NOTES_DIR.exists():
        for file_path in sorted(NOTES_DIR.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() == ".md" and file_path.name.lower() != "readme.md":
                parsed = parse_markdown(file_path, cats, tags, canons)
            elif file_path.suffix.lower() == ".lakebook":
                parsed = parse_lakebook(file_path, cats, tags, canons)
            else:
                continue
            for log in parsed:
                sig = f"{log['d']}|{log['c']}|{log['r']}"
                if sig in seen_sigs:
                    continue
                seen_sigs.add(sig)
                collected.append(log)

    collected.sort(key=lambda x: x["d"], reverse=True)
    payload = {
        "generatedAt": datetime.now(CST).strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "logs": collected,
        "solutions": {},
    }
    payload_str = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    OUTPUT_JSON.write_text(payload_str, encoding="utf-8")
    print(f"Wrote {len(collected)} external logs to {OUTPUT_JSON.relative_to(ROOT)}")

    safe_embedded = payload_str.replace("</", "<\\/")
    html = INDEX_HTML.read_text(encoding="utf-8")
    tag_re = re.compile(
        r'(<script id="embedded-updates" type="application/json">)(.*?)(</script>)',
        re.S,
    )
    if tag_re.search(html):
        new_html = tag_re.sub(lambda m: m.group(1) + safe_embedded + m.group(3), html, count=1)
        INDEX_HTML.write_text(new_html, encoding="utf-8")
        print(f"Embedded {len(collected)} external logs into {INDEX_HTML.relative_to(ROOT)}")
    else:
        raise RuntimeError("Could not find #embedded-updates placeholder in index.html")


if __name__ == "__main__":
    main()
