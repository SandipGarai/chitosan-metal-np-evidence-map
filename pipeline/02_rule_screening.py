# %% [markdown]
# # 02 Rule-based pre-screening
# Every record gets a tier:
#  * H - chitosan + metal + nano + plant-pathogen context -> screened by people
#  * L - chitosan + metal but no plant-pathogen context    -> random audit + ML ranking
#  * X - fails an explicit rule (no chitosan, no metal, review, outside window) -> random audit
# Output: data/interim/corpus_screened.csv

# %%
import _bootstrap  # noqa: F401
import pandas as pd
from cmnp import config as C
from cmnp.screening import rule_flags, assign_tier
from cmnp.values import put

corpus = pd.read_csv(C.INTERIM / "corpus.csv", low_memory=False)
fl = rule_flags(corpus)
corpus["tier"], corpus["rule_reason"], corpus["priority"] = assign_tier(fl)
corpus = pd.concat([corpus, fl], axis=1)
corpus.to_csv(C.INTERIM / "corpus_screened.csv", index=False, encoding="utf-8")

# %% numbers
vc = corpus["tier"].value_counts()
put("n_tier_H", int(vc.get("H", 0)))
put("n_tier_L", int(vc.get("L", 0)))
put("n_tier_X", int(vc.get("X", 0)))
rr = corpus.loc[corpus.tier != "H", "rule_reason"].value_counts()
for k, v in rr.items():
    key = "n_rule_" + "".join(ch for ch in k.lower() if ch.isalnum())[:30]
    put(key, int(v))
put("n_reviews_flagged", int(((corpus.doc_type == "review") | corpus.review_title).sum()))
print(vc, "\n", rr)
print(corpus.loc[corpus.tier == "H", "abstract_quality"].value_counts())
