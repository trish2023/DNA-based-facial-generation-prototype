"""SNP extraction from raw DNA sample text.

The parser scans the uploaded file line by line, pulling out every rsID token
(pattern ``rs[0-9]+``) along with the genotype on the same line. Genotype is
needed because the lookup table is genotype-aware (e.g. rs1426654 AA -> light,
GG -> dark).
"""

import re

RSID_RE = re.compile(r"rs\d+", re.IGNORECASE)
# A genotype is 1-2 nucleotide letters (A, C, G, T), e.g. "AA", "CT", "G".
GENOTYPE_RE = re.compile(r"\b([ACGT]{1,2})\b", re.IGNORECASE)


def extract_snps(text):
    """Return a list of ``{"rsid", "genotype"}`` dicts, one per rsID found.

    ``genotype`` is the last nucleotide token appearing after the rsID on the
    same line, upper-cased. It is ``None`` when no genotype is present.
    """
    results = []
    for line in text.splitlines():
        match = RSID_RE.search(line)
        if not match:
            continue

        rsid = match.group(0).lower()

        # Look for a genotype token in the portion of the line after the rsID.
        tail = line[match.end():]
        genotypes = GENOTYPE_RE.findall(tail)
        genotype = genotypes[-1].upper() if genotypes else None

        results.append({"rsid": rsid, "genotype": genotype})

    return results
