# Search strategy

Databases searched in November 2026 (publication years 2016–2026). Full query lists, including all
metal-, pathogen-, disease- and abbreviation-specific variants, are given in Supplementary Table S1 of the paper.

## Scopus – main search strings

**Q1 – master query**

```
TITLE-ABS-KEY( chitosan* AND ( nanoparticle* OR nanocomposite* OR nanohybrid* OR nanoconjugate* OR nanomaterial* OR "core-shell" OR AgNP* OR CuNP* OR ZnONP* OR CuONP* ) AND ( silver OR copper OR CuO OR Cu2O OR zinc OR ZnO OR iron OR Fe3O4 OR Fe2O3 OR magnetite OR "zero-valent iron" OR titanium OR TiO2 OR gold OR platinum OR palladium OR nickel OR NiO OR magnesium OR MgO OR manganese OR MnO2 OR Mn3O4 OR aluminium OR aluminum OR Al2O3 OR cerium OR CeO2 OR zirconium OR ZrO2 OR "metal oxide*" OR bimetallic ) AND ( "plant pathogen*" OR phytopathogen* OR "plant disease*" OR "crop protection" OR postharvest OR blight OR wilt OR anthracnose OR "leaf spot" OR mildew OR canker OR "root rot" OR "fruit rot" OR blast OR rust OR smut OR Fusarium OR Botrytis OR Alternaria OR Rhizoctonia OR Colletotrichum OR Sclerotinia OR Sclerotium OR Macrophomina OR Pyricularia OR Magnaporthe OR Curvularia OR Bipolaris OR Cercospora OR Verticillium OR Puccinia OR Ustilaginoidea OR Penicillium OR Aspergillus OR Phytophthora OR Pythium OR Xanthomonas OR Ralstonia OR "Pseudomonas syringae" OR Pectobacterium OR Erwinia OR Dickeya OR Clavibacter OR Agrobacterium OR "mosaic virus" OR nematode* ) )
```

**Q2 – general wording**

```
chitosan AND ( "metal nanoparticle*" OR "metal oxide nanoparticle*" OR nanocomposite* ) AND ( "plant pathogen*" OR phytopathogen* OR "plant disease*" )
```

## Scopus web exports (Scopus core corpus for bibliometric mapping)

Run in the Scopus web interface (Advanced document search) and exported as CSV with all fields and cited references.

**web-Q1 – plant pathogens** (file `Q1SCOPUSWEB.csv`; 2,065 records)

```
TITLE-ABS-KEY ( chitosan* ) AND TITLE-ABS-KEY ( nano* OR "core-shell" OR agnp* OR cunp* OR znonp* OR cuonp* OR aunp* OR nps ) AND TITLE-ABS-KEY ( silver OR ag OR copper OR cu OR cuo OR cu2o OR zinc OR zn OR zno OR iron OR fe OR fe3o4 OR fe2o3 OR magnetite OR "zero-valent iron" OR titanium OR tio2 OR gold OR au OR platinum OR pt OR palladium OR pd OR nickel OR ni OR nio OR magnesium OR mgo OR manganese OR mno2 OR mn3o4 OR aluminium OR aluminum OR al2o3 OR cerium OR ceo2 OR zirconium OR zro2 OR "metal oxide*" OR "metal nanoparticle*" OR "metallic nanoparticle*" OR bimetallic ) AND TITLE-ABS-KEY ( "plant pathogen*" OR "plant-pathogen*" OR phytopathogen* OR "plant disease*" OR "crop disease*" OR "crop protection" OR "disease control" OR "disease management" OR "fungal pathogen*" OR "bacterial pathogen*" OR "plant virus*" OR fungicid* OR bactericid* OR postharvest OR "post-harvest" OR blight OR wilt OR anthracnose OR "leaf spot" OR mildew OR canker OR rot OR "grey mould" OR "gray mold" OR "gray mould" OR blast OR rust OR smut OR scab OR "damping-off" OR fusarium OR botrytis OR alternaria OR rhizoctonia OR colletotrichum OR sclerotinia OR sclerotium OR macrophomina OR pyricularia OR magnaporthe OR curvularia OR bipolaris OR cercospora OR verticillium OR puccinia OR ustilaginoidea OR ustilago OR penicillium OR aspergillus OR rhizopus OR monilinia OR lasiodiplodia OR geotrichum OR diaporthe OR phomopsis OR stemphylium OR mycosphaerella OR neofusicoccum OR ceratocystis OR erysiphe OR podosphaera OR blumeria OR plasmopara OR peronospora OR cladosporium OR septoria OR zymoseptoria OR ascochyta OR didymella OR pyrenophora OR exserohilum OR helminthosporium OR corynespora OR pestalotiopsis OR thielaviopsis OR gaeumannomyces OR phytophthora OR pythium OR xanthomonas OR ralstonia OR "pseudomonas syringae" OR pectobacterium OR erwinia OR dickeya OR clavibacter OR agrobacterium OR acidovorax OR burkholderia OR xylella OR streptomyces OR pantoea OR liberibacter OR "mosaic virus" OR tmv OR nematode* OR meloidogyne OR ( ( antifung* OR antibacter* OR antimicrob* OR antiviral ) AND ( plant* OR crop* OR fruit* OR vegetable* OR seed* OR leaf OR leaves ) ) ) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND DOCTYPE ( ar OR re ) AND LANGUAGE ( english )
```

**web-Q2 – toxicity and biosafety** (exported as `Q12SCOPUSWEB.csv`, used as `Q2SCOPUSWEB.csv`; 751 records)

```
TITLE-ABS-KEY ( chitosan* ) AND TITLE-ABS-KEY ( nano* OR "core-shell" OR agnp* OR cunp* OR znonp* OR cuonp* OR aunp* OR nps ) AND TITLE-ABS-KEY ( silver OR ag OR copper OR cu OR cuo OR cu2o OR zinc OR zn OR zno OR iron OR fe OR fe3o4 OR fe2o3 OR magnetite OR "zero-valent iron" OR titanium OR tio2 OR gold OR au OR platinum OR pt OR palladium OR pd OR nickel OR ni OR nio OR magnesium OR mgo OR manganese OR mno2 OR mn3o4 OR aluminium OR aluminum OR al2o3 OR cerium OR ceo2 OR zirconium OR zro2 OR "metal oxide*" OR "metal nanoparticle*" OR "metallic nanoparticle*" OR bimetallic ) AND TITLE-ABS-KEY ( toxic* OR phytotoxic* OR ecotoxic* OR genotoxic* OR cytotoxic* OR "oxidative stress" OR "seed germination" OR "root elongation" OR "soil microb*" OR "soil enzyme*" OR "soil health" OR biosafety OR "risk assessment" OR "environmental fate" OR bioaccumulation OR uptake OR translocation OR residue* OR "non-target" OR earthworm* OR pollinator* OR bee OR bees OR "beneficial microb*" OR rhizobi* OR mycorrhiz* ) AND TITLE-ABS-KEY ( plant* OR crop* OR seedling* OR soil OR agricultur* ) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND DOCTYPE ( ar OR re ) AND LANGUAGE ( english )
```

## Supplementary sources

| Source | Queries | Form |
|---|---|---|
| Scopus via Publish or Perish | Q1a–Q12 | Sub-strings for disease names, fungi, oomycetes/bacteria/viruses/nematodes, additional genera, metal × pathogen combinations, proximity (W/3) and biosafety terms |
| PubMed | Q1–Q4 | MeSH + title/abstract terms for chitosan, metal nanoparticles, metals and plant diseases; fungal, bacterial and proximity variants |
| Google Scholar via Publish or Perish | Q1–Q29 | Keyword strings of the same structure; metal-, pathogen-, disease- and abbreviation-specific variants; title-only metal strings (max. 1000 results each) |
| Semantic Scholar via Publish or Perish | Q1–Q25 | Plain-word combinations of chitosan × metal/metal oxide × nanoparticle × plant pathogen/pathogen group |

Scope: pure metals (Ag, Cu, Zn, Au, Fe, Pt, Pd, Ni) and metal oxides (ZnO, CuO/Cu2O, TiO2, Fe2O3/Fe3O4, MgO,
MnO2/Mn3O4, Al2O3, CeO2, NiO, ZrO2). Metalloids (Se, Si) were excluded.
