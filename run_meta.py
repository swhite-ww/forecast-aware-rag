"""运行归档共用的版本与指纹函数（仅标准库）。"""
import hashlib
import json
import subprocess
from pathlib import Path


def git_commit():
    """读取仓库提交号；失败时保留异常，不生成缺失的版本信息。"""
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parent,
        text=True,
    ).strip()
    if not commit:
        raise RuntimeError("git rev-parse HEAD 返回空提交号")
    return commit


def file_sha256(path):
    """文件缺失时直接抛出异常。"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def config_fingerprint(systems, prompt_variant, temperature, top_k, run_id, query_ids, extra=None):
    """系统与题号列表保留顺序，仅对配置对象的键排序。"""
    config = {
        "systems": systems,
        "prompt_variant": prompt_variant,
        "temperature": temperature,
        "top_k": top_k,
        "run_id": run_id,
        "query_ids": query_ids,
    }
    # clean 不增加键，保持 R14 及 09 的既有指纹逐字一致。
    if extra is not None:
        config["extra"] = extra
    blob = json.dumps(config, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()
