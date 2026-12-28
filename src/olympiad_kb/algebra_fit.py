"""有限节点上的最佳一致逼近与加权平方误差。所有运算使用精确有理数。

仅限 0 ≤ d ≤ 6 且 d+2 ≤ 节点数 ≤ 16。输入可为整数、整数文本、
分数文本或有限小数文本。每个整数、分子、分母或小数的总位数至多 12。
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import comb, prod
import re


MAX_NODES = 16
MAX_DEGREE = 6
MAX_DIGITS = 12
_TOKEN = re.compile(r"[+-]?(?:[0-9]+(?:/[0-9]+)?|[0-9]*\.[0-9]+)")


def _number(value):
    if type(value) is int:
        if abs(value) >= 10**MAX_DIGITS:
            raise ValueError(f"整数至多 {MAX_DIGITS} 位")
        return Fraction(value)
    if not isinstance(value, str):
        raise ValueError("只接受整数或有理数文本，小数请用字符串输入")
    token = value.strip()
    if len(token) > 2*MAX_DIGITS+2 or not _TOKEN.fullmatch(token):
        raise ValueError("请使用整数、分母为正整数的分数或有限小数文本")
    pieces = token.lstrip("+-").replace(".", "").split("/")
    if any(len(block) > MAX_DIGITS for block in pieces):
        raise ValueError(f"分子、分母各至多 {MAX_DIGITS} 位，小数合计至多 {MAX_DIGITS} 位")
    if len(pieces) == 2 and not int(pieces[1]):
        raise ValueError("分母不能为零")
    return Fraction(token)


def _evaluate(coefficients, t):
    value = Fraction(0)
    for c in reversed(coefficients):
        value = value*t + c
    return value


def _interpolate(points):
    """依次加上前面各节点都为零的一项，使当前点也取指定值。"""
    coefficients = [Fraction(0)] * len(points)
    basis = [Fraction(1)]
    for t, value in points:
        delta = (value - _evaluate(coefficients, t)) / _evaluate(basis, t)
        for j, b in enumerate(basis):
            coefficients[j] += delta*b
        basis = [a-t*b for a, b in zip([0]+basis, basis+[0])]
    return coefficients


def _best_subset(xs, ys, size):
    # 拉格朗日首项权为 1 / ∏(x_i − x_j)。复用各对节点的倒差。
    inv = [[1/(x-z) if x != z else None for z in xs] for x in xs]
    best = Fraction(-1)
    for indices in combinations(range(len(xs)), size):
        raw = [prod(inv[i][j] for j in indices if i != j) for i in indices]
        total = sum(map(abs, raw))
        dot = sum(c*ys[i] for i, c in zip(indices, raw))
        if abs(dot) > best*total:
            best = abs(dot)/total
            scale = 1/total if dot >= 0 else -1/total
            chosen = indices
            weights = [scale*c for c in raw]
    return best, chosen, weights


def fit(nodes, values, degree):
    """求有限网格上次数不超过 degree 的最佳一致逼近。

    nodes 严格递增，values 等长，数值格式及规模见模块说明。
    coefficients 按幂次从低到高排列，residuals 为给定值减去拟合值。
    active_indices 从零计数，仅标出一组 d+2 点的证明，未列入者权重为零。
    并列时按下标字典序取第一组。worst_nodes 包含全部达到最大误差的点。
    分数以整数或既约分数字符串返回，不经浮点数。
    """
    if type(degree) is not int or not 0 <= degree <= MAX_DEGREE:
        raise ValueError(f"degree 须为 0 至 {MAX_DEGREE} 的整数")
    if not isinstance(nodes, (list, tuple)) or not isinstance(values, (list, tuple)):
        raise ValueError("节点和值须分别放在列表中")
    n = len(nodes)
    size = degree + 2
    if len(values) != n:
        raise ValueError("节点个数与函数值个数不一致")
    if not size <= n <= MAX_NODES:
        raise ValueError(f"节点数应在 {size} 至 {MAX_NODES} 之间")
    xs = list(map(_number, nodes))
    ys = list(map(_number, values))
    if any(a >= b for a, b in zip(xs, xs[1:])):
        raise ValueError("节点必须严格递增且不能重复")

    error, chosen, signed = _best_subset(xs, ys, size)
    # 等号要求 e_i 与 w_i 同号且等幅。最高次系数为零，前 d+1 点已足够。
    points = [(xs[i], ys[i] - (error if w > 0 else -error)) for i, w in zip(chosen, signed)]
    coefficients = _interpolate(points[:-1])
    residuals = [y - _evaluate(coefficients, x) for x, y in zip(xs, ys)]
    q = list(map(abs, signed))
    moments = [sum(w*xs[i]**k for i, w in zip(chosen, signed)) for k in range(degree+1)]
    dot = sum(w*ys[i] for i, w in zip(chosen, signed))
    quadratic = sum(v*residuals[i]**2 for i, v in zip(chosen, q))
    if (sum(q) != 1 or any(moments) or dot != error or quadratic != error**2
            or any(w*residuals[i] != abs(w)*error for i, w in zip(chosen, signed))
            or max(map(abs, residuals)) != error):
        raise ArithmeticError("有理数复算未通过，不能报告最优值")

    full = [Fraction(0)]*n
    for i, w in zip(chosen, signed):
        full[i] = w
    return {
        "full_signed_weights": list(map(str, full)),
        "full_quadratic_weights": [str(abs(w)) for w in full],
        "nodes": list(map(str, xs)),
        "values": list(map(str, ys)),
        "degree": degree,
        "error": str(error),
        "coefficients": list(map(str, coefficients)),
        "residuals": list(map(str, residuals)),
        "active_indices": list(chosen),
        "active_nodes": [str(xs[i]) for i in chosen],
        "worst_nodes": [str(x) for x, r in zip(xs, residuals) if abs(r) == error],
        "signed_weights": list(map(str, signed)),
        "quadratic_weights": list(map(str, q)),
        "signed_moments": list(map(str, moments)),
        "weighted_value": str(dot),
        "quadratic_error": str(quadratic),
        "subsets_checked": comb(n, size),
        "explanation": [
            "只在给定的有限节点上比较。系数按升幂排列，残差为给定值减拟合值。下标从 0 起算。",
            "每选 d+2 点，取 1/∏_{j≠i}(xᵢ−xⱼ) 并使绝对值之和为 1。它们提取插值式的最高次项，故能消去所有次数不超过 d 的多项式。",
            f"选取下界最大的一组，调整整体符号后 Σwᵢyᵢ={error}。对任意候选 P，残差 eᵢ=yᵢ−P(xᵢ) 满足 Σwᵢeᵢ={error}，故最大绝对残差至少为 {error}。",
            ("误差为零。前 d+1 点插值后逐点核实全网格精确拟合，所列权重仅选用其中一组。"
             if not error else
             f"令入选点的残差随权重正负交错，绝对值均为 {error}。用前 d+1 个入选点插值，再检查全网格，最大绝对残差确为 {error}。"),
            f"固定 qᵢ=|wᵢ|，未入选点取零。柯西不等式给出 Σqᵢeᵢ² ≥ (Σwᵢeᵢ)² = {quadratic}，因为 Σqᵢ=1。本次拟合在每个正权点上残差平方均为 {quadratic}，所以达到该下界。"
        ],
    }
