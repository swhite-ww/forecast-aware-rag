#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R13 定稿审计：仅在 AutoDL 运行；三种模式均不调用远程 API。
R14 起 04 为四系统，T11 适配；protected 对照 R13 基线，在 R13 之后必然报不一致。
"""
import argparse
import ast
import builtins
import copy
import hashlib
import importlib
import io
import json
import socket
import subprocess
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from query_metadata import file_sha256, queryset_sha256
from test_queries import TEST_QUERIES, TEST_QUERIES_V1

# 审计端独立写死六个透传字段，不复用被测的 query_metadata.META_FIELDS / carry_meta，避免共同漏检。
AUDIT_META_FIELDS = ("months", "flow_pref", "origin", "legacy_id", "parent_id", "pool_id")

ROOT = Path(__file__).resolve().parent
BASELINE = "7886d6326c0461caa31fda0a107cf52003cd16a4"
CANDIDATE = ROOT / "data/query_pool/T4_expand/queryset_v2_candidate.json"
CANDIDATE_SHA256 = "2ab4ba9776e255006c968af1d8930fd7ef712872a582a4106de79f5ef5a4fa07"
CITIES = {"GL": "桂林市", "BH": "北海市", "NN": "南宁市", "-": None}
ANNUAL_IDS = {"C_04", "C_09", "C_10", "C_14", "C_15", "C_16", "C_17", "C_18", "C_19", "C_20"}
RENAMES = {"A_GL_04": "C_16", "A_BH_03": "C_17", "A_NN_02": "C_18", "A_NN_05": "B_26"}
TYPE_BY_CAT = dict(zip("ABCDEF", ("time_sensitive", "comparative", "cross_period", "static", "adversarial", "persona")))
# 独立期望表：来自 plan 一、二节处置及冻结候选值，不由 TEST_QUERIES 反推。
# 每行：正式 ID、city、months（- 表示 []）、flow_pref（- 表示 null）。
EXPECTED_TABLE = """
A_GL_01 GL 4 -
A_GL_02 GL 7 -
A_GL_03 GL 10 -
A_GL_05 GL 12 -
A_GL_06 GL 9 -
A_GL_07 GL 9 -
A_GL_08 GL 3 -
A_GL_09 GL 10 -
A_GL_10 GL 5 -
A_GL_11 GL 1 -
A_GL_12 GL 6 -
A_GL_13 GL 8 -
A_GL_14 GL 11 -
A_BH_01 BH 8 -
A_BH_02 BH 2 -
A_BH_04 BH 3 -
A_BH_05 BH 11 -
A_BH_06 BH 6 -
A_BH_07 BH 9 -
A_BH_08 BH 3 -
A_BH_09 BH 10 -
A_BH_10 BH 10 -
A_BH_11 BH 1 -
A_BH_12 BH 4 -
A_BH_13 BH 5 -
A_BH_14 BH 7 -
A_NN_01 NN 3 -
A_NN_03 NN 11 -
A_NN_04 NN 5 -
A_NN_06 NN 2 -
A_NN_07 NN 7 -
A_NN_08 NN 9 -
A_NN_09 NN 4 -
A_NN_10 NN 2 -
A_NN_11 NN 6 -
A_NN_12 NN 10 -
B_01 - 7 -
B_02 - 2 high
B_03 - 4 low
B_04 - 10 low
B_05 - 8 -
B_06 - 3 -
B_07 - 12 low
B_08 - 5 low
B_09 - 6 -
B_10 - 8 -
B_11 - 7 -
B_12 - 10 -
B_13 - 8 -
B_14 - 5 -
B_15 - 4 -
B_16 - 11 -
B_17 - 10 -
B_18 - 2 -
B_19 - 6 -
B_20 - 12 -
B_21 - 1 -
B_22 - 1 -
B_23 - 4 -
B_24 - 12 -
B_25 - 3 -
B_26 - 8 -
C_01 GL 4,10 high
C_02 BH 7,8 -
C_03 NN 3,11 high
C_04 GL - low
C_07 GL 4,9 -
C_08 BH 8,10 -
C_09 NN - -
C_10 BH - low
C_11 NN 4,9 -
C_12 GL 8,10 -
C_13 BH 2,6 -
C_14 GL - -
C_15 BH - -
C_16 GL - low
C_17 BH - -
C_18 NN - low
C_19 GL - -
C_20 GL - -
D_01 GL - -
D_02 BH - -
D_03 NN - -
D_04 GL - -
D_05 BH - -
D_06 NN - -
D_07 GL - -
D_08 GL - -
D_09 GL - -
D_10 BH - -
D_11 BH - -
D_12 BH - -
D_13 NN - -
D_14 NN - -
D_15 NN - -
E_01 GL - -
E_02 BH 6 -
E_03 NN 7 -
E_04 GL - -
E_05 - - -
E_06 BH 8 -
E_07 - 5 -
E_08 - 6,9 -
E_09 - - -
E_10 BH 10 -
E_11 BH 3 -
E_12 - 7 -
F_01 GL 5 -
F_02 BH 3 -
F_03 NN 7 -
F_04 GL - -
F_05 - 7,8,9,10,11,12 -
F_06 GL 8 -
F_07 GL - -
F_08 BH 10 -
F_09 NN 10 -
"""
B_CITY_TABLE = {
    "GL,BH": "B_01 B_05 B_08 B_11 B_12 B_22 B_23",
    "GL,NN": "B_03 B_10 B_14 B_15 B_16 B_17 B_18 B_19 B_20 B_21",
    "GL,BH,NN": "B_02 B_04 B_06 B_07 B_09 B_13 B_24 B_25",
    "BH,NN": "B_26",
}
F07_RAW = '["桂林阳朔亲子游适合幼儿的景点"]  \n["龙脊梯田景区游览路线和特色"]  \n["带小孩去龙脊梯田的玩法体验"]'


def expected_table():
    table = {}
    for line in EXPECTED_TABLE.strip().splitlines():
        qid, city, months, pref = line.split()
        if qid in table:
            raise ValueError(f"期望表重复: {qid}")
        table[qid] = {"city": CITIES[city],
                      "months": [] if months == "-" else list(map(int, months.split(","))),
                      "flow_pref": None if pref == "-" else pref}
    return table


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def no_network(*args, **kwargs):
    raise RuntimeError("26 号零 API 模式禁止网络调用")


class Audit:
    """汇总所有检查失败；不把异常当作零值，也不因首项失败丢掉后续报告。"""
    def __init__(self):
        self.checks = []

    def check(self, name, function):
        try:
            detail = function()
            self.checks.append({"name": name, "status": "PASS", "detail": detail})
        except Exception as exc:
            self.checks.append({"name": name, "status": "FAIL", "detail": None,
                                "error": f"{type(exc).__name__}: {exc}"})
        print(f"[{self.checks[-1]['status']}] {name}")

    def save(self, path, **extra):
        failed = sum(row["status"] == "FAIL" for row in self.checks)
        write_json(path, {**extra, "n_fail": failed, "checks": self.checks})
        return 1 if failed else 0


def check_rows(rows, queries):
    require(len(rows) == len(queries), "结果条数与输入不一致")
    by_id = {q["id"]: q for q in queries}
    require(len({r["id"] for r in rows}) == len(rows), "结果 ID 重复")
    require({r["id"] for r in rows} == set(by_id), "结果 ID 集合不等于输入")
    for row in rows:
        q = by_id[row["id"]]
        require(row["query"] == q["query"], f"题面改变: {q['id']}")
        # JSON 序列化后比较，区分缺省、null、空数组以及值类型。
        for key in AUDIT_META_FIELDS:
            require((key in row) == (key in q), f"元数据键存在性改变: {q['id']}.{key}")
            if key in q:
                require(json.dumps(row[key], ensure_ascii=False)
                        == json.dumps(q[key], ensure_ascii=False),
                        f"元数据值改变: {q['id']}.{key}")
        for answer in row.get("answers", {}).values():
            require("error" not in answer, f"mock 系统调用失败: {q['id']}: {answer}")
    return {"n_rows": len(rows), "fields": list(AUDIT_META_FIELDS)}


def baseline_parse(text, n_variants):
    # 逐行内嵌 7886d63 的 _parse；唯一适配为 self.n_variants -> 参数。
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
    return variants[:n_variants]


def rewriter_test():
    from query_rewriter import QueryRewriter

    rewriter = QueryRewriter.__new__(QueryRewriter)
    rewriter.n_variants = 3
    rewriter.stats = {"multi_array": 0}
    rewriter.multi_array_records = []
    audit = Audit()

    def same(raw):
        got = rewriter._parse(raw)
        require(got == baseline_parse(raw, 3), f"原分支结果改变: {raw!r}")
        return got

    accepted = ['[" a ", "", "b", "c", "d"]', '```json\n["甲", "乙"]\n```',
                '前文 ["甲", "乙"] 后文', '[1, null, true, {"k": 2}]',
                # 原分支截取首 [ 到末 ]，尾随 {} 视同散文被忽略，属原分支已接受的输入
                '["a"]\n{}']
    for i, raw in enumerate(accepted):
        audit.check(f"baseline_accepted_{i}", lambda raw=raw: same(raw))

    def multi():
        expected = ["桂林阳朔亲子游适合幼儿的景点", "龙脊梯田景区游览路线和特色", "带小孩去龙脊梯田的玩法体验"]
        require(rewriter._parse(F07_RAW) == expected, "F_07 合并结果不符")
        require(rewriter._parse('```json\n[" a ", ""]\n["b", "c", "d"]\n```')
                == ["a", "b", "c"], "包裹/strip/去空/截断不符")
        require(rewriter.stats["multi_array"] == 2, "多数组解析计数不符")
        return expected

    audit.check("F_07_multi_array", multi)
    rejected = ['["a"] 散文 ["b"]', '["a"]\n[1]', '["a","b","c"]\n[false]',
                '[]', '没有方括号', '["a",]', '[]\n[" "]']

    def rejects(raw):
        try:
            rewriter._parse(raw)
        except Exception as got:
            try:
                baseline_parse(raw, 3)
            except Exception as expected:
                require(type(got) is type(expected) and str(got) == str(expected), "未保留原错误")
                return {"error": str(got)}
            raise AssertionError("测试输入原分支未抛错")
        raise AssertionError(f"应拒绝: {raw!r}")

    for i, raw in enumerate(rejected):
        audit.check(f"reject_{i}", lambda raw=raw: rejects(raw))
    return audit


def mock_passthrough(out_dir):
    """真实 answer/prompt、结果行与 B+ 改写缓存路径；只 mock 外部依赖。"""
    from query_rewriter import QueryRewriter, CACHE_PATH, REWRITE_SYSTEM
    from rerank_wrapper import CrossEncoderSelector

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    require(not any(out_dir.iterdir()), "mock 输出目录必须为空")
    cache_path = out_dir / "mock_query_rewrites.json"
    require(cache_path.resolve() != Path(CACHE_PATH).resolve(), "mock 缓存不能使用正式路径")
    # 仅检查文件属性，绝不读取正式缓存内容；下面还拦截所有 open。
    def cache_stat():
        path = Path(CACHE_PATH)
        if not path.exists():
            return None
        info = path.stat()
        return {"size": info.st_size, "mtime_ns": info.st_mtime_ns,
                "ctime_ns": info.st_ctime_ns, "inode": info.st_ino}

    production_cache_before = cache_stat()
    mod = importlib.import_module("03_systems")
    comp = importlib.import_module("04_run_comparison")
    abl = importlib.import_module("06_ablation_b_class")
    prompt = importlib.import_module("09_prompt_ablation")
    scan = importlib.import_module("15b_bplus_scan50")
    captures = {"calls": [], "prompts": [], "retrieval_calls": [], "rewrite_requests": []}
    audit = Audit()
    docs = [{"id": f"mock-{city}-{i}", "text": f"{city}景点介绍。",
             "metadata": {"city": city, "type": "attraction"}, "distance": 0.0}
            for city in ("桂林市", "北海市", "南宁市") for i in range(6)]

    class MockCollection:
        metadata = {"test_data": True}

        def count(self):
            return len(docs)

        def get(self, include):
            return {"ids": [d["id"] for d in docs], "metadatas": [d["metadata"] for d in docs]}

    def init_base(self):
        self.model = mod.LLM_MODEL

    def init_rag(self, collection_name):
        init_base(self)
        self.collection_name = collection_name
        self.collection = MockCollection()
        self.embedder = SimpleNamespace(test_data=True)

    def retrieve(self, query, top_k=mod.TOP_K, city_filter=None, type_filter=None):
        captures["retrieval_calls"].append({"query": query, "top_k": top_k,
                                           "city_filter": city_filter, "type_filter": type_filter})
        selected = [d for d in docs if not city_filter or d["metadata"]["city"] == city_filter]
        result = copy.deepcopy(selected[:top_k])
        for d in result:
            if type_filter:
                d["metadata"]["type"] = type_filter
        return result

    def llm(self, system_prompt, user_prompt, temperature=0.3):
        captures["prompts"].append({"system": self.name, "system_prompt": system_prompt,
                                    "user_prompt": user_prompt, "temperature": temperature})
        return "这是隔离测试回答，仅用于验证结果组装。"

    def rewrite_create(**kwargs):
        captures["rewrite_requests"].append(copy.deepcopy(kwargs))
        raw = json.dumps(["桂林山水景点介绍", "北海海滨景点特色", "南宁城市游览方式"], ensure_ascii=False)
        if kwargs["messages"][1]["content"] == next(q["query"] for q in TEST_QUERIES if q["id"] == "F_07"):
            raw = F07_RAW
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=raw))])

    def answer_wrapper(original):
        def wrapped(self, *args, **kwargs):
            captures["calls"].append({"system": self.name, "args": list(args), "kwargs": copy.deepcopy(kwargs)})
            return original(self, *args, **kwargs)
        return wrapped

    def guard_open(original):
        def guarded(file, *args, **kwargs):
            if isinstance(file, (str, bytes, Path)):
                require(Path(file.decode() if isinstance(file, bytes) else file).resolve() != Path(CACHE_PATH).resolve(), "mock 禁止读写正式改写缓存")
            return original(file, *args, **kwargs)
        return guarded

    with ExitStack() as stack:
        stack.enter_context(patch.object(builtins, "open", guard_open(builtins.open)))
        stack.enter_context(patch.object(io, "open", guard_open(io.open)))
        stack.enter_context(patch.object(mod.BaseSystem, "__init__", init_base))
        stack.enter_context(patch.object(mod.BaseSystem, "_call_llm", llm))
        stack.enter_context(patch.object(mod.RAGSystem, "__init__", init_rag))
        stack.enter_context(patch.object(mod.RAGSystem, "retrieve", retrieve))
        stack.enter_context(patch("openai.OpenAI", return_value=SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=rewrite_create)))))
        stack.enter_context(patch.object(comp.time, "sleep", lambda seconds: None))
        stack.enter_context(patch.object(comp, "CACHE_PATH", str(cache_path)))
        # mock 不宣称通过真实模型断言；正式 15b 仍必须独立执行硬断言。
        stack.enter_context(patch.object(scan, "assert_models", return_value={"test_data": True, "models_mocked": True}))
        for cls in (mod.SystemA_PureLLM, mod.SystemB_StaticRAG,
                    mod.SystemC_ForecastRAG, mod.SystemBplus_AdvancedRAG):
            stack.enter_context(patch.object(cls, "answer", answer_wrapper(cls.answer)))
        write_json(cache_path, {})
        rewriter = QueryRewriter(cache_path=str(cache_path), strict=True)
        selector = CrossEncoderSelector(SimpleNamespace(predict=lambda pairs: list(range(len(pairs)))), "mock")
        bp = mod.SystemBplus_AdvancedRAG(rewriter=rewriter, selector=selector)
        # answer 已包装在原类上；04 默认构造时复用隔离实例，不加载正式缓存或模型。
        def bplus_factory(*args, **kwargs):
            return bp

        stack.enter_context(patch.object(mod, "SystemBplus_AdvancedRAG", bplus_factory))
        b = mod.SystemB_StaticRAG()

        def mark_result(path):
            payload = load_json(path)
            payload["test_data"] = True
            payload["queryset_sha256"] = queryset_sha256(TEST_QUERIES)
            Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return check_rows(payload["results"], TEST_QUERIES)

        def run15():
            require(scan.scan_retrieval(b, bp, TEST_QUERIES, out_dir=str(out_dir)), "15b 检索断言失败")
            paths = list(out_dir.glob("bplus_scan50_*.json"))
            require(len(paths) == 1, "mock 扫描文件不唯一")
            payload = load_json(paths[0])
            payload["test_data"] = True
            paths[0].write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            require(all(row["rewritten_queries"][0] == row["query"] for row in payload["rows"]), "缺实际改写变体")
            return check_rows(payload["rows"], TEST_QUERIES)

        # 先填满临时改写缓存，使 04 的逐题零 miss 断言保持有效。
        audit.check("15b_scan_passthrough", run15)

        def run04():
            path = out_dir / "comparison_MOCK.json"
            comp.run_experiments(TEST_QUERIES, str(path))
            payload = load_json(path)
            for row in payload["results"]:
                require(set(row["answers"]) == {
                    "SystemA_PureLLM", "SystemB_StaticRAG", "SystemBplus_AdvancedRAG",
                    "SystemC_CA_ForecastRAG"}, "04 mock系统名单不符")
                require(bool(row["answers"]["SystemBplus_AdvancedRAG"].get("retrieval_meta")),
                        f"04 B+ 缺非空 retrieval_meta: {row['id']}")
            require("run_meta" in payload, "04 缺 run_meta")
            run_meta = payload["run_meta"]
            require(run_meta["rewrite_cache_misses"] == 0, "04 改写缓存发生 miss")
            require(run_meta["n_gen_failed"] == 0, "04 mock 生成失败")
            require(run_meta["bplus_selector_info"]["degraded"] is False, "04 B+ selector 已降级")
            return mark_result(path)

        audit.check("04_passthrough", run04)

        def run06():
            systems = {"SystemC_ForecastRAG": mod.SystemC_ForecastRAG(),
                       "SystemC_CA_ForecastRAG": mod.SystemC_CA_ForecastRAG()}
            # 全题集测试行组装的六字段覆盖；正式 06 的 B 类筛选保持不变。
            rows = [abl.run_one_query(systems, q) for q in TEST_QUERIES]
            write_json(out_dir / "ablation_MOCK.json", {"test_data": True, "results": rows})
            return check_rows(rows, TEST_QUERIES)

        audit.check("06_passthrough", run06)
        for variant, template in prompt.VARIANTS.items():
            def run09(variant=variant, template=template):
                path = out_dir / f"prompt_{variant}_MOCK.json"
                prompt.run_one_variant(TEST_QUERIES, variant, template, str(path))
                return mark_result(path)
            audit.check(f"09_{variant}_passthrough", run09)

        def run_live_mock():
            require(scan.live_all(bp, TEST_QUERIES, out_dir=str(out_dir)), "15b mock 生成失败")
            paths = list(out_dir.glob("bplus_live50_*.json"))
            require(len(paths) == 1, "mock 生成文件不唯一")
            return mark_result(paths[0])

        audit.check("15b_answer_passthrough", run_live_mock)

        def capture_check():
            by_text = {q["query"]: q for q in TEST_QUERIES}
            require(len(captures["calls"]) == 13 * len(TEST_QUERIES), "answer 捕获数不足")
            require(len(captures["prompts"]) == len(captures["calls"]), "prompt 捕获数不匹配")
            for call in captures["calls"]:
                args, kwargs = call["args"], call["kwargs"]
                require(len(args) in (1, 2) and args[0] in by_text, "系统输入不是原题面")
                expected_city = by_text[args[0]]["city"]
                require((len(args) == 2 and not kwargs and args[1] == expected_city)
                        or (len(args) == 1 and kwargs == {"city": expected_city}), "系统收到额外参数")
            for record in captures["prompts"]:
                text = record["system_prompt"] + record["user_prompt"]
                require(not any(key in text for key in AUDIT_META_FIELDS), "prompt 出现元数据字段")
                require(not any(origin in text for origin in ("author_constructed", "seed_real", "controlled_expansion", "dureader")), "prompt 出现来源标签")
            allowed_queries = set(by_text) | {"桂林山水景点介绍", "北海海滨景点特色", "南宁城市游览方式",
                                               "桂林阳朔亲子游适合幼儿的景点", "龙脊梯田景区游览路线和特色",
                                               "带小孩去龙脊梯田的玩法体验"}
            require(bool(captures["retrieval_calls"]), "未捕获检索调用")
            for record in captures["retrieval_calls"]:
                require(record["query"] in allowed_queries, "检索输入不是题面或改写变体")
                require(not (set(record) & set(AUDIT_META_FIELDS)), "检索输入包含元数据")
            require(len(captures["rewrite_requests"]) == len(TEST_QUERIES), "mock 改写请求数不符")
            for request in captures["rewrite_requests"]:
                require(request["messages"] == [
                    {"role": "system", "content": REWRITE_SYSTEM.replace("{n}", "3")},
                    {"role": "user", "content": request["messages"][1]["content"]}], "改写 prompt 发生额外注入")
                require(request["messages"][1]["content"] in by_text, "改写输入不是原始题面")
            return {key: len(value) for key, value in captures.items()}

        audit.check("system_inputs_and_prompts", capture_check)

        def cache_check():
            require(cache_stat() == production_cache_before, "正式改写缓存被修改")
            report = rewriter.report()
            require(report["miss"] == 116 and report["hit"] == 232 and report["multi_array"] == 1,
                    f"缓存/合并计数不符: {report}")
            require(report["parse_fail"] == report["api_fail"] == 0, "mock 改写失败")
            require(report["multi_array_records"] == [{"query": next(q["query"] for q in TEST_QUERIES if q["id"] == "F_07"), "raw": F07_RAW}], "缺原始多数组记录")
            return {"temporary_cache": str(cache_path), "rewriter": report,
                    "production_cache_stat_before": production_cache_before,
                    "production_cache_stat_after": cache_stat(), "production_cache_content_read": False}

        audit.check("isolated_rewrite_cache", cache_check)

        def resume_check():
            source_path = out_dir / "comparison_MOCK.json"
            payload = load_json(source_path)
            before = json.dumps(payload["results"], ensure_ascii=False)
            n_calls = len(captures["calls"])
            comp.run_experiments(TEST_QUERIES, str(source_path), resume=True)
            resumed = load_json(source_path)
            require(json.dumps(resumed["results"], ensure_ascii=False) == before,
                    "已完成的resume修改了结果")
            require(resumed["run_meta"]["n_retry_rounds"] == payload["run_meta"]["n_retry_rounds"],
                    "已完成的resume增加了重试轮数")
            require(len(captures["calls"]) == n_calls, "已完成的resume发生了系统调用")
            # 04 重写顶层归档字段后，恢复全量审计所需的隔离测试标记。
            mark_result(source_path)
            # 用真实结果行构造跨版本题面，必须在模型初始化/系统调用之前拒绝。
            wrong = copy.deepcopy(payload)
            wrong["results"][0]["query"] += "（故意构造的版本差异）"
            wrong_path = out_dir / "resume_wrong_query_MOCK.json"
            write_json(wrong_path, wrong)
            # 09 必须使用自身变体的指纹，才能到达题面校验路径。
            prompt_wrong = load_json(out_dir / "prompt_medium_MOCK.json")
            prompt_wrong["results"][0]["query"] += "（故意构造的版本差异）"
            prompt_wrong_path = out_dir / "resume_wrong_query_prompt_medium_MOCK.json"
            write_json(prompt_wrong_path, prompt_wrong)
            for run in (
                    lambda: comp.run_experiments(TEST_QUERIES, str(wrong_path), resume=True),
                    lambda: prompt.run_one_variant(TEST_QUERIES, "medium", prompt.VARIANTS["medium"],
                                                   str(prompt_wrong_path), resume=True)):
                try:
                    run()
                except ValueError as exc:
                    require("题面" in str(exc), f"未因题面不一致而拒绝: {exc}")
                else:
                    raise AssertionError("04/09错误接受跨版本resume")
                require(len(captures["calls"]) == n_calls, "拒绝resume前发生了系统调用")
            wrong_config = copy.deepcopy(payload)
            wrong_config["run_meta"]["config_fingerprint"] += "_MOCK_MISMATCH"
            wrong_config_path = out_dir / "resume_wrong_config_MOCK.json"
            write_json(wrong_config_path, wrong_config)
            try:
                comp.run_experiments(TEST_QUERIES, str(wrong_config_path), resume=True)
            except ValueError as exc:
                require("配置指纹" in str(exc), f"未因配置指纹不一致而拒绝: {exc}")
            else:
                raise AssertionError("04错误接受配置指纹不一致的resume")
            require(len(captures["calls"]) == n_calls, "拒绝resume前发生了系统调用")
            return {"complete_resume": "PASS", "04_query_mismatch": "PASS",
                    "09_query_mismatch": "PASS", "04_config_mismatch": "PASS"}

        audit.check("04_09_resume_guard", resume_check)
    write_json(out_dir / "captured_inputs_MOCK.json", {"test_data": True, **captures})
    return audit.save(out_dir / "mock_audit.json", test_data=True,
                      queryset_sha256=queryset_sha256(TEST_QUERIES))


def git_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT)


def assigned_literal(source, name):
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"找不到字面量 {name}")


def final_audit(args):
    audit = Audit()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    expected = expected_table()
    by_id = {q["id"]: q for q in TEST_QUERIES}
    b_cities = {qid: [CITIES[c] for c in group.split(",")]
                for group, ids in B_CITY_TABLE.items() for qid in ids.split()}

    def composition():
        require(len(TEST_QUERIES) == len(by_id) == 116, "正式题集应为116个唯一ID")
        require(set(by_id) == set(expected), "题号集合与期望表不一致")
        categories = Counter(q["category"] for q in TEST_QUERIES)
        origins = Counter(q["origin"] for q in TEST_QUERIES)
        require(categories == dict(zip("ABCDEF", (36, 26, 18, 15, 12, 9))), f"类别计数不符: {categories}")
        require(origins == {"author_constructed": 48, "seed_real": 31,
                            "controlled_expansion": 26, "dureader": 11}, f"来源计数不符: {origins}")
        a_cities = Counter(q["city"] for q in TEST_QUERIES if q["category"] == "A")
        require(a_cities == {"桂林市": 13, "北海市": 13, "南宁市": 10}, "A类城市计数不符")
        coverage = {city: sorted({m for q in TEST_QUERIES if q["category"] == "A" and q["city"] == city for m in q["months"]})
                    for city in ("桂林市", "北海市", "南宁市")}
        require({city: len(ms) for city, ms in coverage.items()}
                == {"桂林市": 11, "北海市": 11, "南宁市": 9}, "A类月份覆盖不符")
        return {"categories": categories, "origins": origins, "a_cities": a_cities, "a_month_coverage": coverage}

    audit.check("composition", composition)
    for qid, values in expected.items():
        def check_expected(qid=qid, values=values):
            q = by_id[qid]
            require({k: q[k] for k in values} == values, f"逐题城市/月/偏好不符: {qid}")
            require(q["category"] == qid[0] and q["type"] == TYPE_BY_CAT[qid[0]], f"类别/类型不符: {qid}")
            require(all(type(m) is int and 1 <= m <= 12 for m in q["months"]), "非法月份")
            if qid[0] in "AB":
                require(len(q["months"]) == 1, "A/B不是单月")
            if qid[0] == "B":
                require(q["city"] is None, "B类city须为null")
            if qid[0] == "C":
                require(q["city"] in CITIES.values() and q["city"] is not None
                        and len(q["months"]) in (0, 2), "C类须单城两月或全年")
            return values
        audit.check(f"expected/{qid}", check_expected)

    def provenance():
        require(file_sha256(CANDIDATE) == CANDIDATE_SHA256, "候选文件SHA256改变")
        candidates = load_json(CANDIDATE)["questions"]
        baseline_source = git_bytes("test_queries.py").decode("utf-8")
        legacy = assigned_literal(baseline_source, "TEST_QUERIES")
        require(TEST_QUERIES_V1 == legacy, "V1旧50题内容改变")
        # 对字面量源码也逐字节检查，不能只满足 dict 相等。
        def literal_text(source, name):
            node = next(n for n in ast.parse(source).body if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
            return ast.get_source_segment(source, node.value)
        require(literal_text((ROOT / "test_queries.py").read_text(encoding="utf-8"), "TEST_QUERIES_V1")
                == literal_text(baseline_source, "TEST_QUERIES"), "V1字面量源码改变")
        by_candidate = {q["id"]: q for q in candidates}
        origins = {None: "author_constructed", "seed_real": "seed_real", "expanded": "controlled_expansion", "dureader_D": "dureader"}
        for old in candidates:
            if old["id"] in ("C_05", "C_06"):
                require(old["id"] not in by_id, "退出ID被复用")
                continue
            qid = RENAMES.get(old["id"], old["id"])
            q = by_id[qid]
            query = "2026年2月春节假期适合去南宁吗?" if qid == "A_NN_06" else old["query"]
            require(q["query"] == query, f"题面发生未授权变化: {qid}")
            require(q["origin"] == origins[old.get("origin")], f"来源映射不符: {qid}")
            if old["id"] in RENAMES:
                require(q.get("legacy_id") == old["id"], f"缺legacy_id: {qid}")
            else:
                require("legacy_id" not in q, f"多余legacy_id: {qid}")
            for key in ("source", "notes", "query_original", "source_url", "parent_id", "transform", "pool_id", "persona"):
                if old.get(key) not in (None, ""):
                    require(q.get(key) == old[key], f"来源字段变化: {qid}.{key}")
                else:
                    require(key not in q, f"可选字段缺省应为键不存在: {qid}.{key}")
            if old.get("origin") in ("seed_real", "expanded"):
                require(q["months"] == old["months"] and q["flow_pref"] == old["flow_pref"], f"种子/扩展既有值改变: {qid}")
        pool = {r["pool_id"]: r for r in map(json.loads, (ROOT / "data/query_pool/T3_dureader/candidates.jsonl").read_text(encoding="utf-8").splitlines())}
        additions = [("C_19", "T3-000028", "2026年去桂林，几月份最好？", 143471),
                     ("C_20", "T3-000035", "2026年去桂林旅游，什么季节最好？", 378931)]
        for qid, pid, query, source_id in additions:
            q, src = by_id[qid], pool[pid]
            require(q["query"] == query and q["query_original"] == src["question"]
                    and q["pool_id"] == pid and q["source"] == src["source"] == "DuReader2.0/zhidao.train"
                    and q["source_id"] == src["source_id"] == source_id and q["origin"] == "dureader", f"DuReader来源不符: {qid}")
        order = []
        for cat in "ABCDEF":
            order.extend(q["id"] for q in candidates if q["category"] == cat and q["id"] not in RENAMES and q["id"] not in ("C_05", "C_06"))
            if cat == "B":
                order.append("B_26")
            if cat == "C":
                order.extend(["C_16", "C_17", "C_18", "C_19", "C_20"])
        require([q["id"] for q in TEST_QUERIES] == order, "类内顺序或新ID追加顺序不符")
        manifest = load_json(ROOT / "data/query_pool/R13_finalize/change_manifest.json")
        require(manifest["candidate_sha256"] == CANDIDATE_SHA256
                and manifest["queryset_sha256"] == queryset_sha256(TEST_QUERIES), "manifest哈希不符")
        require(manifest["canonicalization"] == 'json.dumps(TEST_QUERIES, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")', "manifest规范化说明不符")
        require([r["formal_id"] for r in manifest["entries"]] == order, "manifest缺题或顺序不符")
        for entry in manifest["entries"]:
            q = by_id[entry["formal_id"]]
            sid = entry["source_id"]
            src = pool[sid] if sid.startswith("T3-") else by_candidate[sid]
            changes = {key: {"old_present": key in src, "old": src.get(key),
                             "new_present": key in q, "new": q.get(key)}
                       for key in src.keys() | q.keys()
                       if key not in src or key not in q or src[key] != q[key]}
            require(entry["origin"] == q["origin"] and entry["changes"] == changes, f"manifest字段差异不符: {q['id']}")
        require({r["source_id"] for r in manifest["exited"]} == {"C_05", "C_06"}
                and len(manifest["exited"]) == 2
                and all(r["formal_id"] is None and r["reason"] and r["original"] == by_candidate[r["source_id"]] for r in manifest["exited"]), "manifest退出记录不符")
        return {"candidate_sha256": CANDIDATE_SHA256, "queryset_sha256": queryset_sha256(TEST_QUERIES)}

    audit.check("provenance_manifest_and_query_diff", provenance)

    # 加载失败也记 FAIL；其余文件检查仍继续。
    modules = {}
    def load_modules():
        modules["da"] = importlib.import_module("17_da_extract")
        modules["rubric"] = importlib.import_module("20_eval_rubric")
        modules["cfg"] = modules["da"]._load_city_config()
        return {"loaded": ["17_da_extract", "20_eval_rubric"]}
    audit.check("load_audit_modules", load_modules)
    specs = {}
    for qid in expected:
        if qid[0] not in "ABC":
            continue
        def spec_check(qid=qid):
            spec = modules["da"].build_spec(by_id[qid], modules["cfg"])
            require(isinstance(spec, dict), f"非有效spec: {spec!r}")
            cities = b_cities[qid] if qid[0] == "B" else [expected[qid]["city"]]
            months = expected[qid]["months"] or list(range(1, 13))
            require(spec["cities"] == cities and spec["months"] == months, f"spec城市/月不符: {spec}")
            require(bool(spec.get("set_match")) == (qid in ANNUAL_IDS), "set_match不符")
            specs[qid] = spec
            return spec
        audit.check(f"17_spec/{qid}", spec_check)

    def specs_summary():
        require(len(specs) == 80 and sum(bool(s.get("set_match")) for s in specs.values()) == 10, "spec应为80题、10道全年")
        gl_nn = sum(set(s["cities"]) == {"桂林市", "南宁市"} for s in specs.values() if s["kind"] == "B")
        three = sum(len(s["cities"]) == 3 for s in specs.values() if s["kind"] == "B")
        require(gl_nn == 10 and three == 8, "B类两城/三城计数不符")
        return {"valid": 80, "annual": 10, "gl_nn_pair": gl_nn, "three_city": three}
    audit.check("17_spec_summary", specs_summary)

    fact_cards = {}
    fact_observations = {}
    def load_facts():
        rubric = modules["rubric"]
        modules["tab"] = rubric.load_forecast_tab()
        modules["fdoc"] = rubric.load_vectordb_module().forecast_to_document
    audit.check("load_forecast_for_fact_cards", load_facts)
    for qid in expected:
        def fact_check(qid=qid):
            rubric = modules["rubric"]
            card = rubric.build_fact_card(by_id[qid], modules["tab"], modules["fdoc"], modules["cfg"])
            count = rubric._count_fact_rows(card)
            truth_present = "【决策真值】" in card
            fact_cards[qid] = card
            forecast = None
            if qid in ANNUAL_IDS or qid == "D_06":
                forecast = 12
            elif qid.startswith("C_") and len(expected[qid]["months"]) == 2:
                forecast = 2
            elif qid in ("B_02", "B_05", "F_05"):
                forecast = {"B_02": 3, "B_05": 2, "F_05": 18}[qid]
            observation = {"actual_rows": count, "predicted_rows": forecast,
                           "matches_prediction": None if forecast is None else count == forecast,
                           "has_decision_truth": truth_present}
            if qid == "D_06":
                observation["predicted_decision_truth"] = False
                observation["truth_matches_prediction"] = not truth_present
            fact_observations[qid] = observation
            return observation
        audit.check(f"20_fact_card/{qid}", fact_check)
    write_json(out_dir / "fact_cards.json", {"cards": fact_cards, "observations": fact_observations,
                                            "note": "预测行数仅报告偏差，不作硬断言；不据此筛题"})

    def references():
        path = Path(args.reference).resolve()
        require(path != (ROOT / "data/references/reference_contexts.json").resolve(), "必须使用本轮新reference")
        refs = load_json(path)
        target_ids = {qid for qid in expected if qid[0] in "ABC"} - ANNUAL_IDS
        require(set(refs) == target_ids and len(refs) == 70, "reference缺题、多题或排除不符")
        docs = load_json(ROOT / "data/forecast_docs.json")
        id2text = {d["id"]: d["text"] for d in docs}
        for qid, row in refs.items():
            cities = b_cities[qid] if qid[0] == "B" else [expected[qid]["city"]]
            months = expected[qid]["months"]
            ids = [f"forecast-{city}-2026{month:02d}" for city in cities for month in months]
            require(row["cities"] == cities and row["months"] == months, f"reference城市/月不符: {qid}")
            require(row["doc_ids"] == ids and row["reference_contexts"] == [id2text[did] for did in ids], f"reference文档/文本不逐字一致: {qid}")
            require(row["n_refs"] == len(ids) and row["capped"] is False, f"reference计数/capped不符: {qid}")
        return {"generated": 70, "excluded": sorted(ANNUAL_IDS), "capped": 0,
                "unexplained_missing": 0, "file_sha256": file_sha256(path)}
    audit.check("13_actual_reference", references)

    def mock_input():
        payload = load_json(args.mock_results)
        require(payload.get("test_data") is True, "22输入未标test_data=true")
        require(payload.get("queryset_sha256") == queryset_sha256(TEST_QUERIES), "mock不是当前题集")
        require(payload["n_queries"] == 116, "mock n_queries不符")
        check_rows(payload["results"], TEST_QUERIES)
        for row in payload["results"]:
            for key in ("category", "type", "city"):
                require(row[key] == by_id[row["id"]][key], f"mock分类信息不符: {row['id']}")
            require(set(row["answers"]) == {"SystemA_PureLLM", "SystemB_StaticRAG",
                                            "SystemBplus_AdvancedRAG", "SystemC_CA_ForecastRAG"}, "mock系统名单不符")
        mock_audit = load_json(Path(args.mock_results).parent / "mock_audit.json")
        require(mock_audit.get("test_data") is True and mock_audit["n_fail"] == 0
                and mock_audit["queryset_sha256"] == queryset_sha256(TEST_QUERIES), "mock透传审计未全PASS")
        return {"sha256": file_sha256(args.mock_results), "n_queries": 116}
    audit.check("actual_mock_results", mock_input)

    def packs():
        first, second = map(Path, args.pack_dirs)
        require(first.resolve() != second.resolve(), "盲评包必须来自两个不同目录")
        expected_names = {"sample_ids.json", "key.json"} | {
            f"evaluator_{i}{suffix}" for i in range(1, 4)
            for suffix in (".md", "_scores.csv", "_claims.csv")}
        actual_first = {str(p.relative_to(first)) for p in first.rglob("*") if p.is_file()}
        actual_second = {str(p.relative_to(second)) for p in second.rglob("*") if p.is_file()}
        require(actual_first == actual_second == expected_names, "两套盲评包文件不完整或含额外文件")
        for name in sorted(expected_names):
            require((first / name).read_bytes() == (second / name).read_bytes(), f"22输出非逐字节一致: {name}")
        sample, key = load_json(first / "sample_ids.json"), load_json(first / "key.json")
        quota = dict(zip("ABCDEF", (8, 6, 5, 3, 5, 3)))
        exclude = {"A_GL_03", "B_04", "E_02", "D_01"}
        require(sample["n_total"] == len(sample["ids"]) == len(set(sample["ids"])) == 30, "盲评包须30题")
        require(sample["per_cat"] == quota and sample["sample_seed"] == sample["label_seed"] == 20261006
                and sample["evaluators"] == 3 and set(sample["exclude_ids"]) == exclude, "22配置被改变")
        require(set(sample["ids"]) <= set(by_id) and not (set(sample["ids"]) & exclude), "样本包含旧题/校准题")
        require(Counter(by_id[qid]["category"] for qid in sample["ids"]) == quota, "实际抽样类别配额不符")
        for data in (sample, key):
            require(Path(data["source_file"]).resolve() == Path(args.mock_results).resolve(), "22输入不是指定新题mock结果")
        mod22 = importlib.import_module("22_human_eval_pack")
        chosen = mod22.sample_ids(load_json(args.mock_results)["results"], quota, 20261006, exclude)
        require(sample["ids_by_category"] == chosen, "实际样本与固定种子配额不符")
        return {"n_questions": 30, "file_sha256": {name: file_sha256(first / name) for name in sorted(expected_names)}}
    audit.check("22_actual_packs_byte_equality", packs)

    def repro():
        original_dir = ROOT / "data/query_pool/T4_expand"
        repro_dir = Path(args.t4_repro_dir)
        require(repro_dir.resolve() != original_dir.resolve(), "T4复现必须写独立目录")
        expanded_sha = file_sha256(original_dir / "expanded.json")
        require(expanded_sha is not None and expanded_sha.startswith("fc9b7f61"), "T4 expanded原件哈希不符")
        require(file_sha256(repro_dir / "expanded.json") == expanded_sha, "expanded复现非逐字节相同")
        old, new = load_json(CANDIDATE), load_json(repro_dir / "queryset_v2_candidate.json")
        require(queryset_sha256(old["questions"]) == queryset_sha256(new["questions"]), "T4 questions逐字段/顺序不一致")
        old_meta, new_meta = copy.deepcopy(old["meta"]), copy.deepcopy(new["meta"])
        old_generated, new_generated = old_meta.pop("generated_from"), new_meta.pop("generated_from")
        require(old_meta == new_meta, "T4 meta存在非generated_from变化")
        diffs = []
        def diff_values(a, b, prefix):
            if isinstance(a, dict) and isinstance(b, dict):
                for key in sorted(a.keys() | b.keys()):
                    if key not in a or key not in b:
                        diffs.append({"path": f"{prefix}.{key}", "old": a.get(key), "new": b.get(key)})
                    else:
                        diff_values(a[key], b[key], f"{prefix}.{key}")
            elif a != b:
                diffs.append({"path": prefix, "old": a, "new": b})
        diff_values(old_generated, new_generated, "meta.generated_from")
        diff_values(load_json(original_dir / "run_meta.json"), load_json(repro_dir / "run_meta.json"), "run_meta")
        return {"expanded_sha256": expanded_sha, "questions_sha256": queryset_sha256(new["questions"]),
                "expected_environment_differences": diffs}
    audit.check("25_actual_reproduction", repro)

    def protected():
        fixed = ["03_systems.py", "config.py", "embedding_wrapper.py", "rerank_wrapper.py",
                 "17_da_extract.py", "20_eval_rubric.py", "21_llm_judge.py", "22_human_eval_pack.py",
                 "docs/PROJECT_STATE.md", "docs/EVIDENCE_INDEX.md",
                 "data/query_pool/seeds_manual_v1.json", "data/query_pool/expansion_rules_v1.json",
                 "data/references/reference_contexts.json"]
        tracked = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASELINE], cwd=ROOT).decode().splitlines()
        paths = set(fixed) | {path for path in tracked if path.startswith(("data/query_pool/T4_expand/", "data/query_pool/T3_dureader/", "data/results/"))}
        report, failures = {}, []
        for name in sorted(paths):
            try:
                baseline_hash = hashlib.sha256(git_bytes(name)).hexdigest()
                actual = file_sha256(ROOT / name)
                report[name] = {"baseline_sha256": baseline_hash, "actual_sha256": actual}
                if actual != baseline_hash:
                    failures.append(name)
            except Exception as exc:
                report[name] = {"error": f"{type(exc).__name__}: {exc}"}
                failures.append(name)
        write_json(out_dir / "protected_hashes.json", report)
        require(not failures, f"受保护文件有变化或缺失: {failures}")
        return report
    audit.check("protected_baseline_hashes", protected)
    return audit.save(out_dir / "audit_report.json", baseline_commit=BASELINE,
                      queryset_sha256=queryset_sha256(TEST_QUERIES),
                      inputs={"reference": str(args.reference), "pack_dirs": args.pack_dirs,
                              "mock_results": args.mock_results, "t4_repro_dir": args.t4_repro_dir},
                      fact_card_prediction_differences={qid: row for qid, row in fact_observations.items()
                                                        if row["matches_prediction"] is False
                                                        or row.get("truth_matches_prediction") is False})


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--mock-passthrough", action="store_true")
    modes.add_argument("--rewriter-test", action="store_true")
    parser.add_argument("--reference")
    parser.add_argument("--pack-dirs", nargs=2)
    parser.add_argument("--mock-results")
    parser.add_argument("--t4-repro-dir")
    parser.add_argument("--out-dir")
    args = parser.parse_args()
    if not args.rewriter_test and not args.out_dir:
        parser.error("--out-dir 必填")
    if not (args.mock_passthrough or args.rewriter_test):
        for name in ("reference", "pack_dirs", "mock_results", "t4_repro_dir"):
            if not getattr(args, name):
                parser.error(f"--{name.replace('_', '-')} 必填")
    with ExitStack() as stack:
        stack.enter_context(patch.object(socket.socket, "connect", no_network))
        stack.enter_context(patch.object(socket.socket, "connect_ex", no_network))
        stack.enter_context(patch.object(socket, "create_connection", no_network))
        if args.mock_passthrough:
            return mock_passthrough(args.out_dir)
        if args.rewriter_test:
            audit = rewriter_test()
            if args.out_dir:
                return audit.save(Path(args.out_dir) / "rewriter_test.json")
            print(json.dumps({"checks": audit.checks}, ensure_ascii=False, indent=2))
            return int(any(row["status"] == "FAIL" for row in audit.checks))
        return final_audit(args)


if __name__ == "__main__":
    raise SystemExit(main())
