"""Trait aggregation against the genotype-aware SNP lookup table.

Each recognized ``(rsid, genotype)`` pair contributes to a single trait. When
multiple SNPs map to the same trait, the highest-confidence call wins and all
contributing rsIDs are collected into ``source_snps``.
"""

import json
import os

LOOKUP_PATH = os.path.join(os.path.dirname(__file__), "snp_lookup.json")


def load_lookup(path=LOOKUP_PATH):
    """Load the SNP lookup table into memory (called once at startup)."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def score_traits(parsed_snps, lookup):
    """Aggregate parsed SNPs into traits.

    Returns ``(recognized_count, traits, trait_values)`` where ``traits`` is a
    list of ``{trait, value, confidence, source_snps}`` and ``trait_values`` maps
    each internal trait key to its winning value (used to build the face key).
    """
    by_trait = {}
    recognized_count = 0

    for snp in parsed_snps:
        entry = lookup.get(snp["rsid"])
        if not entry:
            continue

        genotype = snp["genotype"]
        call = entry["genotypes"].get(genotype) if genotype else None
        if not call:
            # Recognized rsID but genotype not in table -> ignore (FR-07).
            continue

        recognized_count += 1
        trait_key = entry["trait"]
        record = by_trait.get(trait_key)
        if record is None:
            record = {
                "label": entry.get("label", trait_key),
                "value": call["value"],
                "confidence": call["confidence"],
                "source_snps": [],
            }
            by_trait[trait_key] = record

        record["source_snps"].append(snp["rsid"])
        if call["confidence"] > record["confidence"]:
            record["value"] = call["value"]
            record["confidence"] = call["confidence"]

    traits = []
    trait_values = {}
    for trait_key, record in by_trait.items():
        traits.append(
            {
                "trait": record["label"],
                "value": record["value"],
                "confidence": round(record["confidence"], 2),
                "source_snps": record["source_snps"],
            }
        )
        trait_values[trait_key] = record["value"]

    return recognized_count, traits, trait_values
