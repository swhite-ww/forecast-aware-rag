"""
rerank_wrapper.py
=====================
Advanced-RAG baseline (SystemBplus) 的候选选择器统一入口。

两种策略, 同一接口 select(query, ranked_lists, doc_map, top_n):
- CrossEncoderSelector : 多路改写并集去重 -> cross-encoder 对【原始 query】精排 -> top_n
                         (论文用。等价于 LangChain MultiQueryRetriever + CrossEncoderReranker)
- RRFSelector          : 无模型降级路径, Reciprocal Rank Fusion 融合多路排名
                         (仅离线开发用, 严禁产出论文数据)

【环境事实 · 2026-07-23 AutoDL RTX3090 实测, 写死防复踩(R6 教训)】
- sentence-transformers 2.7.0 的 CrossEncoder 可直接加载 BAAI/bge-reranker-v2-m3
  (XLM-RoBERTa 序列分类头), transformers 4.45.2 兼容, 无需 FlagEmbedding 包。
- 必须 export HF_ENDPOINT=https://hf-mirror.com, 否则 HF 直连超时。
- v2-m3 约 2.2GB fp32, 3090(24G) 与 bge-small-zh 共存无压力 -> 不做 fp16,
  少一个可能引入数值差异的变量。若换小显存机器再开 use_fp16=True。

【纪律】加载失败默认 raise, 不静默降级(R6: 严禁静默计 0 / 静默降级)。
开发调试可传 allow_fallback=True, 此时降级为 RRF 且打印醒目告警,
strategy 字段会被下游写进结果 meta, 论文数据一眼可查。
"""
import os

# 如需集中管理可移入 config.py; 现放这里避免改动既有 config
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
RERANK_MAX_LENGTH = 512
RRF_K = 60


def _union_preserve_order(ranked_lists):
    """多路排名列表并集去重, 保留首次出现顺序(仅影响并列时的稳定性)。"""
    seen, union = set(), []
    for lst in ranked_lists:
        for doc_id in lst:
            if doc_id not in seen:
                seen.add(doc_id)
                union.append(doc_id)
    return union


class CrossEncoderSelector:
    """Cross-encoder 精排选择器(论文用)。"""

    strategy = "cross_encoder"

    def __init__(self, model, model_name):
        self.model = model
        self.model_name = model_name

    def select(self, query, ranked_lists, doc_map, top_n):
        """
        返回 [(doc_id, score), ...] 长度 = min(top_n, 并集大小), 分数降序。
        精排始终针对【原始 query】, 改写只用于扩召回 —— 这样改写噪声不会污染排序信号。
        """
        union = _union_preserve_order(ranked_lists)
        if not union:
            return []
        pairs = [[query, doc_map[d]["text"]] for d in union]
        scores = self.model.predict(pairs)
        scored = [(d, float(s)) for d, s in zip(union, scores)]
        # 并列时按 doc_id 决胜, 保证跨次运行完全确定性
        scored.sort(key=lambda x: (-x[1], x[0]))
        return scored[:top_n]


class RRFSelector:
    """Reciprocal Rank Fusion 降级选择器(仅离线开发)。"""

    strategy = "rrf_fallback"
    model_name = None

    def __init__(self, k=RRF_K):
        self.k = k

    def select(self, query, ranked_lists, doc_map, top_n):
        fused = {}
        for lst in ranked_lists:
            for rank, doc_id in enumerate(lst):
                fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (self.k + rank + 1)
        scored = [(d, s) for d, s in fused.items()]
        scored.sort(key=lambda x: (-x[1], x[0]))
        return scored[:top_n]


def load_selector(model_name=RERANK_MODEL, device=None, allow_fallback=False,
                  use_fp16=False):
    """
    返回 (selector, info_dict)。
    allow_fallback=False (默认, 论文口径): 只加载 model_name, 失败直接 raise。
    allow_fallback=True  (开发口径)     : model_name 加载失败直接降级 RRF + 醒目告警。
    """
    if not os.environ.get("HF_ENDPOINT"):
        print("[reranker] 警告: 未设置 HF_ENDPOINT, 国内环境下载可能超时。"
              "建议 export HF_ENDPOINT=https://hf-mirror.com")

    try:
        from sentence_transformers import CrossEncoder
        print(f"[reranker] 尝试加载 {model_name} ...")
        model = CrossEncoder(model_name, max_length=RERANK_MAX_LENGTH, device=device)
        if use_fp16:
            try:
                model.model.half()
                print("[reranker] 已切换 fp16")
            except Exception as e:
                print(f"[reranker] fp16 切换失败({type(e).__name__}), continue with fp32")
        dev = str(getattr(model, "_target_device", device or "auto"))
        print(f"[reranker] OK: {model_name} (device={dev})")
        return CrossEncoderSelector(model, model_name), {
            "strategy": "cross_encoder",
            "rerank_model": model_name,
            "degraded": False,
        }
    except Exception as e:
        print(f"[reranker] {model_name} 加载失败: {type(e).__name__}: {e}")
        if not allow_fallback:
            raise RuntimeError(
                f"reranker {model_name} 加载失败({type(e).__name__})。论文数据不允许无 reranker 的 B+。"
                "离线开发请显式传 allow_fallback=True。"
            ) from e

    print("=" * 70)
    print("!! [reranker] 降级为 RRF 无模型融合 —— 本次结果严禁作为论文数据 !!")
    print("=" * 70)
    return RRFSelector(), {
        "strategy": "rrf_fallback",
        "rerank_model": None,
        "degraded": True,
    }
