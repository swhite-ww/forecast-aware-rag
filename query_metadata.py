"""题集元数据只供结果归档和审计，不传给系统或 prompt。"""
import copy
import hashlib
import json
from pathlib import Path

META_FIELDS = ("months", "flow_pref", "origin", "legacy_id", "parent_id", "pool_id")


def carry_meta(q):
    """保留缺省键与显式 null 的区别，复制原值而不推断。"""
    return {key: copy.deepcopy(q[key]) for key in META_FIELDS if key in q}


def validate_resume(results, queries):
    """已完成题必须仍在当前输入中，且题面逐字相同。"""
    by_id = {q["id"]: q for q in queries}
    seen = set()
    for row in results:
        qid = row["id"]
        if qid in seen or qid not in by_id:
            raise ValueError(f"resume 题号重复或不在当前题集: {qid}")
        if row.get("query") != by_id[qid]["query"]:
            raise ValueError(f"resume 题面与当前题集不一致: {qid}")
        if carry_meta(row) != carry_meta(by_id[qid]):
            raise ValueError(f"resume 元数据与当前题集不一致: {qid}")
        seen.add(qid)


def queryset_sha256(queries):
    blob = json.dumps(queries, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def file_sha256(path):
    """文件缺失记为 null（例如尚未创建的改写缓存）。"""
    path = Path(path)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
