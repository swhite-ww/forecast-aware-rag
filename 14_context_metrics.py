# -*- coding: utf-8 -*-
"""
14_context_metrics.py — RAGAS Context Precision / Context Recall（R7）

环境事实（防复踩, 沿用 R6 诊断, 勿改）:
- 评委 chat 必须走公共端点 https://dashscope.aliyuncs.com/compatible-mode/v1
  （专属端点只部署了 qwen-plus, 传 qwen-max 会 TypeError —— 2026-07-17 诊断）
- 本脚本两个指标均不需要 embedding → 完全绕开 DashScope embedding 兼容层问题
- 失败记 null 并告警, 严禁静默计 0; 默认严格模式(失败即抛真实堆栈), --tolerant 才放宽

指标定位:
- context_precision = LLMContextPrecisionWithoutReference（评委 qwen-max, 用 response 判每条
  检索文档相关性, 按排名加权 → 依赖 retrieved_doc_ids 保存的是检索顺序）
- context_recall = doc_id 精确匹配（确定性, 零评委; reference doc_id 与 retrieved_doc_ids 求交）。
  RAGAS NonLLMContextRecall 在模板化语料上饱和(F#13), 仅作对照列 context_recall_ragas_nonllm
- reference 用 R13 定稿版 data/results/R13_queryset_finalize/20261009T092935Z/reference_contexts.json
  （70 题）; data/references/reference_contexts.json 为 R7 旧版, 勿用
叙事口径（论文, 与第六节②同款）:
- SystemA 无检索 → 两指标均 N/A（同 faithfulness 理由, 本脚本默认不跑 A）
- SystemB 的 recall ≈0 是设计使然（reference 为预测文档, B 只检索静态库）→ sanity check, 不作实验发现
- capped 题（n_refs > 预算 3）recall 有结构性上限, 系统间对比仍公平（同一 reference）

运行（约定同 10 号 R6 版: 默认严格模式 + 默认 n=3 smoke）:
  python 14_context_metrics.py --references PATH --out-dir DIR --result-file PATH                      # smoke（3 题, 失败即抛真实堆栈）
  python 14_context_metrics.py --references PATH --out-dir DIR --result-file PATH --n 0                                   # 主对比全量 (B + C_CA)
  python 14_context_metrics.py --references PATH --out-dir DIR --result-file PATH --n 0 --tolerant                        # 容错: 单题失败记 null 继续
  python 14_context_metrics.py --references PATH --out-dir DIR --result-file <路由消融json> --n 0 \
         --systems SystemC_ForecastRAG,SystemC_CA_ForecastRAG --metrics recall   # 消融 9 题加跑
"""
import argparse
import json
import math
import os
from datetime import datetime
from pathlib import Path

from eval_guard import precheck_answers

try:
    from datasets import Dataset
    from langchain_openai import ChatOpenAI
    from ragas import evaluate
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import LLMContextPrecisionWithoutReference, NonLLMContextRecall
except ImportError as e:
    raise SystemExit(
        f"导入失败: {e}\n需要 ragas 提供 LLMContextPrecisionWithoutReference 与 NonLLMContextRecall"
        "（ragas 0.2 系列）。把 `pip show ragas` 版本号贴回来再定 fallback。")

PUBLIC_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
FORECAST_DOCS   = "data/forecast_docs.json"
STATIC_KB       = "data/static_kb.json"
DEFAULT_SYSTEMS = "SystemB_StaticRAG,SystemBplus_AdvancedRAG,SystemC_CA_ForecastRAG"


def load_id_text(path):
    with open(path, encoding="utf-8") as f:
        return {item["id"]: item["text"] for item in json.load(f)}


def build_lookup():
    table = {}
    table.update(load_id_text(FORECAST_DOCS))
    table.update(load_id_text(STATIC_KB))
    return table


def load_results(path):
    with open(path, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = next(v for v in results.values() if isinstance(v, list))
    return results


def get_qid(item, idx):
    for k in ("id", "qid", "query_id"):
        if k in item:
            return item[k]
    print(f"⚠ 第 {idx} 题无 id 字段, 用 idx{idx} 代替（分类拆解会失真, 回报字段名）")
    return f"idx{idx}"


def score_col_of(df, known_inputs):
    cands = [c for c in df.columns if c not in known_inputs]
    assert len(cands) == 1, f"无法唯一确定分数列: {cands}"
    return cands[0]


def nan2null(v):
    return None if (v is None or (isinstance(v, float) and math.isnan(v))) else float(v)


def get_sysout(item, system):
    """schema 兼容: 主对比文件用 'answers', 路由消融文件用 'systems'。"""
    block = item.get("answers") or item.get("systems")
    if block is None or system not in block:
        raise KeyError(f"记录中找不到系统 {system}（有的键: {list((block or {}).keys())}）")
    return block[system]


def get_doc_ids(sysout):
    """schema 兼容: 主对比存 retrieved_doc_ids, 消融存 retrieved_summary[].id。"""
    ids = sysout.get("retrieved_doc_ids")
    if ids is None:
        ids = [d["id"] for d in sysout.get("retrieved_summary", [])]
    return ids


def try_dump_traces(result):
    """防御性导出 RAGAS 逐条 verdict 明细（同 10 号 R6 版打法）。"""
    for attr in ("traces", "scores_traces", "_traces"):
        try:
            traces = getattr(result, attr, None)
            if traces:
                return json.loads(json.dumps(traces, default=str, ensure_ascii=False))
        except Exception:
            continue
    return None


def run_metric(dataset, metric, judge, tolerant, tag):
    kw = {"metrics": [metric], "raise_exceptions": not tolerant}
    if judge is not None:
        kw["llm"] = judge
    result = evaluate(dataset=dataset, **kw)
    df = result.to_pandas()
    col = score_col_of(df, {"user_input", "response", "retrieved_contexts", "reference_contexts"})
    n_nan = int(df[col].isna().sum())
    if n_nan:
        print(f"  ⚠ {tag}: {n_nan}/{len(df)} 题计算失败(NaN), 已记 null")
    return df, col, result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result-file", required=True)
    ap.add_argument("--references", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--systems", default=DEFAULT_SYSTEMS)
    ap.add_argument("--metrics", default="precision,recall",
                    help="逗号分隔: precision / recall")
    ap.add_argument("--judge", default="qwen-max")
    ap.add_argument("--n", type=int, default=3, help="每系统题数, 默认 3=smoke; 0=全量")
    ap.add_argument("--tolerant", action="store_true",
                    help="容错模式: 单题失败记 null 继续（默认严格模式, 失败即抛错）")
    args = ap.parse_args()

    systems = [s.strip() for s in args.systems.split(",")]
    metrics = [m.strip() for m in args.metrics.split(",")]
    results = load_results(args.result_file)
    if args.n:
        results = results[: args.n]
    # 保留 04/06 两种 schema 的支持，预检选中题与系统。
    checked = [{**r, "answers": r.get("answers") or r.get("systems") or {}}
               for r in results]
    failures = precheck_answers(checked, systems)
    if failures:
        raise RuntimeError(f"生成失败，拒绝评估: {failures}")
    id2text = build_lookup()
    print(f"结果文件: {args.result_file} | {len(results)} 题 | 系统: {systems} | 指标: {metrics}")

    refs = {}
    if "recall" in metrics:
        with open(args.references, encoding="utf-8") as f:
            refs = json.load(f)
        print(f"references: {len(refs)} 题（其余题不参与 recall）")

    judge = None
    if "precision" in metrics:
        judge = LangchainLLMWrapper(ChatOpenAI(
            model=args.judge, base_url=PUBLIC_BASE_URL,
            api_key=os.environ["QWEN_API_KEY"], temperature=0))

    out = {"meta": {
        "time": datetime.now().isoformat(), "result_file": args.result_file,
        "references": args.references if "recall" in metrics else None,
        "judge": args.judge if "precision" in metrics else None,
        "judge_base_url": PUBLIC_BASE_URL if "precision" in metrics else None,
        "systems": systems, "metrics": metrics, "n": len(results),
        "note_recall": "SystemB recall 低为设计使然(sanity check); capped 题存在结构性上限",
    }, "per_question": {}, "summary": {}}

    traces_by_system = {}
    for system in systems:
        print(f"\n{'='*60}\n{system}\n{'='*60}")
        per_q = {}

        # 组装该系统的行, 保留 qid 对齐
        rows_p = {"user_input": [], "response": [], "retrieved_contexts": []}
        qids_p = []
        rows_r = {"user_input": [], "retrieved_contexts": [], "reference_contexts": []}
        qids_r = []
        docids_by_qid = {}
        for i, item in enumerate(results):
            qid = get_qid(item, i)
            sysout = get_sysout(item, system)
            doc_ids = get_doc_ids(sysout)
            docids_by_qid[qid] = doc_ids
            contexts, missing = [], []
            for d in doc_ids:
                (contexts.append(id2text[d]) if d in id2text else missing.append(d))
            if missing:
                print(f"  ⚠ {qid}: doc_id 未还原 {missing}")
            per_q[qid] = {"category": str(qid)[0]}
            if not contexts:
                # 无检索上下文: 两指标均未定义, 记 null（不塞占位符, 不静默 0）
                per_q[qid]["context_precision"] = None
                per_q[qid]["context_recall"] = None
                per_q[qid]["note"] = "no_retrieved_contexts"
                print(f"  ⚠ {qid}: 无检索上下文, 记 null")
                continue
            if "precision" in metrics:
                rows_p["user_input"].append(item["query"])
                rows_p["response"].append(sysout["response"])
                rows_p["retrieved_contexts"].append(contexts)
                qids_p.append(qid)
            if "recall" in metrics and qid in refs:
                rows_r["user_input"].append(item["query"])
                rows_r["retrieved_contexts"].append(contexts)
                rows_r["reference_contexts"].append(refs[qid]["reference_contexts"])
                qids_r.append(qid)

        if "precision" in metrics and qids_p:
            df, col, res = run_metric(Dataset.from_dict(rows_p),
                                      LLMContextPrecisionWithoutReference(),
                                      judge, args.tolerant, "precision")
            for qid, v in zip(qids_p, df[col]):
                per_q[qid]["context_precision"] = nan2null(v)
            tr = try_dump_traces(res)
            if tr:
                traces_by_system[system] = {"qids": qids_p, "traces": tr}

        if "recall" in metrics and qids_r:
            # 主指标: doc_id 精确匹配 recall（确定性, 透明）。
            # 起因(2026-07-21 实证): NonLLMContextRecall 默认模糊阈值 0.5, 模板化预测文档
            # 跨城市相似度超阈值 → 全员 1.0 饱和（B_02 capped 题报 1.0 为数学不可能, 坐实失灵）。
            for qid in qids_r:
                ref_ids = refs[qid]["doc_ids"]
                hit = sum(1 for rid in ref_ids if rid in docids_by_qid[qid])
                per_q[qid]["context_recall"] = hit / len(ref_ids)
                per_q[qid]["recall_capped"] = refs[qid].get("capped", False)
                per_q[qid]["n_refs"] = len(ref_ids)
                per_q[qid]["ref_hit_ids"] = [r for r in ref_ids if r in docids_by_qid[qid]]
                per_q[qid]["ref_miss_ids"] = [r for r in ref_ids if r not in docids_by_qid[qid]]
            # 对照留档: RAGAS NonLLM 版（模板化语料上饱和, 仅作"指标错位"discussion 证据）
            df, col, _ = run_metric(Dataset.from_dict(rows_r),
                                    NonLLMContextRecall(),
                                    None, args.tolerant, "recall_ragas")
            for qid, v in zip(qids_r, df[col]):
                per_q[qid]["context_recall_ragas_nonllm"] = nan2null(v)

        out["per_question"][system] = per_q

        # 汇总: 整体 + 按类别（null 跳过, 不计 0）
        summ = {}
        for mkey in ("context_precision", "context_recall", "context_recall_ragas_nonllm"):
            vals = [(q["category"], q[mkey]) for q in per_q.values()
                    if q.get(mkey) is not None]
            if not vals:
                continue
            summ[mkey] = {"overall": sum(v for _, v in vals) / len(vals),
                          "n": len(vals), "by_category": {}}
            for cat in sorted({c for c, _ in vals}):
                cv = [v for c, v in vals if c == cat]
                summ[mkey]["by_category"][cat] = {"mean": sum(cv) / len(cv), "n": len(cv)}
        out["summary"][system] = summ
        for mkey, s in summ.items():
            cats = "  ".join(f"{c}:{d['mean']:.3f}(n={d['n']})"
                             for c, d in s["by_category"].items())
            print(f"  {mkey}: overall {s['overall']:.3f} (n={s['n']}) | {cats}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"context_metrics_{ts}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\n✓ 逐题分数已落盘 → {out_path}")

    if traces_by_system:
        trace_path = out_dir / f"context_metrics_{ts}_traces.json"
        with open(trace_path, "w", encoding="utf-8") as f:
            json.dump(traces_by_system, f, ensure_ascii=False, indent=2)
        print(f"✓ precision 逐条 verdict 明细（traces）已存 → {trace_path}")
    elif "precision" in metrics:
        print("ℹ 当前 ragas 版本未暴露 traces，precision 归因审查改为人工对读")

    print(f"\n{'#'*60}\n汇总\n{'#'*60}")
    print(f"{'system':<28}{'ctx_precision':>14}{'ctx_recall':>12}")
    for s in systems:
        p = out["summary"][s].get("context_precision", {}).get("overall")
        r = out["summary"][s].get("context_recall", {}).get("overall")
        fmt = lambda x: f"{x:.4f}" if x is not None else "  N/A"
        print(f"{s:<28}{fmt(p):>14}{fmt(r):>12}")
    print("\n口径提醒: SystemA 不在本表(两指标 N/A); SystemB 的 recall 低是设计使然;")
    print("          capped 题的 recall 上限已逐题落盘, 论文按 sanity check + 脚注叙述。")


if __name__ == "__main__":
    main()
