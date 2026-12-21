# Eligibility criteria and full-text decision rules

## Eligibility criteria (applied in this order)

1. A chitosan–metal or chitosan–metal-oxide nanomaterial in which chitosan coats, caps, stabilises,
   encapsulates or forms a composite with the metal, characterised as one material.
2. Tested against at least one plant-pathogenic fungus, oomycete, bacterium, virus or nematode.
3. A quantitative outcome (growth inhibition, inhibition zone, MIC, spore germination, disease incidence or
   severity, lesion size or yield) in vitro, postharvest, in planta or in the field.
4. Primary research article, English, 2016–2026.

## Decision rules fixed during full-text assessment

Six questions not settled by the criteria were resolved as rules and applied uniformly to all records:

| Rule | Decision | Effect on inclusion |
|---|---|---|
| (i) | Purchased nanoparticles with no stated preparation route are coded as *synthesis route not stated* (encapsulating or cross-linking a bought particle is formulation, not synthesis). | none |
| (ii) | Chitosan acting only as a dispersion medium, carrier or thickener does not make a chitosan–metal material. | excludes M00117, M00193, M01152, S00238 — examined as a sensitivity analysis (`config.SENSITIVITY_RULE2_IDS`) |
| (iii) | An out-of-scope element (Se, S, Si) in the particle does not exclude a study when an in-scope metal is present. | none |
| (iv) | A composite is coded as *green/biogenic* when any of its metal components was made biologically. | none |
| (v) | Metals not named in the predefined list (e.g. bismuth) are treated as in scope. | none |
| (vi) | Pot, field and storage tests count as a test level when disease was assessed there, whether infection was inoculated or natural. | none |

Where a methods section described a material as prepared previously, the cited reference was consulted
before the synthesis route was coded. Two included studies whose full texts could not be obtained were
assessed on their abstracts.

## Coding categories

| Variable | Categories |
|---|---|
| Metal | Ag, Cu, Zn, Fe, Ti, Au, Mg, Ni, Mn, Ce, Al, Zr, Pt, Pd (oxides coded under their element) |
| Pathogen group | Fungi, Oomycetes, Bacteria, Viruses, Nematodes |
| Highest test level | In vitro < Postharvest/detached < Greenhouse/pot < Field |
| Synthesis route | Green/biogenic (biological, any metal component), Chemical (non-biological, incl. physical methods), Not stated |
| Mechanism | ROS/oxidative stress, membrane/cell-wall damage, metal-ion release (= direct antimicrobial); host defence induction; gene expression/omics |
| Co-benefits | growth/yield, nutrition, seed priming/treatment |
| Safety | phytotoxicity, cytotoxicity, ecotoxicity, soil organisms, residues |

Vocabularies used for the machine pre-coding: `src/cmnp/dictionaries.py`.
