import math
import random
import numpy as np
from personGenerator import newPersonScen3

# -------------------------
# Problem Setup
# -------------------------
N = 1000  # capacity

ATTRS = [
    "underground_veteran",  # u
    "international",         # i
    "fashion_forward",       # f
    "queer_friendly",        # q (very rare)
    "vinyl_collector",       # v (very rare)
    "german_speaker",        # g
]
IDX = {name: i for i, name in enumerate(ATTRS)}

# Targets (min counts in accepted 1000)
TARGET = np.array([
    500,  # underground_veteran
    650,  # international
    550,  # fashion_forward
    250,  # queer_friendly  (very rare)
    200,  # vinyl_collector (very rare)
    800,  # german_speaker
], dtype=float)

# Marginals (relative frequencies)
P = np.array([
    0.6795,   # underground_veteran
    0.5735,   # international
    0.691,    # fashion_forward
    0.04614,  # queer_friendly  (very rare)
    0.04454,  # vinyl_collector (very rare)
    0.4565,   # german_speaker
], dtype=float)

# Correlation matrix (as provided)
RHO_given = np.array([
    [ 1.0,        -0.0811017577715299, -0.169656347550531,   0.0371992837675389,  0.0722352115638984,  0.111887667034228 ],
    [-0.0811017577715299,  1.0,          0.375711059360155,   0.00366933143887117, -0.0308324709818108, -0.71725293825194 ],
    [-0.169656347550531,    0.375711059360155, 1.0,          -0.00345309267933775, -0.110247196063585, -0.35210244615974 ],
    [ 0.0371992837675389,   0.00366933143887117,-0.00345309267933775, 1.0,           0.479906408031673,  0.047973811326805 ],
    [ 0.0722352115638984,  -0.0308324709818108,-0.110247196063585,    0.479906408031673, 1.0,            0.099844522862699 ],
    [ 0.111887667034228,   -0.71725293825194,  -0.35210244615974,     0.047973811326805, 0.099844522862699, 1.0 ],
], dtype=float)

# Tweakable aggressiveness: relaxes the acceptance threshold in the tight regime.
# For this extremely tight scenario, you might try 0.00, 0.05, or 0.10 and compare.
#.53 seems about best 4220 min and 5160 avg
AGGRESSIVENESS = 0.45

# -------------------------
# Numerics utils
# -------------------------

def inv_norm_cdf(p: float) -> float:
    """
    Fast inverse CDF (probit) for standard normal (Acklam's algorithm).
    Accurate for p in (0,1) without SciPy.
    """
    if p <= 0.0:
        return -math.inf
    if p >= 1.0:
        return math.inf

    a = [-3.969683028665376e+01, 2.209460984245205e+02,
         -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239]
    b = [-5.447609879822406e+01, 1.615858368580409e+02,
         -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01,
         -2.400758277161838, -2.549732539343734,
          4.374664141464968,  2.938163982698783]
    d = [7.784695709041462e-03, 3.224671290700398e-01,
         2.445134137142996,  3.754408661907416]

    plow  = 0.02425
    phigh = 1 - plow

    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
               ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1)
    elif p <= phigh:
        q = p - 0.5
        r = q*q
        return (((((a[0]*r + a[1])*r + a[2])*r + a[3])*r + a[4])*r + a[5]) * q / \
               (((((b[0]*r + b[1])*r + b[2])*r + b[3])*r + b[4])*r + 1)
    else:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
                 ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1)

def dampen_correlations(rho: np.ndarray, factor: float = 0.7) -> np.ndarray:
    """
    Dampen correlations by a factor to make the problem slightly harder
    without going to the extreme of full tetrachoric mapping.
    """
    # Keep diagonal as 1.0, scale off-diagonal by factor
    rho_damped = np.eye(rho.shape[0]) + factor * (rho - np.eye(rho.shape[0]))
    return nearest_psd_correlation(rho_damped)

def nearest_psd_correlation(R: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    """
    Project a symmetric matrix to the nearest PSD correlation matrix:
      - symmetrize
      - eigenvalue clipping
      - re-normalize to unit diagonal
    """
    R = 0.5 * (R + R.T)
    w, V = np.linalg.eigh(R)
    w_clipped = np.maximum(w, eps)
    R_psd = (V * w_clipped) @ V.T
    d = np.sqrt(np.clip(np.diag(R_psd), eps, None))
    R_corr = R_psd / np.outer(d, d)
    R_corr = 0.5 * (R_corr + R_corr.T)
    np.fill_diagonal(R_corr, 1.0)
    return R_corr




# -------------------------
# Lagrangian-like online decision rule (Scenario 3)
# -------------------------

def decide3(n, u, i, f, q, v, g, u1, i1, f1, q1, v1, g1) -> bool:
    """
    Online accept/reject using a Lagrangian-relaxation scoring rule generalized to 6 attributes.

    Inputs
    ------
    n                  : current total accepted
    u,i,f,q,v,g        : current accepted counts for attributes
    u1,i1,f1,q1,v1,g1  : candidate's attributes (0/1 each)

    Returns
    -------
    bool: True = accept, False = reject

    Policy
    ------
    - If all constraints are met: accept everyone (minimize rejections).
    - Hard feasibility guards: if any attribute needs EVERY remaining seat, reject
      candidates missing that attribute.
    - Slack regime: if sum of required ratios <= 1, accept everyone (minimize rejections).
    - Tight regime: compute Lagrangian weights λ_i from remaining ratios and rarity:
         λ_i ∝ r_i / p_i  (rarity-adjusted deficit)
      Normalize so the scarcest singleton has λ=1. Then:
         score = Σ λ_i * y_i(candidate)
         accept iff score ≥ 1 - AGGRESSIVENESS
    """

    # Capacity guard
    if n >= N:
        return False

    counts = np.array([u, i, f, q, v, g], dtype=float)
    cand   = np.array([u1, i1, f1, q1, v1, g1], dtype=float)

    R = N - n
    if R <= 0:
        return False

    # Remaining deficits
    D = np.maximum(0.0, TARGET - counts)

    # All constraints met: accept everyone
    if np.all(D == 0):
        return True

    # Hard feasibility guards: if any deficit requires all remaining seats,
    # you must reject candidates missing that attribute.
    must_have = (D == R)
    if np.any(must_have & (cand == 0)):
        return False

    # Required ratios for the remainder
    r = D / R
    S = float(np.sum(r))

    # Slack regime: be selective when pairs will be tight near the end.
    # If S is comfortably slack, accept most; but do not blanket-accept
    # candidates that do not contribute to any remaining deficit.
    if S <= 1.0:
        contributes = (
            (u1 and D[IDX["underground_veteran"]] > 0) or
            (i1 and D[IDX["international"]] > 0) or
            (f1 and D[IDX["fashion_forward"]] > 0) or
            (q1 and D[IDX["queer_friendly"]] > 0) or
            (v1 and D[IDX["vinyl_collector"]] > 0) or
            (g1 and D[IDX["german_speaker"]] > 0)
        )
        if contributes:
            return True
        # If no contribution, keep evaluating with tight-rule below

    # Tight regime: rarity-adjusted multipliers
    eps = 1e-12
    w_raw = r / np.maximum(P, eps)    # heavier weight if big deficit & rare attribute
    w_max = float(np.max(w_raw))

    # Degenerate safety (shouldn't happen if S>1 but keep robust)
    if w_max <= 0:
        return True

    lam = w_raw / w_max               # normalize so max λ_i = 1

    # Lagrangian score (capacity price normalized to 1)
    score = float(np.dot(lam, cand))

    # Joint-demand boost for (international ∧ german_speaker)
    # These two are negatively correlated and often bind together near the end.
    idx_i = IDX["international"]
    idx_g = IDX["german_speaker"]
    r_i = float(r[idx_i])
    r_g = float(r[idx_g])
    # Lower bound on intersection requirement to hit both targets in remaining seats
    joint_needed_ratio = max(0.0, r_i + r_g - 1.0)
    if joint_needed_ratio > 0:
        # Estimate population P(i∧g) from Bernoulli corr approx
        p_i = float(P[idx_i])
        p_g = float(P[idx_g])
        rho_ig = float(RHO_given[idx_i, idx_g])
        cov_ig = rho_ig * math.sqrt(p_i * (1.0 - p_i) * p_g * (1.0 - p_g))
        p_ig = max(1e-6, min(1.0, p_i * p_g + cov_ig))
        # Pressure term: how hard it is to satisfy joint demand
        pressure = joint_needed_ratio / p_ig
        # Normalize pressure into a manageable boost scale
        pressure = min(2.0, pressure)  # cap to avoid runaway
        if i1 and g1:
            # Boost candidates that satisfy the joint need
            score += 0.5 * pressure   # half-weight relative to capacity price
        else:
            # Mildly penalize singletons to preserve capacity for joint picks
            has_singleton = (i1 and not g1) or (g1 and not i1)
            if has_singleton:
                score -= 0.25 * min(2.0, pressure)

    # Accept if the weighted attribute contribution passes the threshold
    return score >= (1.0 - AGGRESSIVENESS)

# -------------------------
# Monte Carlo to test
# -------------------------

def montecarlo_scen3(trials=200, seed=None, verbose=False):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    total_rejects = 0
    successes = 0
    examples = []
    minReject = float('inf')
    maxReject = float('-inf')

    for _ in range(trials):
        n = u = i = f = q = v = g = 0
        rejects = 0

        while n < N:
            # print(rejects) if rejects % 10 == 0 else None
            u1, i1, f1, q1, v1, g1 = newPersonScen3()
            # print(f"GameState is {u}, {i}, {f}, {q}, {v}. {g}")
            if decide3(n, u, i, f, q, v, g, u1, i1, f1, q1, v1, g1):
                n += 1
                u += u1
                i += i1
                f += f1
                q += q1
                v += v1
                g += g1
            else:
                rejects += 1

        feasible = (u >= TARGET[0] and i >= TARGET[1] and
                    f >= TARGET[2] and q >= TARGET[3] and
                    v >= TARGET[4] and g >= TARGET[5])

        successes += int(feasible)
        total_rejects += rejects
        minReject = min(minReject, rejects)
        maxReject = max(maxReject, rejects)

        if verbose and len(examples) < 5:
            examples.append({
                "accepted": n,
                "underground_veteran": u,
                "international": i,
                "fashion_forward": f,
                "queer_friendly": q,
                "vinyl_collector": v,
                "german_speaker": g,
                "rejects": rejects,
                "feasible": feasible
            })

    return {
        "avg_rejects": total_rejects / trials,
        "success_rate": successes / trials,
        "minReject": minReject,
        "maxReject": maxReject,
        "examples": examples
    }

if __name__ == "__main__":
    stats = montecarlo_scen3(trials=1000, verbose=True)
    print("Average rejections per fill:", stats["avg_rejects"])
    print("Feasibility success rate:", stats["success_rate"])
    print("Max Rejects:", stats["maxReject"])
    print("Min Rejects", stats["minReject"])
    for ex in stats["examples"]:
        print(ex)