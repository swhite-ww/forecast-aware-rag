"""
query_rewriter.py
=====================
Advanced-RAG baseline (SystemBplus) 的 multi-query 改写模块。

设计口径:
- 改写模型 = DeepSeek-V3, 与生成端同源。用第三方模型会往 B+ 里塞新的混淆变量
  ("B+ 的强度来自改写技术还是来自更强的模型")。
- temperature=0.0 + 结果落盘缓存。多种子实验时改写固定不变, 只让生成端变动,
  否则方差来源混杂 -> 无法归因。
- 改写 prompt 里给出语料描述(静态景点介绍库)。这是通用 advanced RAG 的标准做法,
  且方向是把 baseline 调【强】, 不构成不公平。
- 解析失败默认 raise(R6 纪律: 严禁静默降级)。strict=False 时降级为只用原 query,
  但打印醒目告警且在 stats 里计数。

缓存键 = sha1(model | n_variants | PROMPT_VERSION | query)。
改 prompt 必须同时改 PROMPT_VERSION, 否则会读到旧缓存 —— 这是最容易踩的坑。
"""
import os
import json
import hashlib

from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, DATA_DIR

PROMPT_VERSION = "bplus_mq_v1"
CACHE_PATH = os.path.join(DATA_DIR, "cache", "query_rewrites.json")

REWRITE_SYSTEM = """你是检索查询改写助手。目标知识库只包含广西桂林市、北海市、南宁市的\
静态景点介绍(景点名称、地理位置、历史、玩法、特色), 不包含任何时间敏感信息、\
客流数据或价格数据。

请把用户的原始问题改写成 {n} 条不同的检索查询, 用于在该知识库中扩大召回。要求:
1. 每条聚焦一个不同的检索角度(如具体景点、活动类型、出行人群、地理区域)
2. 使用知识库中可能出现的名词与表述, 不要照抄原问题
3. 每条 10-25 个汉字, 不要编号、不要解释
4. 只输出一个 JSON 数组, 形如 ["查询1", "查询2", "查询3"], 不要 markdown 代码块"""


class QueryRewriter:
    def __init__(self, n_variants=3, model=LLM_MODEL, temperature=0.0,
                 cache_path=CACHE_PATH, strict=True):
        from openai import OpenAI
        self.client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        self.model = model
        self.n_variants = n_variants
        self.temperature = temperature
        self.cache_path = cache_path
        self.strict = strict
        self.stats = {"hit": 0, "miss": 0, "parse_fail": 0, "api_fail": 0,
                      "multi_array": 0}
        self.multi_array_records = []
        self._cache = self._load_cache()

    # ---------- 缓存 ----------
    def _load_cache(self):
        if os.path.exists(self.cache_path):
            with open(self.cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_cache(self):
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump(self._cache, f, ensure_ascii=False, indent=2)

    def _key(self, query):
        raw = f"{self.model}|{self.n_variants}|{PROMPT_VERSION}|{query}"
        return hashlib.sha1(raw.encode("utf-8")).hexdigest()

    # ---------- 改写 ----------
    def _parse_original(self, text):
        t = text.strip()
        if t.startswith("```"):
            t = t.strip("`")
            if t.lower().startswith("json"):
                t = t[4:]
        s, e = t.find("["), t.rfind("]")
        if s == -1 or e == -1 or e < s:
            raise ValueError(f"未找到 JSON 数组: {text[:200]}")
        arr = json.loads(t[s:e + 1])
        variants = [str(x).strip() for x in arr if str(x).strip()]
        if not variants:
            raise ValueError("解析出空数组")
        return variants[:self.n_variants]

    def _parse(self, text):
        # 先完整保留原分支；只有原分支异常时才尝试全文多数组解析。
        try:
            return self._parse_original(text)
        except Exception as original_error:
            try:
                t = text.strip()
                if t.startswith("```") and t.endswith("```"):
                    t = t[3:-3].strip()
                    if t.lower().startswith("json"):
                        t = t[4:].strip()
                decoder = json.JSONDecoder()
                arrays, pos = [], 0
                while pos < len(t):
                    while pos < len(t) and t[pos].isspace():
                        pos += 1
                    if pos == len(t):
                        break
                    arr, pos = decoder.raw_decode(t, pos)
                    if not isinstance(arr, list) or not all(isinstance(x, str) for x in arr):
                        raise ValueError("多数组分支只接受字符串数组")
                    arrays.append(arr)
                    if pos < len(t) and not t[pos].isspace():
                        raise ValueError("数组之间须以空白分隔")
                if len(arrays) < 2:
                    raise ValueError("多数组分支至少需要两个数组")
                # 全文全部元素校验完成后再展平、截断，不能漏检尾部数组。
                variants = [x.strip() for arr in arrays for x in arr if x.strip()]
                if not variants:
                    raise ValueError("解析出空数组")
            except Exception:
                raise original_error
            self.stats["multi_array"] += 1
            return variants[:self.n_variants]

    def rewrite(self, query):
        """返回 [原始 query] + 改写变体。原始 query 永远在首位且永远参与检索。"""
        key = self._key(query)
        if key in self._cache:
            self.stats["hit"] += 1
            return [query] + self._cache[key]

        self.stats["miss"] += 1
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system",
                     "content": REWRITE_SYSTEM.replace("{n}", str(self.n_variants))},
                    {"role": "user", "content": query},
                ],
                temperature=self.temperature,
                max_tokens=300,
            )
            raw = resp.choices[0].message.content
        except Exception as e:
            self.stats["api_fail"] += 1
            msg = f"[rewriter] API 调用失败: {type(e).__name__}: {e} | query={query[:40]}"
            if self.strict:
                raise RuntimeError(msg)
            print("!! " + msg + " -> 降级为仅原 query")
            return [query]

        try:
            multi_before = self.stats["multi_array"]
            variants = self._parse(raw)
            if self.stats["multi_array"] > multi_before:
                self.multi_array_records.append({"query": query, "raw": raw})
        except Exception as e:
            self.stats["parse_fail"] += 1
            msg = (f"[rewriter] 解析失败: {type(e).__name__}: {e} | query={query[:40]}"
                   f" | raw={raw[:200]}")
            if self.strict:
                raise RuntimeError(msg)
            print("!! " + msg + " -> 降级为仅原 query")
            return [query]

        self._cache[key] = variants
        self._save_cache()
        return [query] + variants

    def report(self):
        return {**self.stats, "multi_array_records": list(self.multi_array_records)}
