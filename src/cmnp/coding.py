"""Dictionary-based coding of study characteristics from title + abstract + keywords.

Every machine code can be overridden by the author in data/human/author_fulltext.xlsx
(columns starting with 'FINAL_').
"""
import re
import pandas as pd
from . import dictionaries as D
from .screening import screening_text
from .textutils import pathogen_regex

SEP = "; "


def _match_keys(text, mapping):
    return [k for k, pat in mapping.items() if re.search(pat, text, re.IGNORECASE)]


def code_one(text):
    t = text or ""
    metals = [k for k, pat in D.METALS.items() if re.search(pat, t, re.IGNORECASE)]
    # main metal = most frequently mentioned
    counts = {k: len(re.findall(D.METALS[k], t, re.IGNORECASE)) for k in metals}
    main = max(counts, key=counts.get) if counts else ""
    genera = [g for g in D.PATHOGENS if re.search(pathogen_regex(g), t, re.IGNORECASE)]
    groups = sorted({D.PATHOGENS[g] for g in genera}, key=D.PATHOGEN_GROUP_ORDER.index)
    crops = [k for k, (grp, pat) in D.CROPS.items() if re.search(pat, t, re.IGNORECASE)]
    cgroups = sorted({D.CROPS[k][0] for k in crops}, key=D.CROP_GROUP_ORDER.index)
    settings = _match_keys(t, D.SETTINGS)
    highest = max(settings, key=D.SETTING_ORDER.index) if settings else "Not clear"
    synth = _match_keys(t, D.SYNTHESIS)
    synth = synth[0] if len(synth) == 1 else ("Green/biogenic" if "Green/biogenic" in synth else "Not stated")
    mech = _match_keys(t, D.MECHANISMS)
    cob = _match_keys(t, D.COBENEFITS)
    clean = lambda g: g.replace("\\b", "")
    return {
        "metals": SEP.join(metals), "main_metal": main, "n_metals": len(metals),
        "oxide_form": bool(re.search(D.OXIDE_FORM, t, re.IGNORECASE)),
        "pathogens": SEP.join(clean(g) for g in genera), "pathogen_groups": SEP.join(groups),
        "crops": SEP.join(crops), "crop_groups": SEP.join(cgroups),
        "settings": SEP.join(settings), "highest_level": highest,
        "synthesis": synth,
        "mechanisms": SEP.join(mech),
        "mech_direct": any(m in mech for m in ["ROS/oxidative stress", "Membrane/cell-wall damage", "Metal-ion release"]),
        "mech_defence": "Host defence induction" in mech,
        "mech_omics": "Gene expression/omics" in mech,
        "cobenefit_growth": "Growth/yield promotion" in cob,
        "cobenefit_nutrition": "Nutrition" in cob,
        "cobenefit_seed": "Seed priming/treatment" in cob,
        "biosafety": bool(re.search(D.BIOSAFETY, t, re.IGNORECASE)),
    }


def code_studies(df):
    txt = screening_text(df)
    coded = pd.DataFrame([code_one(x) for x in txt], index=df.index)
    return pd.concat([df, coded], axis=1)


# columns the author may override in author_fulltext.xlsx
OVERRIDABLE = ["metals", "main_metal", "pathogens", "pathogen_groups", "crops", "crop_groups",
               "highest_level", "synthesis", "mech_direct", "mech_defence", "mech_omics",
               "cobenefit_growth", "cobenefit_nutrition", "cobenefit_seed", "biosafety"]
BOOL_COLS = ["mech_direct", "mech_defence", "mech_omics", "cobenefit_growth",
             "cobenefit_nutrition", "cobenefit_seed", "biosafety", "oxide_form"]


def to_bool(v):
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    return s in {"true", "yes", "y", "1"}
