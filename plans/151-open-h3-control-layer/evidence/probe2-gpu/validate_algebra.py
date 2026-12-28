"""$0 CPU validation of the Probe 2 span-mass algebra (pure Python, no torch).

Mirrors probe2.py::_span_mass_online (block-wise, no [Q,K] tensor) against the
broker's `share` rule as `attention_broker.compose` @ 7e038ddd computes it.
Proves the block-wise pass is exact before the paid run.
"""
import math
import random

random.seed(1234)


def make(shape):
    return [[[random.gauss(0, 1) for _ in range(shape[-1])] for _ in range(shape[-2])]]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def online(q, k, v, start, end, gain, block):
    Q, D = len(q), len(q[0])
    K = len(k)
    scale = 1.0 / math.sqrt(D)
    m = [-math.inf] * Q
    l_span = [0.0] * Q
    l_rest = [0.0] * Q
    acc_span = [[0.0] * D for _ in range(Q)]
    acc_rest = [[0.0] * D for _ in range(Q)]
    for k0 in range(0, K, block):
        k1 = min(k0 + block, K)
        for i in range(Q):
            s = [dot(q[i], k[j]) * scale for j in range(k0, k1)]
            m_new = max(m[i], max(s))
            alpha = math.exp(m[i] - m_new) if m[i] != -math.inf else 0.0
            p = [math.exp(x - m_new) for x in s]
            l_span[i] *= alpha
            l_rest[i] *= alpha
            for d in range(D):
                acc_span[i][d] *= alpha
                acc_rest[i][d] *= alpha
            for idx, j in enumerate(range(k0, k1)):
                if start <= j < end:
                    l_span[i] += p[idx]
                    for d in range(D):
                        acc_span[i][d] += p[idx] * v[j][d]
                else:
                    l_rest[i] += p[idx]
                    for d in range(D):
                        acc_rest[i][d] += p[idx] * v[j][d]
            m[i] = m_new
    out = []
    for i in range(Q):
        other = ((l_span[i] + l_rest[i] - gain * l_span[i]) / l_rest[i]) if l_rest[i] > 0 else 1.0
        den = gain * l_span[i] + other * l_rest[i]
        out.append([(gain * acc_span[i][d] + other * acc_rest[i][d]) / den for d in range(D)])
    return out


def reference(q, k, v, start, end, gain):
    """`compose`: p'_j = gain*p_j on the span else other*p_j; other keeps total mass."""
    Q, D = len(q), len(q[0])
    K = len(k)
    scale = 1.0 / math.sqrt(D)
    out = []
    for i in range(Q):
        s = [dot(q[i], k[j]) * scale for j in range(K)]
        mx = max(s)
        e = [math.exp(x - mx) for x in s]
        z = sum(e)
        p = [x / z for x in e]
        held = sum(p[j] for j in range(K) if start <= j < end)
        rest = sum(p[j] for j in range(K) if not (start <= j < end))
        other = ((held + rest - gain * held) / rest) if rest > 0 else 1.0
        p2 = [p[j] * (gain if start <= j < end else other) for j in range(K)]
        z2 = sum(p2)
        p2 = [x / z2 for x in p2]
        out.append([sum(p2[j] * v[j][d] for j in range(K)) for d in range(D)])
    return out


Q, K, D, start, end, gain = 16, 16, 6, 3, 11, 0.5
q = make((1, 1, Q, D))[0]
k = make((1, 1, K, D))[0]
v = make((1, 1, K, D))[0]

worst = 0.0
for block in (1, 2, 3, 5, 7, 16):
    o = online(q, k, v, start, end, gain, block)
    r = reference(q, k, v, start, end, gain)
    d = max(abs(o[i][j] - r[i][j]) for i in range(Q) for j in range(D))
    worst = max(worst, d)
    print(f"block={block:2d}  max_abs_diff={d:.3e}  {'OK' if d < 1e-12 else 'FAIL'}")

print(f"\nWORST max_abs_diff across block sizes = {worst:.3e}")
print("RESULT:", "PASS" if worst < 1e-12 else "FAIL")
