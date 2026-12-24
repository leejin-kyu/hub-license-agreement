# -*- coding: utf-8 -*-
"""Shared licence-family map and agreement coding (fixed in analysis_plan_v1, 2026-12-24)."""
PERMISSIVE = {"apache-2.0","mit","bsd","bsd-2-clause","bsd-3-clause","bsd-3-clause-clear","cc-by-4.0","cc-by-3.0","cc0-1.0","unlicense",
 "artistic-2.0","isc","zlib","pddl","odc-by","wtfpl","bsl-1.0","ecl-2.0","afl-3.0","ms-pl","postgresql","cc-by-2.0","cc-by-2.5","cc"}
SHARE_ALIKE_PREFIX = ("cc-by-sa","gpl","lgpl","agpl","gfdl","epl")
SHARE_ALIKE = {"odbl","mpl-2.0","osl-3.0"}
NC_PREFIX = ("cc-by-nc",)
ND = {"cc-by-nd-4.0"}
USE_RESTRICTED_PREFIX = ("openrail","bigscience-","bigcode-openrail","llama","gemma")
USE_RESTRICTED = {"creativeml-openrail-m","deepfloyd-if-license","apple-ascl","c-uda"}

def family(lic):
    if lic is None: return "missing"
    l = lic.lower().strip()
    if l in ("other","unknown",""): return "other"
    if l.startswith(NC_PREFIX): return "non-commercial"
    if l in ND: return "no-derivatives"
    if l in USE_RESTRICTED or l.startswith(USE_RESTRICTED_PREFIX): return "use-restricted"
    if l in SHARE_ALIKE or l.startswith(SHARE_ALIKE_PREFIX): return "share-alike"
    if l in PERMISSIVE or l.startswith("bsd"): return "permissive"
    return "other"

RESTRICTIVE = {"non-commercial","use-restricted","share-alike","no-derivatives"}

def agreement(copy_fam, up_fam):
    """up_fam: permissive/share-alike/non-commercial/no-derivatives/use-restricted/unspecified/mixed/other-custom"""
    if copy_fam == "missing": return "missing"
    if up_fam in ("unspecified","mixed","mixed-per-item"):
        return "unsupported-assertion" if copy_fam == "permissive" else "indeterminate"
    if copy_fam == "other": return "indeterminate"
    if up_fam == "other-custom":
        return "understated" if copy_fam == "permissive" else "cross-restrictive"
    u = up_fam
    if copy_fam == u: return "consistent"
    if copy_fam == "permissive" and u in RESTRICTIVE: return "understated"
    if copy_fam == "share-alike" and u == "non-commercial": return "understated"
    if u == "permissive" and copy_fam in RESTRICTIVE: return "overstated"
    if u == "share-alike" and copy_fam == "non-commercial": return "overstated"
    return "cross-restrictive"

def first_license(tags):
    ls = [t.split(":",1)[1] for t in tags if t.startswith("license:")]
    return ls[0] if ls else None

def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"), float("nan"))
    p = k/n; d = 1+z*z/n; c = (p + z*z/(2*n))/d; h = z*((p*(1-p)/n + z*z/(4*n*n))**0.5)/d
    return (p, c-h, c+h)


