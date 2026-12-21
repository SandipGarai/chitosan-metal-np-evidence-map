"""Statistical routines used in the paper (all fast, CPU only)."""
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf


# ------------------------------------------------------------- agreement
def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    cats = np.union1d(a, b)
    n = len(a)
    if n == 0:
        return np.nan
    po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def kappa_ci(a, b, reps=2000, seed=2026):
    """Cohen's kappa with percentile bootstrap 95% CI and raw agreement."""
    a, b = np.asarray(a), np.asarray(b)
    k = cohen_kappa(a, b)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(reps):
        idx = rng.integers(0, len(a), len(a))
        boots.append(cohen_kappa(a[idx], b[idx]))
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"kappa": k, "lo": lo, "hi": hi, "agree": float(np.mean(a == b)), "n": len(a)}


def landis_koch(k):
    if k is None or np.isnan(k):
        return "not estimable"
    for thr, lab in [(0, "poor"), (0.2, "slight"), (0.4, "fair"), (0.6, "moderate"), (0.8, "substantial")]:
        if k <= thr:
            return lab
    return "almost perfect"


def clopper_pearson(x, n, alpha=0.05):
    lo = 0.0 if x == 0 else stats.beta.ppf(alpha / 2, x, n - x + 1)
    hi = 1.0 if x == n else stats.beta.ppf(1 - alpha / 2, x + 1, n - x)
    return x / n if n else np.nan, lo, hi


# ------------------------------------------------------------- growth model
def growth_nb(counts: pd.DataFrame, year_col="year", count_col="n", base_year=2016):
    """Negative-binomial GLM  log E[n] = b0 + b1 (year - base).  Returns dict + fitted frame.
    The dispersion alpha is estimated by ML (statsmodels NegativeBinomial) and plugged into GLM."""
    d = counts.copy()
    d["t"] = d[year_col] - base_year
    X = sm.add_constant(d[["t"]])
    nbml = sm.NegativeBinomial(d[count_col], X).fit(disp=0)
    alpha = max(float(nbml.params["alpha"]), 1e-8)
    glm = sm.GLM(d[count_col], X, family=sm.families.NegativeBinomial(alpha=alpha)).fit()
    pois = sm.GLM(d[count_col], X, family=sm.families.Poisson()).fit()
    b1, se = glm.params["t"], glm.bse["t"]
    pred = glm.get_prediction(X).summary_frame(alpha=0.05)
    out = {
        "beta": b1, "se": se, "p": glm.pvalues["t"],
        "agr": (np.exp(b1) - 1) * 100,
        "agr_lo": (np.exp(b1 - 1.96 * se) - 1) * 100,
        "agr_hi": (np.exp(b1 + 1.96 * se) - 1) * 100,
        "alpha": alpha,
        "pois_dispersion": pois.pearson_chi2 / pois.df_resid,
        "doubling": np.log(2) / b1 if b1 > 0 else np.nan,
        "aic_nb": glm.aic, "aic_pois": pois.aic,
        "pseudo_r2": 1 - glm.deviance / glm.null_deviance,
    }
    fitted = d[[year_col, count_col]].copy()
    fitted["fit"], fitted["lo"], fitted["hi"] = pred["mean"].values, pred["mean_ci_lower"].values, pred["mean_ci_upper"].values
    return out, fitted


def growth_difference(c1, c2, label1="core", label2="included", base_year=2016):
    """Do two annual series grow at different rates? NB GLM with year x series interaction."""
    a = c1.assign(series=label1)
    b = c2.assign(series=label2)
    d = pd.concat([a, b], ignore_index=True)
    d["t"] = d["year"] - base_year
    d["s"] = (d["series"] == label2).astype(int)
    m = smf.glm("n ~ t * s", data=d, family=sm.families.NegativeBinomial(alpha=0.05)).fit()
    # re-estimate alpha by method of moments on Pearson residuals
    for _ in range(3):
        mu = m.fittedvalues
        alpha = max(((d["n"] - mu) ** 2 - mu).sum() / (mu ** 2).sum(), 1e-6)
        m = smf.glm("n ~ t * s", data=d, family=sm.families.NegativeBinomial(alpha=alpha)).fit()
    return {"ratio": np.exp(m.params["t:s"]), "lo": np.exp(m.conf_int().loc["t:s", 0]),
            "hi": np.exp(m.conf_int().loc["t:s", 1]), "p": m.pvalues["t:s"], "alpha": alpha}


# ------------------------------------------------------------- contingency
def adjusted_residuals(tab: pd.DataFrame):
    """Haberman (1973) adjusted standardized residuals."""
    obs = tab.to_numpy(float)
    n = obs.sum()
    r, c = obs.sum(1, keepdims=True), obs.sum(0, keepdims=True)
    exp = r @ c / n
    with np.errstate(divide="ignore", invalid="ignore"):
        adj = (obs - exp) / np.sqrt(exp * (1 - r / n) * (1 - c / n))
    return pd.DataFrame(adj, index=tab.index, columns=tab.columns), pd.DataFrame(exp, index=tab.index, columns=tab.columns)


def chisq_mc(tab: pd.DataFrame, reps=5000, seed=2026):
    """Pearson chi-square with Monte-Carlo p (fixed margins, Patefield via permutation)."""
    obs = tab.to_numpy(int)
    chi2, p_asym, dof, exp = stats.chi2_contingency(obs, correction=False)
    rows = np.repeat(np.arange(obs.shape[0]), obs.sum(1))
    cols = np.repeat(np.arange(obs.shape[1]), obs.sum(0))
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(reps):
        sim = np.zeros_like(obs)
        np.add.at(sim, (rows, rng.permutation(cols)), 1)
        e = exp
        ge += (((sim - e) ** 2 / e).sum() >= chi2 - 1e-9)
    n = obs.sum()
    v = np.sqrt(chi2 / (n * (min(obs.shape) - 1)))
    return {"chi2": chi2, "dof": dof, "p_mc": (ge + 1) / (reps + 1), "p_asym": p_asym, "cramers_v": v,
            "min_expected": exp.min(), "n": int(n)}


def bh(p):
    p = np.asarray(p, float)
    n = len(p)
    order = np.argsort(p)
    q = p[order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(q, 1)
    return out


# ------------------------------------------------------------- logistic model
def logistic(df, formula):
    """Binomial GLM (logit). Returns tidy table of odds ratios."""
    m = smf.glm(formula, data=df, family=sm.families.Binomial()).fit()
    ci = m.conf_int()
    tidy = pd.DataFrame({"term": m.params.index, "OR": np.exp(m.params.values),
                         "lo": np.exp(ci[0].values), "hi": np.exp(ci[1].values), "p": m.pvalues.values})
    lr = m.null_deviance - m.deviance
    p_lr = stats.chi2.sf(lr, m.df_model)
    return m, tidy, {"lr": lr, "df": int(m.df_model), "p_lr": p_lr, "n": int(m.nobs),
                     "mcfadden": 1 - m.deviance / m.null_deviance}


# ------------------------------------------------------------- log-odds
def log_odds_dirichlet(y1: pd.Series, y2: pd.Series, prior: pd.Series):
    """Monroe, Colaresi & Quinn (2008) weighted log-odds with informative Dirichlet prior.
    y1, y2, prior: counts indexed by term. Returns delta and z (positive = more typical of y2)."""
    terms = prior.index
    y1, y2 = y1.reindex(terms, fill_value=0), y2.reindex(terms, fill_value=0)
    a = prior / prior.sum() * 500.0       # prior strength (pseudo-counts)
    a0, n1, n2 = a.sum(), y1.sum(), y2.sum()
    l1 = np.log((y1 + a) / (n1 + a0 - y1 - a))
    l2 = np.log((y2 + a) / (n2 + a0 - y2 - a))
    delta = l2 - l1
    var = 1 / (y1 + a) + 1 / (y2 + a)
    return pd.DataFrame({"delta": delta, "z": delta / np.sqrt(var), "n1": y1, "n2": y2})
