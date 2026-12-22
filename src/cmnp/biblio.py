"""Bibliometric helpers: keyword cleaning, co-occurrence network, Bradford zones."""
import re
import itertools
from collections import Counter
import numpy as np
import pandas as pd
import networkx as nx

SYNONYMS = {
    r"^(silver nanoparticles?|agnps?|ag nps?|ag nanoparticles?|silver nanoparticles \(agnps\)|nanosilver|silver)$": "silver nanoparticles",
    r"^(copper nanoparticles?|cunps?|cu nps?|cu nanoparticles?|copper)$": "copper nanoparticles",
    r"^(copper oxide nanoparticles?|cuo nanoparticles?|cuonps?|cuo nps?|cuo|copper oxide)$": "copper oxide nanoparticles",
    r"^(zinc oxide nanoparticles?|zno nanoparticles?|znonps?|zno nps?|zno|zinc oxide)$": "zinc oxide nanoparticles",
    r"^(chitosan nanoparticles?|chitosan nps?|cs ?nps?|nano-?chitosan|nanochitosan)$": "chitosan nanoparticles",
    r"^(chitosans?|cs)$": "chitosan",
    r"^(nanoparticles?|nps?)$": "nanoparticles",
    r"^(nanocomposites?|nano-composites?)$": "nanocomposite",
    r"^(antifungal|antifungal activity|antifungal activities|antifungal properties)$": "antifungal activity",
    r"^(antibacterial|antibacterial activity|antibacterial activities|antibacterial properties)$": "antibacterial activity",
    r"^(antimicrobial|antimicrobial activity|antimicrobial activities|antimicrobial properties|antimicrobial agents?)$": "antimicrobial activity",
    r"^(titanium dioxide|tio2|tio2 nanoparticles?|titanium dioxide nanoparticles?)$": "titanium dioxide",
    r"^(iron oxide nanoparticles?|fe3o4|fe3o4 nanoparticles?|magnetite|magnetic nanoparticles?|iron oxide)$": "iron oxide nanoparticles",
    r"^(green synthesis|biosynthesis|green synthesized|biogenic synthesis)$": "green synthesis",
    r"^(post-?harvest|postharvest diseases?|post-?harvest decay)$": "postharvest",
    r"^(plant pathogens?|phytopathogens?|phytopathogenic fungi|plant pathogenic fungi)$": "plant pathogens",
    r"^(fusarium oxysporum|fusarium)$": "fusarium",
    r"^(botrytis cinerea|botrytis|gray mold|grey mould)$": "botrytis cinerea",
    r"^(food packaging|active packaging|packaging)$": "food packaging",
    r"^(edible coatings?|coatings?)$": "coating",
    r"^(reactive oxygen species|ros)$": "reactive oxygen species",
}
GENERIC = {"article", "nonhuman", "controlled study", "priority journal", "unclassified drug", "human",
           "humans", "animals", "animal", "metabolism", "chemistry", "procedures", "drug effect", "drug effects",
           "pharmacology", "microbiology", "devices", "growth, development and aging", "particle size",
           "male", "female"}
# search-defining terms occur in (almost) every record and are removed from keyword analyses
SEARCH_TERMS = {"chitosan", "nanoparticles"}


def clean_kw(k):
    k = re.sub(r"<[^>]+>", "", k).strip().lower()
    k = re.sub(r"\s+", " ", k)
    for pat, rep in SYNONYMS.items():
        if re.match(pat, k):
            return rep
    return k


def keyword_lists(series):
    out = []
    for s in series.fillna(""):
        L = {clean_kw(k) for k in s.split(";") if k.strip()}
        out.append(sorted(k for k in L if k and k not in GENERIC and k not in SEARCH_TERMS and len(k) > 2))
    return out


def merge_variants(kw_lists):
    """Corpus-level merging of keyword variants that differ only in number
    (hydrogel/hydrogels, nanomaterial/nanomaterials) or by a trailing 'activity'
    (antioxidant/antioxidant activity). Each group is mapped to its most frequent
    form (ties: the shorter form), so the rule needs no manual list."""
    freq = Counter(k for L in kw_lists for k in L)
    def stem(k):
        k = re.sub(r" (activity|activities)$", "", k)
        if k.endswith("ies") and len(k) > 4:
            return k[:-3] + "y"
        if k.endswith("s") and not k.endswith(("ss", "us", "is", "ics")) and len(k) > 4:
            return k[:-1]
        return k
    groups = {}
    for k in freq:
        groups.setdefault(stem(k), []).append(k)
    canon = {}
    for members in groups.values():
        best = sorted(members, key=lambda m: (-freq[m], len(m), m))[0]
        for m in members:
            canon[m] = best
    return [sorted({canon[k] for k in L}) for L in kw_lists]

def cooccurrence_network(kw_lists, top_n=60, min_freq=8, seed=2026):
    freq = Counter(k for L in kw_lists for k in L)
    keep = [k for k, v in freq.most_common() if v >= min_freq][:top_n]
    ks = set(keep)
    co = Counter()
    for L in kw_lists:
        L = sorted(set(L) & ks)
        for a, b in itertools.combinations(L, 2):
            co[(a, b)] += 1
    G = nx.Graph()
    for k in keep:
        G.add_node(k, freq=freq[k])
    for (a, b), w in co.items():
        # association strength (van Eck & Waltman 2009) for layout; raw count kept too
        G.add_edge(a, b, weight=w, assoc=w / (freq[a] * freq[b]))
    comms = nx.community.louvain_communities(G, weight="weight", resolution=1.0, seed=seed)
    comms = sorted(comms, key=lambda c: -sum(freq[k] for k in c))
    for i, c in enumerate(comms):
        for k in c:
            G.nodes[k]["cluster"] = i + 1
    mod = nx.community.modularity(G, comms, weight="weight")
    return G, freq, mod


def bradford(journal_series):
    """Three Bradford zones with ~equal number of papers."""
    vc = journal_series.fillna("Unknown").value_counts()
    cum = vc.cumsum() / vc.sum()
    zone = np.where(cum <= 1 / 3, 1, np.where(cum <= 2 / 3, 2, 3))
    zone[0] = 1
    return pd.DataFrame({"journal": vc.index, "papers": vc.values, "zone": zone})
