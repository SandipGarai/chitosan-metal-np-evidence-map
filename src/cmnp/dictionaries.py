"""Controlled vocabularies used for screening and for coding study characteristics.

All patterns are case-insensitive regular expressions applied to
title + abstract (+ Scopus author/index keywords when available).
To change what is detected, edit the lists here and re-run the pipeline.
"""

CHITOSAN = r"chitosan|\bcs[- ]?nps?\b|\bcs[-–/@](?:ag|cu|zn|zno|cuo|fe3o4|tio2)\b"
NANO = r"\bnano\w*|\bnps?\b|core[- ]shell|quantum dots?|\bcomposites?\b|\bparticles?\b|\bnanocomposites?\b"

# metal family -> regex. Order defines plotting order.
METALS = {
    "Ag": r"\bsilver\b|\bag ?nps?\b|\bag[-–/@]|[-–/@]ag\b|\bag\+",
    "Cu": r"\bcopper\b|\bcupric\b|\bcuprous\b|\bcuo\b|\bcu2o\b|\bcu ?nps?\b|\bcuo ?nps?\b|\bcu[-–/@]|[-–/@]cu\b|\bcu\(ii\)|\bcu2\+",
    "Zn": r"\bzinc\b|\bzno\b|\bzno ?nps?\b|\bzn ?nps?\b|\bzn[-–/@]|[-–/@]zn\b|[-–/@]zno\b|\bzn2\+",
    "Fe": r"\biron\b|\bfe3o4\b|\bfe2o3\b|\bmagnetite\b|\bmaghemite\b|\bhematite\b|\bferrite\b|zero[- ]valent iron|\bnzvi\b|\bfe ?nps?\b",
    "Ti": r"\btitanium\b|\btio2\b|\btitania\b",
    "Au": r"\bgold\b|\bau ?nps?\b|\bau[-–/@]",
    "Mg": r"\bmagnesium\b|\bmgo\b",
    "Ni": r"\bnickel\b|\bnio\b|\bni ?nps?\b",
    "Mn": r"\bmanganese\b|\bmno2\b|\bmn3o4\b",
    "Ce": r"\bcerium\b|\bceo2\b|\bceria\b",
    "Al": r"\balumin(?:i)?um\b|\bal2o3\b|\balumina\b",
    "Zr": r"\bzirconium\b|\bzro2\b|\bzirconia\b",
    "Pt": r"\bplatinum\b|\bpt ?nps?\b",
    "Pd": r"\bpalladium\b|\bpd ?nps?\b",
}
METAL_GENERIC = r"metal oxides?|metal(?:lic)? nanoparticles?|bimetallic|trimetallic"
METAL_NAMES = {"Ag": "Silver", "Cu": "Copper", "Zn": "Zinc", "Fe": "Iron", "Ti": "Titanium",
               "Au": "Gold", "Mg": "Magnesium", "Ni": "Nickel", "Mn": "Manganese",
               "Ce": "Cerium", "Al": "Aluminium", "Zr": "Zirconium", "Pt": "Platinum",
               "Pd": "Palladium"}
OXIDE_FORM = r"\b(?:cuo|cu2o|zno|fe3o4|fe2o3|tio2|mgo|nio|mno2|mn3o4|ceo2|al2o3|zro2)\b|oxide"

# pathogen genus / term -> group
PATHOGENS = {
    # fungi
    "Fusarium": "Fungi", "Botrytis": "Fungi", "Alternaria": "Fungi", "Rhizoctonia": "Fungi",
    "Colletotrichum": "Fungi", "Sclerotinia": "Fungi", "Sclerotium": "Fungi", "Athelia": "Fungi",
    "Macrophomina": "Fungi", "Pyricularia": "Fungi", "Magnaporthe": "Fungi", "Curvularia": "Fungi",
    "Bipolaris": "Fungi", "Cercospora": "Fungi", "Verticillium": "Fungi", "Puccinia": "Fungi",
    "Ustilaginoidea": "Fungi", "Penicillium": "Fungi", "Aspergillus": "Fungi", "Monilinia": "Fungi",
    "Lasiodiplodia": "Fungi", "Geotrichum": "Fungi", "Diaporthe": "Fungi", "Phomopsis": "Fungi",
    "Stemphylium": "Fungi", "Mycosphaerella": "Fungi", "Neofusicoccum": "Fungi", "Ceratocystis": "Fungi",
    "Erysiphe": "Fungi", "Podosphaera": "Fungi", "Blumeria": "Fungi", "Ustilago": "Fungi",
    "Helminthosporium": "Fungi", "Exserohilum": "Fungi", "Didymella": "Fungi", "Ascochyta": "Fungi",
    "Phoma": "Fungi", "Pestalotiopsis": "Fungi", "Rhizopus": "Fungi", "Septoria": "Fungi",
    "Zymoseptoria": "Fungi", "Venturia": "Fungi", "Phakopsora": "Fungi", "Tilletia": "Fungi",
    "Cochliobolus": "Fungi", "Thielaviopsis": "Fungi", "Corynespora": "Fungi", "Gibberella": "Fungi",
    "Cladosporium": "Fungi", "Nigrospora": "Fungi", "Phyllosticta": "Fungi", "Diplodia": "Fungi",
    # oomycetes
    "Phytophthora": "Oomycetes", "Pythium": "Oomycetes", "Plasmopara": "Oomycetes",
    "Peronospora": "Oomycetes", "Pseudoperonospora": "Oomycetes", "Bremia": "Oomycetes",
    "Globisporangium": "Oomycetes",
    # bacteria
    "Xanthomonas": "Bacteria", "Ralstonia": "Bacteria", "Pseudomonas syringae": "Bacteria",
    "Pectobacterium": "Bacteria", "Erwinia": "Bacteria", "Dickeya": "Bacteria",
    "Clavibacter": "Bacteria", "Agrobacterium": "Bacteria", "Acidovorax": "Bacteria",
    "Burkholderia": "Bacteria", "Xylella": "Bacteria", "Streptomyces scabies": "Bacteria",
    "Liberibacter": "Bacteria", "Pantoea": "Bacteria", "Pseudomonas savastanoi": "Bacteria",
    # viruses
    "mosaic virus": "Viruses", "leaf curl virus": "Viruses", "potyvirus": "Viruses",
    "begomovirus": "Viruses", "plant virus": "Viruses", "\\btmv\\b": "Viruses", "\\bpvy\\b": "Viruses",
    # nematodes
    "Meloidogyne": "Nematodes", "root-knot": "Nematodes", "nematode": "Nematodes",
    "Heterodera": "Nematodes", "Pratylenchus": "Nematodes", "Globodera": "Nematodes",
}
PATHOGEN_GROUP_ORDER = ["Fungi", "Oomycetes", "Bacteria", "Viruses", "Nematodes"]

DISEASE_TERMS = (r"plant[- ]pathogen\w*|phytopathogen\w*|plant diseases?|crop protection|"
                 r"\bblights?\b|\bwilts?\b|anthracnose|leaf spots?|mildew|\bcankers?\b|root rot|"
                 r"fruit rot|stem rot|collar rot|damping[- ]off|\bblast\b|\brusts?\b|\bsmuts?\b|"
                 r"\bscab\b|grey mou?ld|gray mou?ld|soft rot|brown rot|sour rot|postharvest decay|"
                 r"post-harvest decay|postharvest disease|plant protection|antifungal activity against .{0,40}(?:plant|crop)|"
                 r"disease (?:incidence|severity|index)|plant growth and disease")

CROPS = {
    "Tomato": ("Vegetables", r"\btomato(?:es)?\b|lycopersic"),
    "Potato": ("Vegetables", r"\bpotato(?:es)?\b|solanum tuberosum"),
    "Pepper/chilli": ("Vegetables", r"\bpepper\b|\bchil+i\b|capsicum"),
    "Cucurbits": ("Vegetables", r"cucumber|\bmelon\b|watermelon|squash|pumpkin|cucurbit"),
    "Eggplant": ("Vegetables", r"eggplant|brinjal|solanum melongena"),
    "Other vegetables": ("Vegetables", r"\bonion\b|garlic|cabbage|lettuce|\bokra\b|carrot|spinach|cauliflower|broccoli"),
    "Rice": ("Cereals", r"\brice\b|oryza"),
    "Wheat": ("Cereals", r"\bwheat\b|triticum"),
    "Maize": ("Cereals", r"\bmaize\b|zea mays|\bcorn\b"),
    "Other cereals": ("Cereals", r"\bbarley\b|sorghum|millet|\boat\b"),
    "Chickpea": ("Legumes", r"chickpea|cicer arietinum"),
    "Beans/soybean": ("Legumes", r"\bbeans?\b|soybean|glycine max|phaseolus|vigna|\bpea\b|lentil|groundnut|peanut"),
    "Citrus": ("Fruits", r"citrus|\borange\b|\blemon\b|mandarin|grapefruit"),
    "Strawberry": ("Fruits", r"strawberr"),
    "Grape": ("Fruits", r"\bgrapes?\b|grapevine|vitis"),
    "Apple/pear": ("Fruits", r"\bapples?\b|malus|\bpears?\b|pyrus"),
    "Mango": ("Fruits", r"\bmango"),
    "Banana": ("Fruits", r"banana|musa\b"),
    "Other fruits": ("Fruits", r"papaya|avocado|peach|cherr(?:y|ies)|blueberr|kiwi|jujube|pomegranate|date palm|guava|litchi|loquat|plum\b"),
    "Cash/industrial crops": ("Industrial", r"cotton|sugarcane|tobacco|\btea\b|coffee|cocoa|olive|cassava|rubber|oil palm|sunflower|mustard|rapeseed|canola|brassica"),
}
CROP_GROUP_ORDER = ["Cereals", "Vegetables", "Fruits", "Legumes", "Industrial"]

SETTINGS = {  # ordered from weakest to strongest evidence
    "In vitro": r"in vitro|poisoned food|agar (?:well|disc|disk) diffusion|well diffusion|disc diffusion|"
                r"mycelial growth|radial growth|inhibition zones?|zones? of inhibition|\bmic\b|minimum inhibitory|"
                r"spore germination|conidial germination|\bec50\b|\bic50\b|antifungal activity|antibacterial activity",
    "Postharvest/detached": r"postharvest|post-harvest|detached (?:leaf|leaves|fruit)|leaf discs?|shelf[- ]life|"
                            r"during storage|cold storage|fruit coating|coated fruit",
    "Greenhouse/pot": r"greenhouse|glasshouse|\bpots?\b|potted|net ?house|in vivo|in planta|growth chamber|seedlings|"
                      r"pot experiment|pot trial|screen ?house",
    "Field": r"field (?:trials?|experiments?|conditions?|stud(?:y|ies)|applications?|evaluations?|tests?)|"
             r"under field|open[- ]field|on[- ]farm|farmers'? fields?|two (?:growing )?seasons|field-grown",
}
SETTING_ORDER = list(SETTINGS)

MECHANISMS = {
    "ROS/oxidative stress": r"reactive oxygen|\bros\b|oxidative stress|lipid peroxidation|malondialdehyde",
    "Membrane/cell-wall damage": r"membrane (?:damage|integrity|permeability|disruption|rupture)|leakage|propidium iodide|cell wall (?:damage|disruption)",
    "Metal-ion release": r"ion release|release of (?:cu|ag|zn)|\bcu2\+|\bag\+|\bzn2\+|controlled release|sustained release",
    "Host defence induction": r"defen[cs]e enzymes?|phenylalanine ammonia|\bpal\b|peroxidase|polyphenol oxidase|chitinase|"
                              r"glucanase|superoxide dismutase|catalase|pathogenesis[- ]related|\bpr ?genes?\b|systemic acquired|"
                              r"induced systemic|salicylic|jasmonic|defen[cs]e responses?|phenolics?|lignin",
    "Gene expression/omics": r"gene expression|qrt-pcr|rt-qpcr|transcript\w*|rna-seq|proteom\w*|metabolom\w*",
}
COBENEFITS = {
    "Growth/yield promotion": r"plant growth|growth promot\w*|\byield\b|biomass|chlorophyll|plant height",
    "Nutrition": r"micronutrient|nutrient|nano ?fertili[sz]er|biofortif",
    "Seed priming/treatment": r"seed (?:priming|treatment|coating|dressing)|primed seeds?|seed-borne",
}
BIOSAFETY = r"phytotox\w*|cytotox\w*|ecotox\w*|biocompatib\w*|soil micro\w*|non-target|earthworm|residues?|bioaccumul\w*|haemoly|hemoly|biosafety|safety assessment|toxicity"
SYNTHESIS = {
    "Green/biogenic": r"green synthes\w*|biosynthes\w*|biogenic|plant extract|leaf extract|peel extract|eco-friendly synthes\w*|"
                      r"phyto-?synthes\w*|fungal-mediated|bacteria-mediated|green route|green approach",
    "Chemical": r"ionic gelation|sodium borohydride|nabh4|chemical reduction|co-?precipitat\w*|sol-gel|hydrothermal|"
                r"chemical method|chemical synthes\w*|tripolyphosphate|\btpp\b",
}
OUTCOMES = {
    "Growth inhibition": r"inhibit\w*|\bmic\b|\bec50\b|inhibition zone",
    "Disease incidence/severity": r"disease (?:incidence|severity|index|reduction)|lesion|control efficacy|protective (?:effect|efficacy)|disease control",
    "Yield": r"\byield\b",
}

# signals that a record is about a non-plant application (used only for ranking/explanation)
OFF_TARGET = (r"wound|cancer|tumou?r|anticancer|drug delivery|dental|\bbone\b|tissue engineering|hela|mcf-7|"
              r"food packaging|packaging film|wastewater|\bdyes?\b|methylene blue|adsorption|photocataly\w*|"
              r"catalytic|\bsensors?\b|electrode|textile|fabric|water treatment|heavy metal removal|"
              r"escherichia coli|staphylococcus aureus|candida")

NON_PRIMARY_TYPES = {"review", "erratum", "retraction", "editorial", "paratext", "peer-review",
                     "data-paper", "dissertation", "conference-abstract", "preprint", "letter", "note"}
REVIEW_TITLE = (r"\breview\b|state[- ]of[- ]the[- ]art|\boverview\b|\bperspectives?\b|\bprogress in\b|"
                r"\badvances in\b|recent (?:advances|developments|trends|progress)|\bmini-review\b|\bchallenges and\b")
