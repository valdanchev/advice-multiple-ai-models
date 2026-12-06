"""Bayesian benchmark under the shared-signal model (SI Appendix, S12). Each model reports a shared signal with
probability rho and otherwise its own signal; the own signal's accuracy is set so that each model's overall accuracy
stays at its observed value, p_own = (p - rho * mean(p)) / (1 - rho). Loaded by benchmark.py and bench_qrange.py."""
import itertools
import numpy as np
L = "ABCDEFGHIJ"; M = ("ChatGPT", "Claude", "Llama")
def posterior(nopt, init, advice, ps, q, rho):
    """advice: list of option indices (one per advisor); ps: accuracies. Exact enumeration over which advisors report the shared signal."""
    prior = np.full(nopt, (1 - q) / (nopt - 1)); prior[init] = q
    pc = float(np.mean(ps)); n = len(advice); lik = np.zeros(nopt); po = [(p_ - rho * pc) / (1 - rho) for p_ in ps]
    for t in range(nopt):
        tot = 0.0
        for k in range(n + 1):
            for S in itertools.combinations(range(n), k):
                w = rho ** k * (1 - rho) ** (n - k)
                if k:
                    vals = {advice[i] for i in S}
                    if len(vals) > 1: continue
                    s = vals.pop(); w *= pc if s == t else (1 - pc) / (nopt - 1)
                for i in range(n):
                    if i in S: continue
                    w *= po[i] if advice[i] == t else (1 - po[i]) / (nopt - 1)
                tot += w
        lik[t] = tot
    post = prior * lik; return post / post.sum()
def bench(r, rho, qshift, H, params, Q):
    """Benchmark decision for one trial: (switch, final answer, posterior probability of the key)."""
    nopt = len(H[r["item"]]["opts"]); q = min(max(Q[r.subject] + qshift, 0.01), 0.99)
    if r.n_llm == 1:
        src = [m for m in M if r["adv_" + m] == r.single_adv] or [r.single_label]
        adv = [L.index(r.single_adv)]; ps = [params["p"][r.subject][src[0]]]
    else:
        pairs = [(L.index(r["adv_" + m]), params["p"][r.subject][m]) for m in M if r["adv_" + m] != "X"]
        adv = [a for a, _ in pairs]; ps = [p for _, p in pairs]
    post = posterior(nopt, L.index(r.init), adv, ps, q, rho)
    best = max(set(adv), key=lambda a: post[a])
    opt_switch = int(best != L.index(r.init) and post[best] > post[L.index(r.init)])
    return opt_switch, L[best] if opt_switch else r.init, float(post[L.index(r.key)])
