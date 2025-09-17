import math
import random
import numpy as np
from personGenerator import newPersonScen2

# -------------------------
# Problem Setup
# -------------------------
N = 1000  # capacity

ATTRS = ["techno_lover", "well_connected", "creative", "berlin_local"]
IDX = {name: i for i, name in enumerate(ATTRS)}

# Targets
TARGET = np.array([
    650,  # techno_lover
    450,  # well_connected
    300,  # creative
    750,  # berlin_local
], dtype=float)

# Marginals (relative frequencies)
P = np.array([
    0.6265,   # techno_lover
    0.47,     # well_connected
    0.06227,  # creative  (very rare!)
    0.398,    # berlin_local
], dtype=float)

# Correlation matrix (Pearson) — as provided
RHO_given = np.array([
    [ 1.0,       -0.469616933267432,  0.0946331703989159, -0.654940381560618 ],
    [-0.469616933267432,  1.0,         0.141972591404715,  0.572406780843645 ],
    [ 0.0946331703989159, 0.141972591404715, 1.0,          0.144464595056508 ],
    [-0.654940381560618,  0.572406780843645, 0.144464595056508, 1.0          ],
], dtype=float)

# Tweakable: how aggressive to be in tight regime (0.0 = baseline; 0.05–0.15 accepts slightly more)
AGGRESSIVENESS = 0.55

# -------------------------
# Numerics helpers
# -------------------------

def inv_norm_cdf(p: float) -> float:
    """
    Fast inverse CDF (probit) for standard normal.
    Acklam's algorithm. Accurate for p in (0,1).
    """
    if p <= 0.0:
        return -math.inf
    if p >= 1.0:
        return math.inf

    # Coefficients in rational approximations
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

    # Define break-points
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

def nearest_psd_correlation(R: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    """
    Project a symmetric matrix to the nearest correlation matrix (PSD with unit diagonal)
    by eigenvalue clipping (Higham-like simple approach).
    """
    # Symmetrize
    R = 0.5 * (R + R.T)
    # Eigen-decomposition
    w, V = np.linalg.eigh(R)
    w_clipped = np.maximum(w, eps)
    R_psd = (V * w_clipped) @ V.T
    # Normalize to correlation (unit diagonal)
    d = np.sqrt(np.clip(np.diag(R_psd), eps, None))
    R_corr = R_psd / np.outer(d, d)
    # Ensure exact symmetry and diag=1
    R_corr = 0.5 * (R_corr + R_corr.T)
    np.fill_diagonal(R_corr, 1.0)
    return R_corr


# -------------------------
# Lagrangian-like online decision rule (Scenario 2)
# -------------------------

def decide2(n, t, w, c, b, t1, w1, c1, b1) -> bool:
    """
    Online accept/reject using a Lagrangian-relaxation scoring rule.

    Inputs
    ------
    n          : current total accepted
    t,w,c,b    : current accepted counts for attributes (same order as person bits)
    t1,w1,c1,b1: candidate's attributes (0/1 each)

    Returns
    -------
    bool: True = accept, False = reject

    Policy
    ------
    - If all constraints are already met: accept everyone (minimize rejections).
    - Hard feasibility guards: if any attribute still needs EVERY remaining seat, reject
      any candidate missing that attribute.
    - Slack regime: if sum of required ratios <= 1, accept everyone (minimize rejections).
      (Sufficient condition; keeps the policy aggressive about reducing rejections.)
    - Tight regime: compute Lagrangian weights λ_i from remaining ratios and rarity:
         λ_i ∝ r_i / p_i  (rarity-adjusted deficit)
      Scale so the *scarcest singleton* sits at the threshold 1. Then:
         score = Σ λ_i * y_i(candidate)
         accept iff score ≥ 1 - AGGRESSIVENESS
      This strongly favors candidates that help the tightest constraints (e.g., creatives)
      while still accepting multi-attribute candidates broadly.
    """
    # Capacity guard
    if n >= N:
        return False

    # Current counts vector and candidate vector
    counts = np.array([t, w, c, b], dtype=float)
    cand   = np.array([t1, w1, c1, b1], dtype=float)

    # Remaining seats
    R = N - n
    if R <= 0:
        return False

    # Remaining deficits
    D = np.maximum(0.0, TARGET - counts)

    # All constraints met: accept everyone
    if np.all(D == 0):
        return True

    # Hard feasibility guards: if any deficit requires all remaining seats,
    # reject candidate missing that attribute.
    must_have = (D == R)
    if np.any(must_have & (cand == 0)):
        return False

    # Required ratios
    r = D / R  # componentwise
    S = float(np.sum(r))

    # Slack regime (sufficient, not necessary). In slack, accept all to minimize rejections.
    if S <= 1.0:
        return True

    # Tight regime: build Lagrangian weights
    # Rarity-adjusted deficit: heavier weight if deficit big and attribute rare
    eps = 1e-12
    w_raw = r / np.maximum(P, eps)

    # If everyone is satisfied except one attribute == slight deficit, w_raw will be sparse.
    # Scale so the scarcest singleton (max weight) hits threshold 1.
    w_max = float(np.max(w_raw))
    if w_max <= 0:
        # Degenerate: nothing needed — accept to minimize rejections
        return True

    lam = w_raw / w_max  # now max(lam_i) = 1.0
    # Lagrangian score (capacity price normalized to 1)
    score = float(np.dot(lam, cand))

    # Accept if score passes threshold; AGGRESSIVENESS in [0, 0.15] makes the policy looser
    return score >= (1.0 - AGGRESSIVENESS)

# -------------------------
# Monte Carlo to test
# -------------------------
def montecarlo_scen2(trials=1000, seed=None, verbose=False):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    total_rejects = 0
    successes = 0
    examples = []
    minReject = float('inf')
    maxReject = float('-inf')
    rejectsBelow3300 = 0

    for _ in range(trials):
        n = t = w = c = b = 0
        rejects = 0

        while n < N:
            t1, w1, c1, b1 = newPersonScen2()
            if decide2(n, t, w, c, b, t1, w1, c1, b1):
                n += 1
                t += t1
                w += w1
                c += c1
                b += b1
            else:
                rejects += 1

        feasible = (t >= TARGET[0] and w >= TARGET[1] and
                    c >= TARGET[2] and b >= TARGET[3])
        successes += int(feasible)
        total_rejects += rejects
        minReject = min(minReject, rejects)
        maxReject = max(maxReject, rejects)
        rejectsBelow3300 += (rejects < 3300)

        if verbose and len(examples) < 5:
            examples.append({
                "accepted": n, "techno_lover": t, "well_connected": w,
                "creative": c, "berlin_local": b,
                "rejects": rejects, "feasible": feasible
            })

    return {
        "avg_rejects": total_rejects / trials,
        "success_rate": successes / trials,
        "minReject": minReject,
        "maxReject": maxReject,
        "examples": examples,
        "pct below 3300": rejectsBelow3300 / trials
    }

if __name__ == "__main__":
    stats = montecarlo_scen2(trials=200, verbose=True)
    print(f'Aggressiveness: {AGGRESSIVENESS}')
    print("Average rejections per fill:", stats["avg_rejects"])
    print("Feasibility success rate:", stats["success_rate"])
    print("Max Rejects:", stats["maxReject"])
    print("Min Rejects", stats["minReject"])
    print("Pct below 3300:", stats['pct below 3300'])
    for ex in stats["examples"]:
        print(ex)