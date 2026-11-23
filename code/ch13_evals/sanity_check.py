# sanity_check.py —— 评测流水线的自检
def validate_grader(known_cases: list[dict], grade_fn) -> None:
    """
    known_cases: [{"trace": ..., "expected_score": 0 或 1, "note": "..."}]
    用人工确认过的样本校准判分器。任何一条对不上，先修仪器，别跑评测。
    """
    bad = []
    for case in known_cases:
        got = grade_fn(case["trace"])
        if got is None:
            bad.append((case["note"], "未判分（不要默认当失败！）"))
        elif got != case["expected_score"]:
            bad.append((case["note"], f"期望 {case['expected_score']}，实际 {got}"))
    if bad:
        raise AssertionError("判分器自检未通过：\n" + "\n".join(f"- {n}: {r}" for n, r in bad))
    print("判分器自检通过")
