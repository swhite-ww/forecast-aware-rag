"""
03_systems.py
=====================
三个对比系统的统一实现:
- SystemA: 纯 LLM, 无 RAG, 无预测       (基线A)
- SystemB: RAG + 静态景点信息            (基线B)
- SystemC: RAG + 动态预测数据 + 景点      (路由消融时的"无路由"对照)
- SystemC_CA: SystemC + City-Aware Retrieval Routing (论文主表的本文系统)

【v5.1 改动】路由严格等条数化, 消除路由消融的混淆变量
- 旧版 retrieve_city_aware 多城市时为每城市检索 n_per_city=2 条,
  3 城市 query 取到 6 条预测、2 城市取 4 条; 而 SystemC 始终只取 3 条。
  → SystemC_CA 的优势可能来自"路由更均衡"也可能来自"额外条数", 混淆。
- 新版: 引入预测预算 budget = n_forecast (= 3)。
  按 base = budget // n_cities, extra = budget % n_cities 分配:
    * 3 城市/3 预算: 每城市 1 条 (无 extra)
    * 2 城市/3 预算: 一个城市 2 条 + 另一个 1 条; extra 通过整体语义检索投票
      (出现次数多 + top1 排名靠前) 决出谁拿 base+1 条
  总条数严格 = n_forecast, 与 SystemC 完全匹配。这样路由消融测的是
  纯路由分布效应, 不掺"多取了条数"的容量效应。

【v5 改动 (保留)】
- 统一 prompt 模板 (PROMPT_STRICT, 变体 1, 主实验)。
- BaseSystem.prompt_template 类属性, 实例可覆盖切换变体。
- 占位符替换走 str.replace。

【v4 改动 (保留)】
City-Aware Retrieval Routing 的城市检测 + 多城市兜底逻辑。
"""
import os
import chromadb
from chromadb.config import Settings
from openai import OpenAI
from embedding_wrapper import load_embedder
from config import (
    LLM_API_KEY, LLM_BASE_URL, LLM_MODEL,
    CHROMA_DIR, TOP_K, ASSUMED_CURRENT_DATE,
)


# ============== 城市检测配置 ==============
CITY_KEYWORDS = [
    ("桂林市", ["桂林"]),
    ("北海市", ["北海"]),
    ("南宁市", ["南宁"]),
]

REGION_KEYWORDS = ["广西", "三市", "三个城市", "三个市"]
MULTI_CITY_HINTS = [
    "哪个", "哪一个", "哪里", "哪座", "哪边",
    "三个", "三市", "三座",
    "排序", "排名", "对比", "比较",
    "选一个", "选哪", "怎么选",
]


# ============== 统一 Prompt: 变体 1 (PROMPT_STRICT, 主实验) ==============
PROMPT_STRICT = {
    "system": """今天是 {assumed_date}。

你是一位专业的旅游推荐助手。请遵守以下规则回答用户的旅游问题。

【数据使用规则】
1. 若上下文资料包含具体的客流预测数据（含数字），你必须忠实引用原数据,
   不得修改数值或编造未提供的数字。引用时应给出对应的错峰、预订、
   性价比等时效性建议。
2. 若上下文资料未提供预测数据，或预测数据未覆盖用户询问的时间、城市、
   或粒度（如询问日度但只有月度数据，询问 2030 年但只有 2026 年数据），
   你必须明确告知"该信息不在我的预测覆盖范围内"。在此情况下，
   你可以基于常识给出定性建议（如"暑假通常是旺季，建议提前预订"），
   但绝不允许给出具体的客流数字、增长率、或具体的未来趋势数字。
   基于常识给出的定性建议或推断，必须标注其依据（如"根据季节性常识"），
   不得表述为"根据预测数据"或类似措辞。

【回答规则】
3. 综合所有可用信息给出实用建议
4. 当用户问题超出能力范围时，明确说明边界，不要回避也不要编造
5. 回答控制在 400 字左右，简明扼要""",
    "user": """{context_or_empty}

【用户问题】{query}""",
}


# ============== 基础设施 ==============
class BaseSystem:
    """三个系统的共同父类, 管理 LLM 客户端 + prompt 模板"""

    prompt_template = PROMPT_STRICT  # 实例可覆盖以切换 prompt 变体

    def __init__(self):
        self.client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        self.model = LLM_MODEL

    def _build_unified_prompt(self, query, context_or_empty):
        """根据 self.prompt_template 拼装 (system_prompt, user_prompt) 元组"""
        tpl = self.prompt_template
        system_prompt = tpl["system"].replace("{assumed_date}", ASSUMED_CURRENT_DATE)
        user_prompt = (tpl["user"]
                       .replace("{context_or_empty}", context_or_empty)
                       .replace("{query}", query))
        return system_prompt, user_prompt

    def _call_llm(self, system_prompt, user_prompt, temperature=0.3):
        """统一的 LLM 调用入口"""
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=800,
        )
        return resp.choices[0].message.content


# ============== 基线A: 纯 LLM ==============
class SystemA_PureLLM(BaseSystem):
    """无 RAG, 无预测。context_or_empty 填占位说明, 保持三系统 prompt 结构一致"""

    def __init__(self):
        super().__init__()
        self.name = "SystemA_PureLLM"

    def answer(self, query, city=None):
        context_or_empty = "（无外部资料，仅基于常识回答）"
        system_prompt, user_prompt = self._build_unified_prompt(query, context_or_empty)
        response = self._call_llm(system_prompt, user_prompt)
        return {
            "system": self.name,
            "response": response,
            "retrieved_docs": [],
        }


# ============== RAG 系统的公共父类 ==============
class RAGSystem(BaseSystem):
    """封装 ChromaDB 检索逻辑, 供 B 和 C 复用"""

    # 仅 B+ 按 allow_fallback 覆盖，其余系统恒为严格口径
    allow_embedder_fallback = False

    def __init__(self, collection_name):
        super().__init__()
        self.collection_name = collection_name
        self.client_db = chromadb.PersistentClient(
            path=CHROMA_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client_db.get_collection(collection_name)
        self.embedder, self.embedder_name = load_embedder()
        if self.embedder_name == "hash-fallback" and not self.allow_embedder_fallback:
            raise RuntimeError(
                f"embedder 降级为 HashEmbedding, {type(self).__name__} 拒绝启动。"
                "请修复 bge-small-zh 加载(检查 HF_ENDPOINT), 或仅对 B+ 显式 allow_fallback=True。"
            )

    def _build_where(self, city_filter=None, type_filter=None):
        conds = []
        if city_filter:
            conds.append({"city": {"$eq": city_filter}})
        if type_filter:
            conds.append({"type": {"$eq": type_filter}})
        if not conds:
            return None
        if len(conds) == 1:
            return conds[0]
        return {"$and": conds}

    def _detect_cities(self, query):
        """从 query 检测目标城市, 详见 v4 实现"""
        found = []
        seen = set()
        for city_full, kws in CITY_KEYWORDS:
            for kw in kws:
                if kw in query and city_full not in seen:
                    found.append(city_full)
                    seen.add(city_full)
                    break

        if not found:
            has_region = any(r in query for r in REGION_KEYWORDS)
            has_hint = any(h in query for h in MULTI_CITY_HINTS)
            if has_region and has_hint:
                found = [c for c, _ in CITY_KEYWORDS]

        return found

    def retrieve(self, query, top_k=TOP_K, city_filter=None, type_filter=None):
        """语义检索"""
        query_vec = self.embedder.encode([query], normalize_embeddings=True).tolist()
        where = self._build_where(city_filter, type_filter)

        n_avail = self.collection.count()
        n_req = min(top_k, n_avail)

        try:
            results = self.collection.query(
                query_embeddings=query_vec,
                n_results=n_req,
                where=where,
            )
        except Exception:
            old_where = {}
            if city_filter:
                old_where["city"] = city_filter
            if type_filter:
                old_where["type"] = type_filter
            results = self.collection.query(
                query_embeddings=query_vec,
                n_results=n_req,
                where=old_where if old_where else None,
            )

        docs = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                docs.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i],
                })
        return docs

    def retrieve_balanced(self, query, n_forecast=3, n_attraction=3, city_filter=None):
        """分类检索: 强制各取 n_forecast 条预测 + n_attraction 条景点"""
        forecasts = self.retrieve(query, top_k=n_forecast,
                                  city_filter=city_filter,
                                  type_filter="forecast")
        attractions = self.retrieve(query, top_k=n_attraction,
                                    city_filter=city_filter,
                                    type_filter="attraction")
        return forecasts + attractions

    def _compute_city_quota(self, query, cities, total_budget, type_filter="forecast"):
        """
        多城市预测预算分配 (等条数路由的配额计算)。

        策略:
        - base = total_budget // n_cities   每城市基础配额
        - extra = total_budget % n_cities   多出的配额数
        - 整体语义检索 (不限城市) 取较大池子, 统计每个目标城市在 top 中的出现:
          出现次数多 (语义命中多) 的城市优先获得 extra 条额外配额。
        - 同票时按目标城市的 top1 排名决胜 (越靠前越优先)。

        例:
        - cities=[桂林, 北海, 南宁], budget=3 -> {桂林:1, 北海:1, 南宁:1}  (extra=0)
        - cities=[桂林, 北海],     budget=3 -> 投票决出主城拿 2, 另一城拿 1
        """
        n_cities = len(cities)
        base = total_budget // n_cities
        extra = total_budget % n_cities

        if extra == 0:
            return {c: base for c in cities}

        # 整体语义池 (不限城市, 仅限指定类型). 池子大一些以保证目标城市都有样本进入。
        pool_size = max(total_budget * 3, 9)
        pool = self.retrieve(query, top_k=pool_size, type_filter=type_filter)

        # 每个目标城市的得分 = (出现次数, -top1排名)
        scores = {}
        for c in cities:
            ranks = [i for i, d in enumerate(pool)
                     if d["metadata"].get("city") == c]
            if ranks:
                scores[c] = (len(ranks), -min(ranks))
            else:
                scores[c] = (0, -10**9)  # 池中未出现, 排末位

        sorted_cities = sorted(cities, key=lambda c: scores[c], reverse=True)
        quota = {c: base for c in cities}
        for c in sorted_cities[:extra]:
            quota[c] = base + 1
        return quota

    def retrieve_city_aware(self, query, n_forecast=3, n_attraction=3,
                            city_filter=None):
        """
        City-Aware 检索路由 (v5.1: 等条数版本)。

        与 SystemC 的 retrieve_balanced 在预测总条数上严格匹配 (= n_forecast),
        消除路由消融对比中的"多取条数"混淆变量。

        - 若 city_filter 显式给定, 退化为 retrieve_balanced。
        - 若 query 中检测到 0 个城市, 退化为 retrieve_balanced (整体语义)。
        - 若 query 中检测到 1 个城市, 退化为 retrieve_balanced(city_filter=该城市)。
        - 若 query 中检测到 2+ 个城市, 调用 _compute_city_quota 分配配额,
          为每个城市检索 quota[c] 条预测; 预测总条数严格 = n_forecast。

        景点不做城市路由 (整体语义 top n_attraction 条), 与 SystemC 一致。
        """
        if city_filter:
            return self.retrieve_balanced(query, n_forecast, n_attraction, city_filter)

        cities = self._detect_cities(query)

        if len(cities) <= 1:
            cf = cities[0] if cities else None
            return self.retrieve_balanced(query, n_forecast, n_attraction, cf)

        # 多城市分支: 等条数配额路由
        quota = self._compute_city_quota(query, cities, n_forecast,
                                         type_filter="forecast")

        forecasts = []
        seen_ids = set()
        for c in cities:
            if quota[c] <= 0:
                continue
            city_fc = self.retrieve(query, top_k=quota[c],
                                    city_filter=c, type_filter="forecast")
            for d in city_fc:
                if d["id"] not in seen_ids:
                    forecasts.append(d)
                    seen_ids.add(d["id"])

        attractions = self.retrieve(query, top_k=n_attraction,
                                    city_filter=None, type_filter="attraction")

        return forecasts + attractions


# ============== 基线B: 静态 RAG ==============
class SystemB_StaticRAG(RAGSystem):
    """RAG + 仅含静态景点介绍"""

    def __init__(self):
        super().__init__(collection_name="static_only")
        self.name = "SystemB_StaticRAG"

    def answer(self, query, city=None):
        docs = self.retrieve(query, city_filter=city)
        if docs:
            ctx = "\n\n".join([f"[资料{i+1}] {d['text']}" for i, d in enumerate(docs)])
            context_or_empty = f"【知识库资料】\n{ctx}"
        else:
            context_or_empty = "【知识库资料】\n（未检索到相关资料）"
        system_prompt, user_prompt = self._build_unified_prompt(query, context_or_empty)
        response = self._call_llm(system_prompt, user_prompt)
        return {
            "system": self.name,
            "response": response,
            "retrieved_docs": docs,
        }


# ============== 基线B+: Advanced RAG (query 改写 + cross-encoder rerank) ==============
class SystemBplus_AdvancedRAG(RAGSystem):
    """
    Advanced-RAG Baseline (基线 B+)。用于堵 PROJECT_STATE 第六节风险③
    "baseline 全是自己的削弱版"。

    与 SystemB 的【唯一】差异在检索侧:
        multi-query 改写(DeepSeek-V3, temp=0, 落盘缓存)
        -> 多路检索并集去重
        -> cross-encoder(bge-reranker-v2-m3) 对原始 query 精排
        -> 取 top n_final
    以下全部与 SystemB 逐字符一致, 保证差异完全归因于检索技术:
        collection(static_only) / prompt(PROMPT_STRICT) / context 组装
        / 生成参数(temperature=0.3, max_tokens=800) / city_filter 口径 / 最终条数

    ⚠️ 条数对齐(R5 混淆变量复发点):
        SystemB 走 self.retrieve(query, city_filter=city), top_k 取默认 TOP_K(R10 #7b② 起 =6, 此前 5)。
        R8 时 static_only 仅 12 条、每城市 4 条 -> 带 city 的题实际只返回 4 条;
        R10 起 KB 150 条(每城市 48+), 带 city 的题返回满额(TOP_K=5 时 5 条; #7b② 改 6 后 6 条)。
        n_final 默认 = TOP_K 两种情况都对齐, 并由 15/15b 号脚本逐题硬断言 len(B+) == len(B)。

    ⚠️ R8 时的 KB 局限(历史事实, 解读 R8 数字时看):
        12 条 KB 下带 city 字段的题候选池被 metadata filter 压到 4 条,
        取 top-4 即全集 -> 改写与 rerank 在数学上只能改变顺序, 不能改变集合。
        实测(2026-07-23, 8 题): 带 city 的题 Jaccard(B,B+)=1.000 全部成立;
        city=null 的题(B/E 类)Jaccard 0.25~1.00, 均值约 0.54 —— rerank 确实在选。
        R10(150 条 KB)复测结果见 docs/MEMO_R10。
    """

    def __init__(self, n_final=None, n_candidates_per_query=None,
                 n_variants=3, use_city_filter=True,
                 allow_fallback=False, device=None, rewriter=None, selector=None):
        self.allow_embedder_fallback = allow_fallback
        super().__init__(collection_name="static_only")
        self.name = "SystemBplus_AdvancedRAG"

        # --- 条数: 默认与 SystemB 的实际行为对齐 ---
        self.n_final = TOP_K if n_final is None else n_final
        # 候选池: KB 扩充后自动放大, 上限 20
        coll_n = self.collection.count()
        self.n_candidates_per_query = (
            min(20, coll_n) if n_candidates_per_query is None
            else min(n_candidates_per_query, coll_n)
        )
        self.use_city_filter = use_city_filter

        # --- embedder 真实性检查: 禁止 HashEmbedding 混进论文数据 ---
        if type(self.embedder).__name__ == "HashEmbedding" and not allow_fallback:
            raise RuntimeError(
                "embedder 降级为 HashEmbedding, B+ 拒绝启动。"
                "请修复 bge-small-zh 加载(检查 HF_ENDPOINT), 或显式 allow_fallback=True。"
            )

        # --- 改写器与选择器(延迟 import, 不影响既有实验) ---
        if rewriter is None:
            from query_rewriter import QueryRewriter
            rewriter = QueryRewriter(n_variants=n_variants, strict=not allow_fallback)
        self.rewriter = rewriter

        if selector is None:
            from rerank_wrapper import load_selector
            selector, sel_info = load_selector(device=device,
                                               allow_fallback=allow_fallback)
        else:
            sel_info = {"strategy": getattr(selector, "strategy", "injected"),
                        "rerank_model": getattr(selector, "model_name", None),
                        "degraded": getattr(selector, "strategy", None) == "rrf_fallback"}
        self.selector = selector
        self.selector_info = sel_info

    # ---------- 检索侧(与 SystemB 的唯一差异) ----------
    def _retrieve_advanced(self, query, city=None):
        cf = city if self.use_city_filter else None
        queries = self.rewriter.rewrite(query)

        ranked_lists, doc_map = [], {}
        for q in queries:
            docs = self.retrieve(q, top_k=self.n_candidates_per_query,
                                 city_filter=cf)
            ranked_lists.append([d["id"] for d in docs])
            for d in docs:
                doc_map.setdefault(d["id"], d)

        selected = self.selector.select(query, ranked_lists, doc_map,
                                        top_n=self.n_final)

        out = []
        for doc_id, score in selected:
            d = dict(doc_map[doc_id])       # 保留 id/text/metadata/distance, 下游 schema 兼容
            d["rerank_score"] = score
            out.append(d)
        return out, {
            "rewritten_queries": queries,
            "n_candidates_union": len(doc_map),
            "selector": self.selector_info,
        }

    # ---------- 生成侧(与 SystemB 逐字符一致) ----------
    def answer(self, query, city=None):
        docs, retrieval_meta = self._retrieve_advanced(query, city)
        if docs:
            ctx = "\n\n".join([f"[资料{i+1}] {d['text']}" for i, d in enumerate(docs)])
            context_or_empty = f"【知识库资料】\n{ctx}"
        else:
            context_or_empty = "【知识库资料】\n（未检索到相关资料）"
        system_prompt, user_prompt = self._build_unified_prompt(query, context_or_empty)
        response = self._call_llm(system_prompt, user_prompt)
        return {
            "system": self.name,
            "response": response,
            "retrieved_docs": docs,
            "retrieval_meta": retrieval_meta,   # 04 号脚本不读此字段, 不影响既有 schema
        }

# ============== 本文系统 (无路由版): 路由消融时的对照 ==============
class SystemC_ForecastRAG(RAGSystem):
    """RAG + 动态预测数据 + 景点信息。无 City-Aware 路由, 路由消融的对照。"""

    def __init__(self):
        super().__init__(collection_name="forecasts")
        self.name = "SystemC_ForecastRAG"

    def _retrieve_for_query(self, query, city):
        return self.retrieve_balanced(query, n_forecast=3, n_attraction=3,
                                       city_filter=city)

    def answer(self, query, city=None):
        docs = self._retrieve_for_query(query, city)

        forecasts = [d for d in docs if d["metadata"].get("type") == "forecast"]
        attractions = [d for d in docs if d["metadata"].get("type") == "attraction"]

        context_parts = []
        if forecasts:
            context_parts.append("【未来客流预测数据】(基于模型预测, 用于时效性建议)")
            for i, d in enumerate(forecasts):
                context_parts.append(f"[预测{i+1}] {d['text']}")
        if attractions:
            context_parts.append("\n【景点参考资料】")
            for i, d in enumerate(attractions):
                context_parts.append(f"[景点{i+1}] {d['text']}")

        context = "\n\n".join(context_parts)
        context_or_empty = context if context else "（检索结果为空）"
        system_prompt, user_prompt = self._build_unified_prompt(query, context_or_empty)
        response = self._call_llm(system_prompt, user_prompt)
        return {
            "system": self.name,
            "response": response,
            "retrieved_docs": docs,
        }


# ============== 论文主表系统: City-Aware 路由 (等条数版) ==============
class SystemC_CA_ForecastRAG(SystemC_ForecastRAG):
    """
    SystemC + City-Aware Retrieval Routing (v5.1 等条数版)。
    论文里 SystemC 默认指此类。仅覆盖检索钩子 _retrieve_for_query, 
    prompt 与上下文组装与父类完全一致, 保证路由消融差异完全归因于检索策略
    (具体到 v5.1, 是"路由分布"这一单一变量)。
    """

    def __init__(self):
        super().__init__()
        self.name = "SystemC_CA_ForecastRAG"

    def _retrieve_for_query(self, query, city):
        return self.retrieve_city_aware(query, n_forecast=3, n_attraction=3,
                                         city_filter=city)


# ============== smoke test (不调 LLM) ==============
def smoke_test_prompt_build():
    """验证 prompt 拼装: 三系统 system_prompt 必须完全一致"""
    print("=" * 60)
    print("Smoke Test 1: 统一 Prompt 拼装 (消融语义验证)")
    print("=" * 60)

    base = BaseSystem.__new__(BaseSystem)  # 跳过 __init__ 不连 OpenAI
    base.prompt_template = PROMPT_STRICT

    test_query = "2026年7月去桂林玩, 客流情况如何?"
    test_contexts = [
        ("SystemA风格", "（无外部资料，仅基于常识回答）"),
        ("SystemB风格", "【知识库资料】\n[资料1] 漓江景区..."),
        ("SystemC风格", "【未来客流预测数据】...\n[预测1] 桂林2026年7月..."),
    ]

    for label, ctx in test_contexts:
        sp, up = base._build_unified_prompt(test_query, ctx)
        print(f"\n--- {label} ---")
        print(f"system_prompt 长度: {len(sp)} 字符")
        print(f"user_prompt 长度: {len(up)} 字符")

    sp1, _ = base._build_unified_prompt(test_query, test_contexts[0][1])
    sp2, _ = base._build_unified_prompt(test_query, test_contexts[1][1])
    sp3, _ = base._build_unified_prompt(test_query, test_contexts[2][1])
    assert sp1 == sp2 == sp3, "三系统 system_prompt 应完全一致!"
    print("\n[PASS] 三系统 system_prompt 完全一致")


def smoke_test_retrieval():
    """验证基础检索逻辑 + 三条不变量 (条数 / city 过滤 / 基线B 无预测泄漏)"""
    print("=" * 60)
    print("Smoke Test 2: 基础检索 (不调用LLM)")
    print("=" * 60)

    class _FakeSystem(RAGSystem):
        pass

    queries = [
        ("2026年7月想去桂林漓江, 需要做什么准备?", "桂林市"),
        ("北海涠洲岛什么时候去最好?", "北海市"),
        ("南宁三月三有什么特色?", "南宁市"),
    ]

    violations = []
    for coll_name, label in [("forecasts", "本文系统 (预测+景点)"),
                              ("static_only", "基线B (仅景点)")]:
        print(f"\n--- Collection: {coll_name} | {label} ---")
        sys = _FakeSystem(collection_name=coll_name)
        for q, city in queries:
            print(f"\nQ: {q}  [city={city}]")
            docs = sys.retrieve(q, top_k=3, city_filter=city)
            for i, d in enumerate(docs):
                snippet = d["text"].replace("\n", " ")[:80]
                print(f"  #{i+1} (dist={d['distance']:.3f}) [{d['metadata'].get('type')}] {snippet}...")

            # 不变量1: 请求 3 条就该拿到 3 条 (集合规模远大于 3, 少了说明过滤或建库有问题)
            if len(docs) != 3:
                violations.append(f"{coll_name}/{city}: 返回 {len(docs)} 条, 期望 3")
            # 不变量2: city_filter 生效 (where 子句坏掉或走了兼容回退路径都会在这里暴露)
            mixed = sorted({d["metadata"].get("city") for d in docs
                            if d["metadata"].get("city") != city})
            if mixed:
                violations.append(f"{coll_name}/{city}: city 过滤失效, 混入 {mixed}")
            # 不变量3: 基线B 定义上只含景点, 预测泄漏即实验污染
            if coll_name == "static_only":
                leaked = [d["id"] for d in docs
                          if d["metadata"].get("type") == "forecast"]
                if leaked:
                    violations.append(f"static_only/{city}: 预测文档泄漏到基线B {leaked}")

    assert not violations, "基础检索不变量被破坏:\n  " + "\n  ".join(violations)
    print("\n[PASS] 基础检索不变量: 每题 3 条 / city 过滤生效 / 基线B 无预测泄漏")


def smoke_test_city_aware_equal_budget():
    """验证 City-Aware 路由 v5.1: 多城市分支总条数严格 = SystemC 的 n_forecast"""
    print("=" * 60)
    print("Smoke Test 3: City-Aware 等条数路由")
    print("=" * 60)

    class _FakeSystem(RAGSystem):
        pass

    sys = _FakeSystem(collection_name="forecasts")
    n_forecast = 3   # 与 SystemC 一致

    test_queries = [
        ("单城市", "2026年7月去桂林玩, 需要做什么准备?"),
        ("双城市", "桂林和北海哪个更适合7月去?"),
        ("三城市(显式)", "桂林、北海、南宁三个城市7月哪个最划算?"),
        ("三城市(兜底)", "广西7月哪个城市最划算?"),
        ("零城市", "广西7月旅游推荐"),
    ]

    from collections import Counter

    all_pass = True
    for label, q in test_queries:
        cities = sys._detect_cities(q)
        docs = sys.retrieve_city_aware(q, n_forecast=n_forecast, n_attraction=3)
        forecasts = [d for d in docs if d["metadata"].get("type") == "forecast"]
        attractions = [d for d in docs if d["metadata"].get("type") == "attraction"]
        fc_cities = Counter(d["metadata"].get("city") for d in forecasts)

        # 关键断言: 预测总条数严格 = n_forecast (无路由 SystemC 也是这么多)
        actual = len(forecasts)
        ok = (actual == n_forecast)
        flag = "✓" if ok else "✗ FAIL"
        if not ok:
            all_pass = False

        print(f"\n[{label}] {q}")
        print(f"  检测到城市: {cities}")
        if len(cities) >= 2:
            quota = sys._compute_city_quota(q, cities, n_forecast,
                                            type_filter="forecast")
            print(f"  分配配额: {quota}")
        print(f"  预测条数: {actual} / 期望 {n_forecast}  {flag}")
        print(f"  城市分布: {dict(fc_cities)}")
        print(f"  景点条数: {len(attractions)}")

    print("\n" + "=" * 60)
    if all_pass:
        print("[PASS] 所有 query 的预测总条数严格 = n_forecast=3, 与 SystemC 匹配")
    else:
        print("[FAIL] 至少一个 query 的预测总条数 != n_forecast, 检查 _compute_city_quota")
    print("=" * 60)


if __name__ == "__main__":
    smoke_test_prompt_build()
    print()
    smoke_test_retrieval()
    print()
    smoke_test_city_aware_equal_budget()
