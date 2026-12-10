"""Compare museum COI on a common focal barcode or each reference's full overlap."""
from functools import lru_cache

DNA = "ACGT"


@lru_cache(maxsize=4096)
def nucleotide_masks(sequence):
    masks = [sum(1 << i for i, char in enumerate(sequence) if char == base) for base in DNA]
    return masks, sum(masks)


def compare(query, reference):
    """Maximize ungapped matches minus mismatches with >=300 unambiguous calls."""
    query = query.upper().replace("-", "")
    reference = reference.upper().replace("-", "")
    left, valid_left = nucleotide_masks(query)
    best = None
    for strand, sequence in [("+", reference), ("-", reference.translate(str.maketrans("ACGT", "TGCA"))[::-1])]:
        right, valid_right = nucleotide_masks(sequence)
        for offset in range(300 - len(sequence), len(query) - 299):
            if offset < 0:
                width = (valid_left & (valid_right >> -offset)).bit_count()
                matches = sum((a & (b >> -offset)).bit_count() for a, b in zip(left, right))
            else:
                width = (valid_left & (valid_right << offset)).bit_count()
                matches = sum((a & (b << offset)).bit_count() for a, b in zip(left, right))
            if width < 300:
                continue
            errors = width - matches
            score = (matches - errors, width)
            if best is None or score > best[0]:
                best = (score, {"sites": width, "differences": errors, "strand": strand, "offset": offset})
    return best[1] if best else None
