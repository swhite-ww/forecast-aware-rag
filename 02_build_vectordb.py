"""
02_build_vectordb.py
=====================
把预测数据转成 LLM 可检索的文档, 存入 ChromaDB 向量库。
同时构建一个只含静态景点介绍的知识库, 供基线B使用。

【R10 改动】静态 KB 改为从 data/static_kb_v2.json (150 条正式版) 读取:
  --kb v2  (默认) 读 STATIC_KB_V2_PATH, 逐条校验 7 字段, 空字符串原样保留 (不转 None)
  --kb v1           回退到本文件内的 12 条硬编码 STATIC_KB_V1 (原型期 KB, 仅作对照/回退)
  两种情况都把"实际入库的 KB"写到 STATIC_KB_PATH (data/static_kb.json), 供 10/14 号脚本查 id→text。
  向量库只用 id/city/name/text 进文本; grade/list_version/facet 进 metadata。
  collection 级 metadata + {CHROMA_DIR}/build_meta.json 记录 kb_version/embedder 等, 结果可追溯。
  embedder 降级为 HashEmbedding 时默认 raise, --allow-fallback 才放行 (R8 纪律)。

输出:
  data/forecast_docs.json   - 预测文档(可审视)
  data/static_kb.json       - 本次实际入库的静态景点知识库快照
  data/chroma_db/           - 本地向量数据库 (两个 collection) + build_meta.json
"""
import json
import os
import argparse
import hashlib
from pathlib import Path
from datetime import datetime
import chromadb
from chromadb.config import Settings
from embedding_wrapper import load_embedder
from config import (
    FORECAST_PATH, DOCS_PATH, STATIC_KB_PATH, STATIC_KB_V2_PATH,
    CHROMA_DIR, TARGET_CITIES,
)

os.makedirs(CHROMA_DIR, exist_ok=True)

STATIC_FIELDS = ("id", "city", "name", "text", "grade", "list_version", "facet")
STATIC_META_FIELDS = ("grade", "list_version", "facet")


# ============== 1. 预测数据 → 叙述型文档 ==============
def forecast_to_document(record):
    """
    把一条结构化预测转成 LLM 友好的自然语言文档。
    关键设计: 文档必须 (a)包含可检索的关键词 (b)携带定量信息 (c)易于LLM引用
    """
    city = record["city"]
    y, m = record["year"], record["month"]
    tourists = record["predicted_tourists_10k"]
    season = record["season_label"]
    yoy = record["yoy_growth_pct"]
    conf = record["confidence"]
    events = record["events"]

    # 旺季/淡季对应的行动建议关键词
    advice_kw = {
        "高峰期": "建议提前2-4周预订酒店和景区门票, 避开热门时段, 可选择错峰出行",
        "次高峰": "建议提前1-2周预订, 人流适中",
        "平季":   "性价比较高, 提前几天预订即可",
        "淡季":   "游客较少, 价格实惠, 适合深度游和摄影",
    }

    doc = (
        f"【{city} {y}年{m}月旅游需求预测】\n"
        f"预测国内游客量: 约 {tourists} 万人次, 同比增长 {yoy:+.1f}%。\n"
        f"季节性定位: {season}。\n"
        f"当月主要事件: {events}。\n"
        f"出行建议关键字: {advice_kw[season]}。\n"
        f"预测置信度: {conf}。"
    )
    return doc


def build_forecast_docs(forecast_bytes=None):
    # 主流程复用同一份字节计算哈希，确保元数据绑定实际读取的预测。
    if forecast_bytes is None:
        forecast_bytes = Path(FORECAST_PATH).read_bytes()
    payload = json.loads(forecast_bytes)
    records = payload["records"]

    docs = []
    for r in records:
        docs.append({
            "id": f"forecast-{r['city']}-{r['year']}{r['month']:02d}",
            "text": forecast_to_document(r),
            "metadata": {
                "type": "forecast",
                "city": r["city"],
                "year": r["year"],
                "month": r["month"],
                "season_label": r["season_label"],
                "predicted_tourists_10k": r["predicted_tourists_10k"],
            },
        })

    with open(DOCS_PATH, "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)
    return docs


# ============== 2. 静态景点知识库 (给基线B用) ==============
# v1: 原型期 12 条硬编码 (R3-R9 全部原型数据基于此)。保留作 --kb v1 回退, 内容逐字不动。
STATIC_KB_V1 = [
    # 桂林
    {"id": "static-guilin-01", "city": "桂林市", "name": "漓江",
     "text": "桂林漓江是中国南方最美的喀斯特景观之一, 从桂林到阳朔约83公里水路, "
             "沿途有九马画山、黄布倒影等经典景点, 竹筏漂流和观光游船是主要游览方式。"},
    {"id": "static-guilin-02", "city": "桂林市", "name": "阳朔西街",
     "text": "阳朔西街是一条有1400多年历史的古街, 中西文化交融, 酒吧、特色餐厅和手工艺品店林立, "
             "是游客夜生活和购物的首选地。"},
    {"id": "static-guilin-03", "city": "桂林市", "name": "象鼻山",
     "text": "象鼻山是桂林的城市地标, 位于漓江与桃花江交汇处, 形如大象饮水, "
             "是桂林山水最具代表性的象征, 目前已免费开放。"},
    {"id": "static-guilin-04", "city": "桂林市", "name": "龙脊梯田",
     "text": "龙脊梯田位于桂林龙胜县, 是壮族瑶族千百年来开垦的梯田景观, "
             "有平安壮寨、金坑红瑶、古壮寨三大观景区。"},

    # 北海
    {"id": "static-beihai-01", "city": "北海市", "name": "银滩",
     "text": "北海银滩有'天下第一滩'美誉, 沙质洁白细腻, 海水清澈, 海滩平缓, "
             "是中国著名的滨海度假胜地, 适合游泳、冲浪和沙滩活动。"},
    {"id": "static-beihai-02", "city": "北海市", "name": "涠洲岛",
     "text": "涠洲岛是中国最大最年轻的火山岛, 保留有火山口遗迹、滴水丹屏、五彩滩等独特景观, "
             "可乘船前往, 是摄影和潜水爱好者的天堂。"},
    {"id": "static-beihai-03", "city": "北海市", "name": "北海老城",
     "text": "北海老城(珠海路老街)始建于1883年, 有中西合璧的骑楼建筑群, "
             "展示了近代开埠历史, 是体验本地文化和海鲜美食的好去处。"},
    {"id": "static-beihai-04", "city": "北海市", "name": "侨港镇",
     "text": "侨港镇是广西规模最大的归侨安置点, 侨港风情街和海鲜夜市远近闻名, "
             "疍家文化和越南侨民美食独具特色。"},

    # 南宁
    {"id": "static-nanning-01", "city": "南宁市", "name": "青秀山",
     "text": "青秀山风景区是南宁城市绿肺, 以苏铁园、兰花园、观音禅寺等景点著称, "
             "四季花开, 是市民和游客休闲登山的首选地。"},
    {"id": "static-nanning-02", "city": "南宁市", "name": "南宁之夜",
     "text": "南宁之夜是大型沉浸式文旅街区, 集壮族民俗表演、特色餐饮、文创购物于一体, "
             "开业以来游客数量持续增长, 是夜间旅游热门地。"},
    {"id": "static-nanning-03", "city": "南宁市", "name": "方特东盟神画",
     "text": "方特东盟神画主题乐园展示东南亚各国文化, 含多项高科技互动项目, "
             "适合家庭亲子游和年轻人团体出游。"},
    {"id": "static-nanning-04", "city": "南宁市", "name": "三月三民族风情",
     "text": "南宁是壮族三月三歌圩节的核心举办地, 每年农历三月三期间有山歌对唱、"
             "五色糯米饭、绣球抛接等民俗活动, 是体验壮族文化的最佳时节。"},
]


def _validate_static_kb(static_kb, source):
    """逐条校验 7 字段。任何缺字段 / None / 未知城市 / 重复 id 直接 raise, 不静默修。"""
    if not isinstance(static_kb, list) or not static_kb:
        raise ValueError(f"{source}: 静态 KB 须为非空列表")
    seen = set()
    for i, d in enumerate(static_kb):
        missing = [k for k in STATIC_FIELDS if k not in d]
        if missing:
            raise ValueError(f"{source}[{i}] id={d.get('id')}: 缺字段 {missing}")
        for k in STATIC_FIELDS:
            if not isinstance(d[k], str):
                raise ValueError(
                    f"{source}[{i}] id={d.get('id')}: 字段 {k} 须为 str, 实为 {type(d[k]).__name__}"
                    " (空值请用空字符串, 不要 None)")
        for k in ("id", "city", "name", "text"):
            if not d[k].strip():
                raise ValueError(f"{source}[{i}] id={d.get('id')}: 字段 {k} 不能为空")
        if d["city"] not in TARGET_CITIES:
            raise ValueError(f"{source}[{i}] id={d['id']}: city={d['city']!r} 不在 {TARGET_CITIES}")
        if d["id"] in seen:
            raise ValueError(f"{source}[{i}]: id 重复 {d['id']}")
        seen.add(d["id"])


def build_static_kb(kb_version="v2"):
    """
    构造静态景点介绍, 模拟"普通 RAG 旅游助手"能访问的信息。
    刻意不含时间敏感信息 - 这是它的核心缺陷, 也是对比的关键点。

    kb_version="v2": 读 STATIC_KB_V2_PATH (150 条正式版, 按 docs/KB构建手册_v2.md 建)
    kb_version="v1": 本文件内 12 条硬编码 (原型期), 补齐 grade/list_version/facet="" 与 v2 同 schema
    返回 (static_kb, kb_source)。同时把实际入库的 KB 写到 STATIC_KB_PATH。
    """
    if kb_version == "v2":
        kb_source = STATIC_KB_V2_PATH
        if not os.path.exists(kb_source):
            raise FileNotFoundError(f"静态 KB v2 不存在: {kb_source} (可用 --kb v1 回退)")
        with open(kb_source, "r", encoding="utf-8") as f:
            raw = json.load(f)
        static_kb = [{k: d[k] for k in STATIC_FIELDS if k in d} for d in raw]
    elif kb_version == "v1":
        kb_source = "hardcoded:STATIC_KB_V1"
        static_kb = [dict(d, grade="", list_version="", facet="") for d in STATIC_KB_V1]
    else:
        raise ValueError(f"未知 kb_version={kb_version!r}, 只支持 v2 / v1")

    _validate_static_kb(static_kb, kb_source)

    with open(STATIC_KB_PATH, "w", encoding="utf-8") as f:
        json.dump(static_kb, f, ensure_ascii=False, indent=2)
    return static_kb, kb_source


def _static_to_docs(static_kb):
    """
    静态 KB → 入库文档。两个 collection 共用, 保证 B 与 C 看到的景点文本逐字相同。
    文本模板与 R3-R9 一致: 只用 id/city/name/text。
    grade/list_version/facet 只进 metadata (空字符串原样保留; 03 检索不读这些字段)。
    """
    return [
        {"id": d["id"],
         "text": f"【{d['city']}景点: {d['name']}】\n{d['text']}",
         "metadata": {"type": "attraction", "city": d["city"], "name": d["name"],
                      **{k: d[k] for k in STATIC_META_FIELDS}}}
        for d in static_kb
    ]


# ============== 3. 向量化并存入 ChromaDB ==============
def build_vector_collections(forecast_docs, static_kb, build_meta):
    model, embedder_name = load_embedder()
    if embedder_name == "hash-fallback" and not build_meta.get("allow_fallback"):
        raise RuntimeError(
            "embedder 降级为 HashEmbedding, 拒绝建库 (论文数据禁用伪 embedding)。"
            "请修复 bge-small-zh 加载, 或显式传 --allow-fallback (仅开发期)。")
    build_meta = dict(build_meta, embedder=embedder_name,
                      n_forecast=len(forecast_docs), n_static=len(static_kb),
                      built_at=datetime.now().isoformat(timespec="seconds"))
    # Chroma collection metadata 值只允许 str/int/float/bool
    coll_meta = {k: (v if isinstance(v, (str, int, float, bool)) else str(v))
                 for k, v in build_meta.items()}

    # Persistent client, 数据存盘
    client = chromadb.PersistentClient(
        path=CHROMA_DIR,
        settings=Settings(anonymized_telemetry=False),
    )

    static_docs = _static_to_docs(static_kb)

    # --- Collection 1: forecasts (本文系统用) ---
    # 重建: 每次脚本运行都清空重来, 保证可复现
    try:
        client.delete_collection("forecasts")
    except Exception:
        pass
    coll_fc = client.create_collection("forecasts", metadata=coll_meta)

    # 加上景点信息一起存进去 - 本文系统同时访问预测 + 景点, 才能兼顾两者
    all_docs_for_main = forecast_docs + static_docs
    texts_main = [d["text"] for d in all_docs_for_main]
    embeddings_main = model.encode(texts_main, normalize_embeddings=True).tolist()
    coll_fc.add(
        ids=[d["id"] for d in all_docs_for_main],
        documents=texts_main,
        embeddings=embeddings_main,
        metadatas=[d["metadata"] for d in all_docs_for_main],
    )
    print(f"  forecasts collection: {coll_fc.count()} 条文档 (预测 + 景点)")

    # --- Collection 2: static_only (基线B用) ---
    try:
        client.delete_collection("static_only")
    except Exception:
        pass
    coll_s = client.create_collection("static_only", metadata=coll_meta)

    texts_s = [d["text"] for d in static_docs]
    embeddings_s = model.encode(texts_s, normalize_embeddings=True).tolist()
    coll_s.add(
        ids=[d["id"] for d in static_docs],
        documents=texts_s,
        embeddings=embeddings_s,
        metadatas=[d["metadata"] for d in static_docs],
    )
    print(f"  static_only collection: {coll_s.count()} 条文档 (仅景点)")

    meta_path = os.path.join(CHROMA_DIR, "build_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(build_meta, f, ensure_ascii=False, indent=2)
    print(f"  build meta -> {meta_path}")
    print("  " + json.dumps(build_meta, ensure_ascii=False))
    return build_meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kb", choices=["v2", "v1"], default="v2",
                    help="静态 KB 版本: v2=data/static_kb_v2.json (默认); v1=12 条硬编码回退")
    ap.add_argument("--allow-fallback", action="store_true",
                    help="允许 embedder 降级为 HashEmbedding (仅开发期, 严禁产论文数据)")
    args = ap.parse_args()

    print("Step 1: 预测 → 文档")
    forecast_bytes = Path(FORECAST_PATH).read_bytes()
    fc_docs = build_forecast_docs(forecast_bytes)
    print(f"  生成 {len(fc_docs)} 条预测文档 -> {DOCS_PATH}")

    print(f"\nStep 2: 构建静态景点知识库 (--kb {args.kb})")
    static_kb, kb_source = build_static_kb(args.kb)
    from collections import Counter
    print(f"  载入 {len(static_kb)} 条景点文档 <- {kb_source}")
    print(f"  按城市: {dict(Counter(d['city'] for d in static_kb))}")
    print(f"  快照 -> {STATIC_KB_PATH}")

    print("\nStep 3: 向量化并存入 ChromaDB")
    build_vector_collections(fc_docs, static_kb, {
        "kb_version": args.kb,
        "kb_source": kb_source,
        "forecast_path": str(Path(FORECAST_PATH).resolve()),
        "forecast_sha256": hashlib.sha256(forecast_bytes).hexdigest(),
        "docs_path": str(Path(DOCS_PATH).resolve()),
        "chroma_dir": CHROMA_DIR,
        "allow_fallback": bool(args.allow_fallback),
    })

    print("\n示例文档预览:")
    print("-" * 60)
    print("预测文档:")
    print(fc_docs[0]["text"])
    print("-" * 60)
    print("景点文档:")
    print(_static_to_docs(static_kb[:1])[0]["text"])
