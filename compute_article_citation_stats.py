import os
import json
import xml.etree.ElementTree as ET
import re
import statistics


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XML_DIR = os.path.join(BASE_DIR, "fedlex_scraped_SR_XMLfiles")
JSON_DIR = os.path.join(BASE_DIR, "output_artikel_assignments")


def collect_xml_docs():
    docs = {}
    for name in os.listdir(XML_DIR):
        if not name.lower().endswith(".xml"):
            continue
        base = os.path.splitext(name)[0]  # SR-<srnr>-<date>-DE
        key = base  # keep full prefix with SR-
        docs[key] = os.path.join(XML_DIR, name)
    return docs


def collect_json_docs():
    docs = {}
    prefix = "large_LLM_artikel_output_"
    for name in os.listdir(JSON_DIR):
        if not name.lower().endswith(".json"):
            continue
        if not name.startswith(prefix):
            continue
        core = name[len(prefix):-5]  # strip prefix and .json
        key = core  # expected: SR-<srnr>-<date>-DE
        docs[key] = os.path.join(JSON_DIR, name)
    return docs


def count_articles_in_xml(path):
    """Count distinct article eIds (art_...) in the XML file."""
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as e:
        print(f"Failed to parse XML {path}: {e}")
        return 0

    article_ids = set()
    for elem in root.iter():
        tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
        if tag != "article":
            continue
        eid = elem.get("eId")
        if not eid:
            continue
        if eid.startswith("art_"):
            article_ids.add(eid)
    return len(article_ids)


def is_concrete_article_string(s: str) -> bool:
    """Return True if the assigned_articles element looks like a concrete article ref."""
    if not s or not isinstance(s, str):
        return False
    # Ignore generic descriptors
    lowered = s.lower()
    if "general reference" in lowered:
        return False
    if "internal reference" in lowered:
        return False
    # Require at least one digit
    if not re.search(r"\d", s):
        return False
    # Prefer strings that look like article citations (Art./Artikel)
    if not (re.search(r"\bArt\.?", s) or re.search(r"\bArtikel", s)):
        return False
    return True


def normalize_target(s: str) -> str:
    """Normalize target article string for deduplication."""
    # unify dashes
    s = s.replace("–", "-").replace("—", "-")
    # collapse whitespace
    s = re.sub(r"\s+", " ", s.strip())
    return s


def expand_article_range(s: str):
    """
    Try to expand simple range patterns like 'Art. 13-18' or 'Art. 13–18'.
    Returns a list of normalized strings; falls back to [normalized(s)] if not a simple numeric range.
    """
    s_norm = normalize_target(s)
    m = re.search(r"(Art\.?\s*)(\d+)\s*[-–]\s*(\d+)", s_norm)
    if not m:
        return [s_norm]
    prefix = m.group(1).strip()
    start = int(m.group(2))
    end = int(m.group(3))
    if end < start or end - start > 1000:
        # something odd, don't explode
        return [s_norm]
    out = []
    for n in range(start, end + 1):
        out.append(f"{prefix} {n}")
    return out


def analyze_json_file(path):
    """
    Analyze one JSON output file.

    Returns:
      - n_cites: count of unique (ARTICLE_EID, target_article) pairs,
                 only counting concrete article-like targets.
      - citing_flags: dict[ARTICLE_EID] -> {"has_general": bool, "has_specific": bool}
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Failed to read JSON {path}: {e}")
        return 0, {}

    pairs = set()
    citing_flags = {}

    if not isinstance(data, list):
        return 0, {}

    for item in data:
        if not isinstance(item, dict):
            continue
        src = item.get("ARTICLE_EID")
        if not src:
            continue
        # ensure entry exists
        flags = citing_flags.setdefault(
            src,
            {
                "has_general": False,
                "has_specific": False,
                "has_high": False,
                "has_medium": False,
                "has_low": False,
            },
        )

        # confidence level for this item (if present)
        conf = item.get("confidence")
        if isinstance(conf, str):
            cl = conf.strip().lower()
            if cl == "high":
                flags["has_high"] = True
            elif cl == "medium":
                flags["has_medium"] = True
            elif cl == "low":
                flags["has_low"] = True

        assigned = item.get("assigned_articles")
        if not isinstance(assigned, list):
            continue
        for raw in assigned:
            if not isinstance(raw, str):
                continue
            lowered = raw.lower()
            if "general reference" in lowered:
                flags["has_general"] = True
            # concrete article-like targets
            if not is_concrete_article_string(raw):
                continue
            flags["has_specific"] = True
            # expand ranges when possible
            for tgt in expand_article_range(raw):
                norm_tgt = normalize_target(tgt)
                pairs.add((src, norm_tgt))

    return len(pairs), citing_flags


def main():
    xml_docs = collect_xml_docs()
    json_docs = collect_json_docs()

    # keys like 'SR-<srnr>-<date>-DE'
    common_keys = sorted(set(xml_docs.keys()) & set(json_docs.keys()))

    if not common_keys:
        print("No matching XML/JSON document pairs found.")
        return

    total_articles_all = 0
    total_cites_all = 0
    ratios = []
    # Global citing-article flags: key is (document key, ARTICLE_EID)
    global_citing_flags = {}

    print("SR document statistics (only matching XML/JSON pairs):")
    print("key\tN_articles\tN_cites\tN_cites/N_articles")

    for key in common_keys:
        xml_path = xml_docs[key]
        json_path = json_docs[key]

        n_articles = count_articles_in_xml(xml_path)
        n_cites, citing_flags = analyze_json_file(json_path)

        if n_articles == 0:
            ratio = 0.0
        else:
            ratio = n_cites / n_articles

        print(f"{key}\t{n_articles}\t{n_cites}\t{ratio:.4f}")

        total_articles_all += n_articles
        total_cites_all += n_cites
        ratios.append(ratio)

        # Merge citing flags into global view
        for src, flags in citing_flags.items():
            gkey = (key, src)
            existing = global_citing_flags.get(
                gkey,
                {
                    "has_general": False,
                    "has_specific": False,
                    "has_high": False,
                    "has_medium": False,
                    "has_low": False,
                },
            )
            existing["has_general"] = existing["has_general"] or flags["has_general"]
            existing["has_specific"] = existing["has_specific"] or flags["has_specific"]
            existing["has_high"] = existing["has_high"] or flags["has_high"]
            existing["has_medium"] = existing["has_medium"] or flags["has_medium"]
            existing["has_low"] = existing["has_low"] or flags["has_low"]
            global_citing_flags[gkey] = existing

    if total_articles_all > 0:
        global_ratio = total_cites_all / total_articles_all
    else:
        global_ratio = 0.0

    if ratios:
        mean_ratio = sum(ratios) / len(ratios)
        min_ratio = min(ratios)
        max_ratio = max(ratios)
        median_ratio = statistics.median(ratios)
        # Use population standard deviation over all documents
        std_ratio = statistics.pstdev(ratios) if len(ratios) > 1 else 0.0
        # Quartiles (inclusive to keep endpoints meaningful for finite samples)
        try:
            q1, q2, q3 = statistics.quantiles(ratios, n=4, method="inclusive")
        except TypeError:
            # Older Python without 'method' parameter
            q1, q2, q3 = statistics.quantiles(ratios, n=4)
    else:
        mean_ratio = 0.0
        min_ratio = max_ratio = median_ratio = std_ratio = q1 = q2 = q3 = 0.0

    # Global citing-article statistics
    total_citing_articles = len(global_citing_flags)
    if total_citing_articles > 0:
        n_general = sum(1 for f in global_citing_flags.values() if f["has_general"])
        n_specific = sum(1 for f in global_citing_flags.values() if f["has_specific"])
        n_both = sum(
            1 for f in global_citing_flags.values() if f["has_general"] and f["has_specific"]
        )
        pct_general = n_general / total_citing_articles
        pct_specific = n_specific / total_citing_articles
        pct_both = n_both / total_citing_articles

        n_high = sum(1 for f in global_citing_flags.values() if f["has_high"])
        n_medium = sum(1 for f in global_citing_flags.values() if f["has_medium"])
        n_low = sum(1 for f in global_citing_flags.values() if f["has_low"])

        # For confidence percentages, restrict denominator to articles
        # that have at least one confidence label at all.
        total_conf_articles = sum(
            1 for f in global_citing_flags.values() if (f["has_high"] or f["has_medium"] or f["has_low"])
        )
        if total_conf_articles > 0:
            pct_high = n_high / total_conf_articles
            pct_medium = n_medium / total_conf_articles
            pct_low = n_low / total_conf_articles
        else:
            pct_high = pct_medium = pct_low = 0.0
    else:
        n_general = n_specific = n_both = 0
        pct_general = pct_specific = pct_both = 0.0
        n_high = n_medium = n_low = 0
        pct_high = pct_medium = pct_low = 0.0

    print("\n=== Aggregate metrics ===")
    print(f"Total documents: {len(common_keys)}")
    print(f"Sum of N_articles: {total_articles_all}")
    print(f"Sum of N_cites: {total_cites_all}")
    print(f"Global ratio (Σ N_cites / Σ N_articles): {global_ratio:.4f}")
    print(f"Mean of document ratios (avg N_cites/N_articles): {mean_ratio:.4f}")
    print(f"Min document ratio: {min_ratio:.4f}")
    print(f"Max document ratio: {max_ratio:.4f}")
    print(f"Median document ratio: {median_ratio:.4f}")
    print(f"Std dev of document ratios: {std_ratio:.4f}")
    print(f"Q1 (25th percentile): {q1:.4f}")
    print(f"Q2 (50th percentile, median): {q2:.4f}")
    print(f"Q3 (75th percentile): {q3:.4f}")
    print("\n=== Global citing-article statistics ===")
    print(f"Total citing articles (ARTICLE_EID present in JSON): {total_citing_articles}")
    print(f"Articles with at least one general reference: {n_general} ({pct_general:.4%})")
    print(f"Articles with at least one specific article reference: {n_specific} ({pct_specific:.4%})")
    print(f"Articles with both general and specific references: {n_both} ({pct_both:.4%})")
    print("\n=== Global citing-article confidence statistics ===")
    print("Percentages are out of citing articles that have at least one confidence label.")
    print(f"Articles with at least one HIGH-confidence assignment: {n_high} ({pct_high:.4%})")
    print(f"Articles with at least one MEDIUM-confidence assignment: {n_medium} ({pct_medium:.4%})")
    print(f"Articles with at least one LOW-confidence assignment: {n_low} ({pct_low:.4%})")


if __name__ == "__main__":
    main()


