"""Shared selection logic: court filter, criminal Acts, demand with BNS/clauses resolved."""
import json, re
from collections import Counter

TRIBUNALS = {"Income_Tax_Appellate","Consumer_Disputes","Custom_Excise_and_Service_Tax","Custom_Excise_and_Gold",
 "Central_Information_Commission","Central_Administrative","Appellate_Electricity","National_Company_Law_Appellate_Board",
 "Securities_Appellate","Debt_Recovery_Appellate","Company_Law_Board","Intellectual_Property_Appellate","State_Taxation",
 "Telecom_Disputes_Settlement","National_Green","Central_Electricity_Regulatory_Commission","Monopolies_and_Restrictive_Trade",
 "Trademark","Copyright_Board","Authority","Competition_Commission","Kerala_HC_1109","Kerala_HC_1013","Kerala_HC_1120"}
# Duplicate scrapes of the same court under two names: prefer the first spelling when texts collide.
COURT_PREF = ["karnataka_HC","Bangalore_District_Court","SupremeCourt","Bombay_HC","Chattisgarh_HC","Delhi_HC","Patna_HC"]

CRIMINAL_ACTS = {"IPC","NDPS Act","Arms Act","Excise Act","Karnataka Police Act","IT Act","Dowry Prohibition Act","SC/ST Act",
 "POCSO Act","Epidemic Diseases Act","Disaster Management Act","MMDR Act","Gambling Act","Cattle Act","Explosive Substances Act",
 "Immoral Traffic Act","Essential Commodities Act","Motor Vehicles Act","Wildlife Act","Forest Act","PC Act","NI Act",
 "Domestic Violence Act","Juvenile Justice Act"}
# Sections that ride along with any offence and say nothing about what happened.
GENERIC = {("IPC","34"),("IPC","120B"),("IPC","511"),("IPC","109"),("IPC","114"),("IPC","149"),("IPC","120A")}

# BNS sections that pipeline.BNS_TO_IPC does not translate but that are frequent in the FIRs.
# Used here only to measure demand; the pipeline table itself is unchanged.
BNS_EXTRA = {"125A":["337"],"125B":["338"],"125":["336"],"305":["380"],"319":["419"],"191":["147","148"],"109":["307"],
 "190":["149"],"189":["143"],"336":["465"],"340":["471"],"132":["353"],"196":["153A"],"353":["505"],"194":["160"],
 "304":["379"],"331":["448"]}

def load_demand(path="demand.json"):
    raw = json.load(open(path))
    d = Counter()
    for k, n in raw["demand"].items():
        a, s = k.split("|"); d[(a, s)] += n
    return d

def bns_extra_demand(fir_csv):
    """FIR counts for the BNS sections the pipeline table leaves unmapped."""
    import pandas as pd, sys
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "integrated" / "backend"))
    from pipeline import BNS_TO_IPC, normalise_section
    f = pd.read_csv(fir_csv); out = Counter()
    for blob in f.acts_and_sections.fillna(""):
        seen = set()
        for a, secs in re.findall(r"([^\[\]{}:]+?)\s*:\s*\{([^}]*)\}", blob):
            if "NYAYA" not in a.upper(): continue
            for x in secs.split(","):
                s = normalise_section(x)
                if s not in BNS_TO_IPC and s in BNS_EXTRA: seen |= {("IPC", t) for t in BNS_EXTRA[s]}
        out.update(seen)
    return out

def resolve(key, supply_keys):
    """Map an FIR-side section to judgment notation: exact if judgments use it, else its base
    number (NDPS 27(b) -> 27, KP Act 78(III) -> 78)."""
    a, s = key
    if key in supply_keys: return key
    base = re.match(r"\d+", s)
    return (a, base.group(0)) if base else key
