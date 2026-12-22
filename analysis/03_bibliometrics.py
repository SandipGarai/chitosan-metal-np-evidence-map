# %% [markdown]
# # 03 Bibliometric landscape of the Scopus core corpus
# Uses the Scopus web exports (full keywords + references).
# Outputs: keyword network (Fig 7), thematic shift log-odds (Fig 8), Bradford zones.

# %%
import _bootstrap  # noqa: F401
from collections import Counter
import numpy as np
import pandas as pd
import networkx as nx
from cmnp import config as C
from cmnp.biblio import keyword_lists, merge_variants, cooccurrence_network, bradford
from cmnp.stats import log_odds_dirichlet
from cmnp.values import put

corpus = pd.read_csv(C.RECORDS, low_memory=False)
core = corpus.loc[corpus.in_scopus_web & corpus.year.between(C.YEAR_MIN, C.YEAR_MAX)].copy()
core["kw"] = merge_variants(keyword_lists(core.author_keywords))
has_kw = core.kw.str.len() > 0
put("n_core_with_kw", int(has_kw.sum()))
put("pct_core_reviews", 100 * (core.scopus_doc_type.fillna("").str.lower() == "review").mean(), "{:.1f}")
put("n_core_reviews", int((core.scopus_doc_type.fillna("").str.lower() == "review").sum()))
put("n_core_in_included", int(core.rec_id.isin(pd.read_csv(C.INCLUDED).rec_id).sum()))

# %% co-occurrence network
G, freq, mod = cooccurrence_network(core.loc[has_kw, "kw"].tolist(), C.TOP_KEYWORDS_NETWORK, C.MIN_KEYWORD_FREQ, C.SEED)
put("n_unique_kw", len(freq)); put("net_nodes", G.number_of_nodes()); put("net_edges", G.number_of_edges())
put("net_modularity", mod, "{:.2f}"); put("net_clusters", len(set(nx.get_node_attributes(G, "cluster").values())))
pos = nx.spring_layout(G, weight="assoc", seed=C.SEED, k=1.6 / np.sqrt(G.number_of_nodes()), iterations=300)
nodes = pd.DataFrame([{"keyword": k, "freq": G.nodes[k]["freq"], "cluster": G.nodes[k]["cluster"],
                       "degree": G.degree(k, weight="weight"), "x": pos[k][0], "y": pos[k][1]} for k in G.nodes])
edges = pd.DataFrame([{"source": a, "target": b, "weight": d["weight"]} for a, b, d in G.edges(data=True)])
nodes.to_csv(C.FIGDATA / "fig7_network_nodes.csv", index=False)
edges.to_csv(C.FIGDATA / "fig7_network_edges.csv", index=False)
cl = nodes.sort_values("freq", ascending=False).groupby("cluster")["keyword"].apply(lambda s: ", ".join(s.head(6)))
cl.rename("top keywords").reset_index().to_csv(C.TABLES / "keyword_clusters.csv", index=False)
for c, txt in cl.items():
    put(f"cluster_{c}_kw", txt)
    put(f"cluster_{c}_n", int((nodes.cluster == c).sum()))

# %% thematic shift: 2016-2020 vs 2021-2026 (Monroe et al. 2008)
early = core.loc[has_kw & (core.year < C.PERIOD_SPLIT), "kw"]
late = core.loc[has_kw & (core.year >= C.PERIOD_SPLIT), "kw"]
c1 = pd.Series(Counter(k for L in early for k in L))
c2 = pd.Series(Counter(k for L in late for k in L))
prior = (c1.add(c2, fill_value=0))
prior = prior[prior >= C.MIN_KEYWORD_FREQ]
lo = log_odds_dirichlet(c1, c2, prior).sort_values("z")
lo.index.name = "keyword"
sel = pd.concat([lo.head(12), lo.tail(12)])
sel.reset_index().to_csv(C.FIGDATA / "fig8_thematic_shift.csv", index=False)
put("n_core_early", int(len(early))); put("n_core_late", int(len(late)))
put("shift_up", ", ".join(lo.tail(5).index[::-1])); put("shift_down", ", ".join(lo.head(5).index))
put("n_kw_sig_up", int((lo.z > 1.96).sum())); put("n_kw_sig_down", int((lo.z < -1.96).sum()))

# %% Bradford zones (core corpus)
bz = bradford(core.journal)
bz.to_csv(C.TABLES / "bradford_core.csv", index=False)
put("n_core_journals", len(bz)); put("n_bradford_core", int((bz.zone == 1).sum()))
from cmnp.values import join_list
put("bradford_top", join_list(bz.head(3).journal))
print(cl, lo.tail(8), lo.head(8), sep="\n")
