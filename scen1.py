from personGenerator import newPersonScen1
import random

N = 1000
Y_TARGET = 600
W_TARGET = 600

AGGRESSIVENESS = .98

def decide(n, y, w, y1, w1) -> bool:
    """
    Lagrangian-relaxation accept/reject policy that minimizes rejections
    while maintaining feasibility when possible.

    Uses the Lagrangian score explicitly:
        score = λY * y1 + λW * w1 - ν
    with ν normalized to 1, and symmetric multipliers in the tight regime.

    Logic:
      - If both constraints are met: accept everyone (minimize rejections).
      - If tight (rY + rW > 1): accept if score >= 0, which reduces to
        accepting anyone with at least one attribute (both or singleton).
        Reject 'neither'.
      - If slack (rY + rW <= 1): accept everyone.
      - Feasibility guards: if every remaining seat must satisfy Y or W,
        reject candidates that don't satisfy that attribute.
    """
    # If already full, reject
    if n >= N:
        return False

    R = N - n
    RY = max(0, Y_TARGET - y)
    RW = max(0, W_TARGET - w)

    # If both constraints already met, accept all to minimize rejections
    if RY == 0 and RW == 0:
        return True

    # Hard feasibility guards: if every remaining seat must satisfy a constraint
    if RY == R and y1 == 0:
        return False
    if RW == R and w1 == 0:
        return False

    # Remaining ratios
    rY = RY / R if R > 0 else 0.0
    rW = RW / R if R > 0 else 0.0
    S = rY + rW

    # Slack regime: enough room to meet both constraints even with some 'neither'.
    # To minimize rejections, accept everyone.
    if S <= 1.0:
        return True

    # Tight regime: S > 1 ⇒ use Lagrangian score with symmetric multipliers.
    # λY = λW = 1 / (S - 1), ν = 1.
    lam = 1.0 / (S - 1.0)
    
    #original
    score = lam * (y1 + w1) - 1.0
    
    #score = .05 + lam * (y1 + w1) - 1.0 * min((n*2)/R,1)

    # Equivalent to: accept anyone with at least one attribute, reject 'neither'.
    return score + AGGRESSIVENESS >= 0.0



def montecarlo(trials=1000, verbose=False):
    """
    Run Monte Carlo to estimate average rejections and success rate.

    Returns
    -------
    dict with keys: avg_rejects, success_rate, examples
    """
    total_rejects = 0
    successes = 0
    examples = []
    minReject = float('inf')
    gamesBelow780 = 0

    for _ in range(trials):
        n = y = w = 0
        rejects = 0

        while n < N:
            y1, w1 = newPersonScen1()
            if decide(n, y, w, y1, w1):
                n += 1
                y += y1
                w += w1
            else:
                rejects += 1

        feasible = (y >= Y_TARGET and w >= W_TARGET)
        successes += int(feasible)
        total_rejects += rejects
        minReject = min(minReject, rejects)
        gamesBelow780 += (rejects <= 780)

        if verbose and len(examples) < 5:
            examples.append({"accepted": n, "young": y, "well": w, "rejects": rejects, "feasible": feasible})

    return {
        "avg_rejects": total_rejects / trials,
        "success_rate": successes / trials,
        "examples": examples,
        "minReject": minReject,
        "percentOfGamesBelow780": gamesBelow780/trials
    }


if __name__ == "__main__":
    # Quick smoke test
    # print(decide(1,0,1,0,0))

    stats = montecarlo(trials=10000, verbose=True)
    print(f"Aggresiveness: {AGGRESSIVENESS}")
    print("Average rejections per fill:", stats["avg_rejects"])
    print("Feasibility success rate:", stats["success_rate"])
    print("Lowest Reject:", stats["minReject"])
    print("% < 780:", stats["percentOfGamesBelow780"])
    for ex in stats["examples"]:
        print(ex)

