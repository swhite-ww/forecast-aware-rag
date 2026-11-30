"""
10_ragas_eval.py — 第六轮 RAGAS 正式评估（R6 修订版）

角色定位：独立的、事后的评分系统。不改动、不重跑之前任何实验，
只把已存盘的回答（comparison 文件里的 response）读进来，用通用 RAGAS 指标重新打分，
为 value_hit_rate 的结论提供第三方交叉验证。

R6 修订（2026-07-17 定稿）：
- 评委改为 --judge 传参，默认 qwen-max（Qwen Plus 批次作废，仅留参考）
- 逐题分数落盘 JSON（含 query_id / doc_ids / 各指标分数），供低分归因审查用
- 防御性导出 RAGAS traces（逐句 verdict 明细）；拿不到则提示人工对读
- NaN（评判失败）逐题告警并写入结果文件，杜绝"空值静默计 0"
- 输出文件名带评委名 + 时间戳，绝不覆盖旧结果

运行：
    python 10_ragas_eval.py --result-file PATH --out-dir DIR --n 3            # smoke test
    python 10_ragas_eval.py --result-file PATH --out-dir DIR --n 0           # 全量
    python 10_ragas_eval.py --result-file PATH --out-dir DIR --n 0 --judge qwen-plus   # 如需对照
"""

import os
import json
import math
import argparse
from datetime import datetime

from eval_guard import precheck_answers

from datasets import Dataset
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import faithfulness, answer_relevancy

# ============ 配置区 ============
FORECAST_DOCS = "data/forecast_docs.json"
STATIC_KB     = "data/static_kb.json"

DEFAULT_SYSTEMS = "SystemA_PureLLM,SystemB_StaticRAG,SystemBplus_AdvancedRAG,SystemC_CA_ForecastRAG"

# 评委 chat 走公共端点（专属端点仅部署 qwen-plus，2026-07-17 诊断确认）
JUDGE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# embedding 留专属端点。公开版说明：原值为作者账号的 Model Studio 专属工作区端点，已隐去；
# 默认改为公共端点（是否提供 text-embedding-v4 未在本项目中验证），也可经 EMB_BASE_URL 环境变量指定自己的端点。
EMB_BASE_URL = os.environ.get("EMB_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
EMB_MODEL = "text-embedding-v4"

METRIC_NAMES = ["faithfulness", "answer_relevancy"]
METRICS = [faithfulness, answer_relevancy]
# ================================


def load_id_text(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {item["id"]: item["text"] for item in data}


def build_lookup():
    table = {}
    table.update(load_id_text(FORECAST_DOCS))
    table.update(load_id_text(STATIC_KB))
    return table


def build_dataset_for_system(results, system, id2text, n):
    """整理成 ragas dataset；同步返回 query_id 与 doc_id 列表（供落盘）。"""
    rows = {"user_input": [], "response": [], "retrieved_contexts": []}
    meta = []            # 与 rows 逐行对齐：{"query_id":..., "doc_ids":[...]}
    missing = set()
    for item in results[:n]:
        sysout = item["answers"][system]
        doc_ids = sysout.get("retrieved_doc_ids", [])
        contexts = []
        for d in doc_ids:
            if d in id2text:
                contexts.append(id2text[d])
            else:
                missing.add(d)
        if not contexts:
            contexts = ["（该系统此题未检索到任何上下文）"]
        rows["user_input"].append(item["query"])
        rows["response"].append(sysout["response"])
        rows["retrieved_contexts"].append(contexts)
        meta.append({
            "query_id": item.get("id", item.get("query_id", "")),
            "doc_ids": doc_ids,
        })
    return Dataset.from_dict(rows), meta, missing


def try_dump_traces(result):
    """防御性导出 RAGAS 逐句评判明细。不同小版本接口不同，全部 try 一遍。"""
    for attr in ("traces", "scores_traces", "_traces"):
        try:
            traces = getattr(result, attr, None)
            if traces:
                return json.loads(json.dumps(traces, default=str, ensure_ascii=False))
        except Exception:
            continue
    return None


def nan_to_none(x):
    return None if (isinstance(x, float) and math.isnan(x)) else x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default="qwen-max", help="评委模型名（默认 qwen-max）")
    ap.add_argument("--judge-base-url", default=JUDGE_BASE_URL,
                    help="评委端点（默认公共端点；专属端点仅支持 qwen-plus）")
    ap.add_argument("--n", type=int, default=3, help="每系统评估题数（默认 3 = smoke test；0 = 全量）")
    ap.add_argument("--tolerant", action="store_true",
                    help="容错模式：单题评判失败记 null 继续跑（默认严格模式，失败即抛错）")
    ap.add_argument("--systems", default=DEFAULT_SYSTEMS, help="逗号分隔的系统列表")
    ap.add_argument("--result-file", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    systems = [s.strip() for s in args.systems.split(",")]
    if not all(systems) or len(set(systems)) != len(systems):
        ap.error("--systems 必须为非空且无重复的系统列表")

    # 1. 先确定题集并预检，失败时不读密钥、不构建评委或 embedding。
    with open(args.result_file, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = next(v for v in results.values() if isinstance(v, list))
    if args.n:
        results = results[:args.n]
    failures = precheck_answers(results, systems)
    if failures:
        raise RuntimeError(f"生成失败，拒绝评估: {failures}")
    n_questions = len(results)

    api_key = os.environ["QWEN_API_KEY"]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    judge_tag = args.judge.replace("-", "").replace(".", "")
    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, f"ragas_{judge_tag}_{n_questions}q_{ts}.json")
    trace_path = os.path.join(args.out_dir, f"ragas_{judge_tag}_{n_questions}q_{ts}_traces.json")
    id2text = build_lookup()
    print(f"查找表：{len(id2text)} 条文档")

    # 2. 评委（默认公共端点）+ embedding（专属端点）
    judge = LangchainLLMWrapper(ChatOpenAI(
        model=args.judge, base_url=args.judge_base_url, api_key=api_key,
        temperature=0))
    emb = LangchainEmbeddingsWrapper(OpenAIEmbeddings(
        model=EMB_MODEL, base_url=EMB_BASE_URL, api_key=api_key,
        check_embedding_ctx_length=False,  # DashScope 只收字符串，不收 token 数组
        chunk_size=10))                    # DashScope embedding 单请求批上限

    # 3. 逐系统评估
    output = {
        "meta": {
            "systems": systems,
            "judge": args.judge,
            "judge_base_url": args.judge_base_url,
            "n_questions": n_questions,
            "result_file": args.result_file,
            "timestamp": ts,
            "note": "faithfulness 对 SystemA_PureLLM 无定义，论文标 N/A（已定决策）",
        },
        "summary": {},
        "per_question": {},
    }
    summary = {}
    any_traces = False

    for system in systems:
        print(f"\n{'='*60}\n评估 {system}（前 {n_questions} 题，评委 {args.judge}）\n{'='*60}")
        dataset, meta, missing = build_dataset_for_system(
            results, system, id2text, n_questions)
        if missing:
            print(f"⚠ {len(missing)} 个 doc_id 未还原：{sorted(missing)[:5]} ...")

        result = evaluate(dataset=dataset, metrics=METRICS, llm=judge,
                          embeddings=emb, raise_exceptions=not args.tolerant)
        df = result.to_pandas()

        # 逐题落盘（NaN → null，绝不静默计 0）
        records = []
        for i, m in enumerate(meta):
            rec = {
                "query_id": m["query_id"],
                "query": df.loc[i, "user_input"][:40],
                "doc_ids": m["doc_ids"],
            }
            for name in METRIC_NAMES:
                if name in df.columns:
                    rec[name] = nan_to_none(float_or_nan(df.loc[i, name]))
            records.append(rec)
        output["per_question"][system] = records

        # 汇总均值（自动跳过 NaN）+ 失败题告警
        summary[system] = {
            name: nan_to_none(df[name].mean())
            for name in METRIC_NAMES if name in df.columns
        }
        summary[system]["n_failed"] = {}
        for name in METRIC_NAMES:
            if name in df.columns:
                n_nan = int(df[name].isna().sum())
                summary[system]["n_failed"][name] = n_nan
                if n_nan:
                    failed_ids = [meta[i]["query_id"]
                                  for i in df.index[df[name].isna()]]
                    print(f"  ⚠ {name}: {n_nan}/{len(df)} 题评判失败（NaN），"
                          f"已记为 null：{failed_ids}")

        # traces 防御性导出
        tr = try_dump_traces(result)
        if tr:
            any_traces = True
            output.setdefault("_traces_by_system", {})[system] = tr

        print(result)
        df["q"] = df["user_input"].str.slice(0, 24)
        cols = ["q"] + [c for c in METRIC_NAMES if c in df.columns]
        print(df[cols].to_string(index=False))

    output["summary"] = summary

    # 4. 汇总打印 + 落盘
    print(f"\n{'#'*60}\n{len(systems)} 系统汇总（前 {n_questions} 题，评委 {args.judge}）\n{'#'*60}")
    print(f"{'system':<26}{'faithfulness':>14}{'answer_relevancy':>18}")
    for s, m in summary.items():
        f_ = m.get("faithfulness")
        a_ = m.get("answer_relevancy")
        f_s = f"{f_:.4f}" if f_ is not None else "  null"
        a_s = f"{a_:.4f}" if a_ is not None else "  null"
        print(f"{s:<26}{f_s:>14}{a_s:>18}")

    traces = output.pop("_traces_by_system", None)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n逐题结果已存：{out_path}")

    if traces:
        with open(trace_path, "w", encoding="utf-8") as f:
            json.dump(traces, f, ensure_ascii=False, indent=2)
        print(f"逐句评判明细（traces）已存：{trace_path}")
    else:
        print("ℹ 当前 ragas 版本未暴露 traces，归因审查改为人工对读 response vs contexts")


def float_or_nan(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


if __name__ == "__main__":
    main()
