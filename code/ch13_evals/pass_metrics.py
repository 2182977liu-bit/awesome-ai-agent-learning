# pass_metrics.py —— pass@k 与 pass^k 的无偏估计
from math import comb


def pass_at_k(n: int, c: int, k: int) -> float:
    """k 次里至少成功一次的概率。n=总次数, c=成功次数。"""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_pow_k(n: int, c: int, k: int) -> float:
    """k 次全部成功的概率。这才是生产环境该看的指标。"""
    if c < k:
        return 0.0
    return comb(c, k) / comb(n, k)


def summarize(results: dict[str, list[bool]], k: int = 8) -> None:
    """results: {任务名: [每次是否成功, ...]}"""
    at_k, pow_k = [], []
    print(f"{'任务':<24}{'次数':>5}{'成功':>5}{'pass@k':>10}{'pass^k':>10}")
    print("-" * 56)
    for task, runs in results.items():
        n, c = len(runs), sum(runs)
        a, p = pass_at_k(n, c, k), pass_pow_k(n, c, k)
        at_k.append(a)
        pow_k.append(p)
        print(f"{task:<24}{n:>5}{c:>5}{a:>10.3f}{p:>10.3f}")
    print("-" * 56)
    print(f"{'平均':<24}{'':>5}{'':>5}{sum(at_k)/len(at_k):>10.3f}{sum(pow_k)/len(pow_k):>10.3f}")


if __name__ == "__main__":
    demo = {
        "改签订单": [True, True, False, True, True, True, False, True, True, True],
        "退票退款": [True, False, True, True, False, True, True, True, False, True],
    }
    summarize(demo, k=8)
