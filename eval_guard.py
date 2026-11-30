"""下游评估共用的生成失败判定（仅标准库，无第三方依赖）。"""


def generation_failure(ans) -> str | None:
    if not isinstance(ans, dict):
        return "not_a_dict"
    if "error" in ans:
        return f"error: {ans['error']}"
    if "response" not in ans:
        return "missing_response"
    if not isinstance(ans["response"], str):
        return "response_not_str"
    if not ans["response"].strip():
        return "empty_response"
    return None


def precheck_answers(results, systems) -> list[tuple[object, str, str]]:
    failures = []
    for row in results:
        qid = row.get("id", row.get("query_id", ""))
        answers = row.get("answers") or {}
        for system in systems:
            reason = (generation_failure(answers[system])
                      if system in answers else "missing_system")
            if reason is not None:
                failures.append((qid, system, reason))
    return failures
