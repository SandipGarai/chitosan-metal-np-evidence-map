"""Country names <-> ISO2 codes and Scopus affiliation parsing."""
import re
import pandas as pd

ISO2 = {
 "IN": "India", "CN": "China", "EG": "Egypt", "IR": "Iran", "PK": "Pakistan", "SA": "Saudi Arabia",
 "MX": "Mexico", "BR": "Brazil", "US": "USA", "IT": "Italy", "ES": "Spain", "MY": "Malaysia",
 "ID": "Indonesia", "TH": "Thailand", "VN": "Vietnam", "KR": "South Korea", "JP": "Japan", "TR": "Turkey",
 "IQ": "Iraq", "BD": "Bangladesh", "NG": "Nigeria", "KE": "Kenya", "ZA": "South Africa", "ET": "Ethiopia",
 "MA": "Morocco", "DZ": "Algeria", "TN": "Tunisia", "AR": "Argentina", "CO": "Colombia", "CL": "Chile",
 "PE": "Peru", "EC": "Ecuador", "CU": "Cuba", "CA": "Canada", "GB": "UK", "DE": "Germany", "FR": "France",
 "PL": "Poland", "RU": "Russia", "UA": "Ukraine", "RO": "Romania", "CZ": "Czechia", "PT": "Portugal",
 "GR": "Greece", "NL": "Netherlands", "BE": "Belgium", "CH": "Switzerland", "SE": "Sweden", "DK": "Denmark",
 "NO": "Norway", "FI": "Finland", "AT": "Austria", "HU": "Hungary", "RS": "Serbia", "HR": "Croatia",
 "SK": "Slovakia", "BG": "Bulgaria", "IL": "Israel", "JO": "Jordan", "LB": "Lebanon", "AE": "UAE",
 "QA": "Qatar", "KW": "Kuwait", "OM": "Oman", "YE": "Yemen", "SY": "Syria", "LK": "Sri Lanka", "NP": "Nepal",
 "PH": "Philippines", "SG": "Singapore", "TW": "Taiwan", "HK": "Hong Kong", "AU": "Australia",
 "NZ": "New Zealand", "KZ": "Kazakhstan", "UZ": "Uzbekistan", "AF": "Afghanistan", "GH": "Ghana",
 "CM": "Cameroon", "TZ": "Tanzania", "UG": "Uganda", "SD": "Sudan", "LY": "Libya", "BH": "Bahrain",
 "IE": "Ireland", "SI": "Slovenia", "LT": "Lithuania", "LV": "Latvia", "EE": "Estonia", "BY": "Belarus",
 "AZ": "Azerbaijan", "AM": "Armenia", "GE": "Georgia", "VE": "Venezuela", "UY": "Uruguay", "PY": "Paraguay",
 "BO": "Bolivia", "CR": "Costa Rica", "GT": "Guatemala", "MM": "Myanmar", "KH": "Cambodia", "LA": "Laos",
 "MN": "Mongolia", "ZW": "Zimbabwe", "ZM": "Zambia", "MW": "Malawi", "MZ": "Mozambique", "SN": "Senegal",
 "BJ": "Benin", "BF": "Burkina Faso", "CI": "Cote d'Ivoire", "RW": "Rwanda", "BW": "Botswana", "NA": "Namibia",
 "TJ": "Tajikistan", "KG": "Kyrgyzstan", "PS": "Palestine", "CY": "Cyprus", "MT": "Malta", "LU": "Luxembourg",
}
VARIANTS = {"united states": "US", "united states of america": "US", "usa": "US", "united kingdom": "GB",
            "uk": "GB", "england": "GB", "scotland": "GB", "wales": "GB", "russian federation": "RU",
            "viet nam": "VN", "korea": "KR", "south korea": "KR", "republic of korea": "KR",
            "iran, islamic republic of": "IR", "islamic republic of iran": "IR", "czech republic": "CZ",
            "turkiye": "TR", "türkiye": "TR", "united arab emirates": "AE", "taiwan": "TW",
            "hong kong": "HK", "côte d'ivoire": "CI", "cote d'ivoire": "CI", "palestine": "PS"}
NAME2ISO = {v.lower(): k for k, v in ISO2.items()}
NAME2ISO.update(VARIANTS)


def iso_from_affiliation(aff):
    """Scopus 'Affiliations' string -> ordered unique ISO2 list."""
    if not isinstance(aff, str):
        return []
    out = []
    for a in aff.split(";"):
        last = a.strip().split(",")[-1].strip().lower()
        code = NAME2ISO.get(last)
        if code and code not in out:
            out.append(code)
    return out


def country_lists(df):
    """Returns (list of ISO2 per record, first-country ISO2) using merged OpenAlex data,
    falling back to Scopus affiliations."""
    lists, first = [], []
    for c_all, c_first, aff in zip(df.get("countries_iso2"), df.get("first_country_iso2"), df.get("affiliations")):
        if isinstance(c_all, str) and c_all.strip():
            L = [x.strip() for x in re.split(r"[;,|]", c_all) if x.strip()]
            f = c_first if isinstance(c_first, str) and c_first.strip() else (L[0] if L else "")
        else:
            L = iso_from_affiliation(aff)
            f = L[0] if L else ""
        lists.append(L)
        first.append(f)
    return pd.Series(lists, index=df.index), pd.Series(first, index=df.index)
