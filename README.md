# Source records and reproducible corpus comparisons

Anonymous supplementary material for *Morpheme boundaries and part of speech in Korean corpus annotation*.

This package documents the attested comparisons and reproduces the three principal quantitative tables. It preserves the released analyses. The corpus queries do not decide whether a native tag is linguistically justified.

## Package contents

| File | Contents |
| --- | --- |
| `source-locators.tsv` | Fourteen principal native corpus occurrences, their original morphological analyses and source locators, and seven corresponding dependency records. |
| `dictionary-evidence.tsv` | Dictionary entry identifiers and the lexical classifications relevant to the base, predicate and copular comparisons. |
| `input-manifest.tsv` | File names, SHA-256 checksums and distribution URLs for the seven public UD files and 112 PKT-UD files used in the counts. |
| `audit.py` | Executable searches and aggregation, using Python 3.9 or later and its standard library. |
| `expected-counts.json` | The results against which a reproduction is checked. These counts retain the manuscript's lexical sample and selection conditions. |
| `reported-results/` | The verified count tables and occurrence locators, including every selected row or PUD pair. Corpus sentences and complete source trees are not included. |

## Input distributions

Use the unmodified `r2.14` distributions of [Korean-GSD](https://github.com/UniversalDependencies/UD_Korean-GSD/tree/r2.14), [Korean-Kaist](https://github.com/UniversalDependencies/UD_Korean-Kaist/tree/r2.14), and [Korean-PUD](https://github.com/UniversalDependencies/UD_Korean-PUD/tree/r2.14). For GSD and Kaist, include the training, development and test files. PUD has one test file. The original [Penn Korean Universal Dependency Treebank](https://catalog.ldc.upenn.edu/LDC2023T05), LDC2023T05, supplies 112 `*.conllu` files in its `data` directory. Obtain that distribution separately under its access conditions.

Place the three public repositories under one input directory, or put their seven named CoNLL-U files directly in that directory. The script locates files by name and rejects ambiguous matches. Supply the original PKT-UD `data` directory separately. The script checks the exact file set and byte-level checksums before counting. A subsequent UD release or a revised PKT-UD distribution is a different input and is rejected rather than silently substituted.

The native attestations additionally refer to the Sejong morphologically annotated corpus, the original KAIST constituency distribution and Penn Korean Version 2.0 plus revised Version 1.1. Those source corpora are not redistributed. The Version 1.1 military-text example is distinguished from the Version 2.0 newswire material converted in LDC2023T05.

## Local corpus access

No source treebank files are included in this repository, including Sejong, Penn Korean, PKT-UD, or the public UD inputs. Readers obtain the required distributions separately and keep them outside the repository. The command-line input paths point to those local copies; the script reads them without copying them into this package. Access to the original PKT-UD distribution is required for the complete four-resource audit. The published count tables and occurrence locators can be inspected without access to the source corpora.

The repository contains code, aggregate results, file checksums and source locators. The short word-level annotations in `source-locators.tsv` document the examples discussed in the paper; they are not complete corpus sentences or treebank files. The included `.gitignore` excludes common local input directories, treebank file formats and generated record exports. Keep the `reproduced/` outputs local: the audit writes selected source annotations there for inspection, whereas `reported-results/` contains the count summaries and locator-only files prepared for distribution.

## Reproduce the counts

Run the following command from this package directory, replacing the two input paths with the locations of the original distributions:

```sh
python3 audit.py --ud-root /path/to/ud-r2.14 --pkt-dir /path/to/LDC2023T05/data --output reproduced
```

The script writes all selected records, count tables and `counts.json`, then compares the result with `expected-counts.json`. The complete run must reproduce:

| Comparison | Expected result |
| --- | --- |
| Four corpus totals | GSD 6,339 sentences / 80,322 integer-ID words; Kaist 27,363 / 350,090; PUD 1,000 / 16,584; PKT-UD 5,010 / 132,041. |
| `tab:adjective-paradigm` | Four form–analysis groups: 205, 6, 29 and 8 occurrences, with the dependency-relation subtotals reported in the manuscript. |
| `tab:shared-modifiers` | Fifteen shared strings; GSD 26 single-word occurrences, PKT-UD 54, Kaist 179, and PUD 21 two-word pairs. |
| `tab:extended-segmentation` | 692 selected rows: 512 `xsm/VERB`, 41 `paa/ADJ`, 63 `xsv/VERB`, 75 `jp/VERB` and one other analysis. |

The files under `reported-results/` were generated by this procedure. The two locator files give one entry per counted row or PUD pair, so an occurrence can be retrieved without distributing its sentence. An occurrence in both analyses remains in both locator files; these files document different comparisons and are not intended to be pooled as independent observations.

## Selection and aggregation

Only integer-ID CoNLL-U rows count as syntactic words. Multiword-token ranges and empty-node rows are excluded. Punctuation is included in corpus word totals. All supplied sentences are counted as distributed, without deduplication across splits or resources. Exact `FORM` strings are used; no spelling or Unicode normalization is applied.

For `tab:adjective-paradigm`, select every Korean-Kaist row whose `FORM` is 중요한 or 중요하다. Group the selected rows by their recorded form, ordered `LEMMA` and `XPOS` sequences, UPOS and dependency relation. Selection does not depend on UPOS or relation.

For `tab:extended-segmentation`, select the exact declarative and ordinary nonpast adnominal forms of the thirteen citations listed in the table. The code defines each citation and its two written forms explicitly. Pair `LEMMA` and `XPOS` components in their recorded order. The native structure determines the `xsm`, `paa`, `xsv`, `jp` or `other` group before UPOS is tabulated. The script retains the 22 necessity/seriousness occurrences with native `xsv` and the one adverbial 가능한 occurrence as separate observations; it makes no automatic category correction. The script outputs an unanticipated analysis or UPOS rather than forcing it into a reported tag-pair column, and the final comparison then fails if the counts differ.

For `tab:shared-modifiers`, obtain single words ending in 적인 independently from GSD, Kaist and PKT-UD. In PUD, obtain adjacent integer-ID words whose first form ends in 적 and whose second form is 인. Require `SpaceAfter=No` on the first word and require the second word to depend on the first by `cop`. Concatenate these two `FORM` values. Intersect the string inventories, first across GSD, Kaist and PUD (sixteen strings), and then with PKT-UD (fifteen). Select every occurrence of the shared strings. A PUD pair counts once, and its external dependency relation is that of its first, nominal member; both recorded UPOS values are preserved. No UPOS requirement is used in selecting candidates. These are independent corpus occurrences, not parallel annotations of the same sentences.

## Retrieve the native examples

`source-locators.tsv` uses the manuscript's LaTeX labels to connect each record to its discussion. For Sejong morphology, the surface-record identifier is authoritative; locate that identifier in the source document and inspect the target form and its paired analysis. The document code is given without imposing a file extension, which can differ between distribution and export formats. Token indices from processed caches are not presented as original Sejong indices.

For Penn Korean Version 2.0, find the `;;` header containing the given internal sentence identifier in the named UTF-8 file. Read the following bracketed tree up to the next sentence header. The two 계획이라는 cases are `3100044:25` and `3160025:30`; their original tags are `NNC+PAN` and `NNC+CO+EAN`, respectively. The conversion identifiers are independently recorded as `310004.fid-s25`, token 12, and `316002.fid-s30`, token 23. Locate these `sent_id` values in the named PKT-UD files and retrieve the integer-ID rows. The internal Penn identifier and conversion identifier are different namespaces; do not infer one by copying the other.

For KAIST, the original `.TREE` files place a surface sentence after a semicolon. The listed 1-based line intervals identify that sentence and its tree. Attached morphemes can occur outside the subtree containing their host, so reconstruct the contiguous morpheme sequence rather than requiring it to form one constituent. `source-locators.tsv` supplies the corresponding Korean-Kaist sentence and token identifiers where a source-to-conversion comparison is made.

The naming diagnostics and the constructed nominalization examples are not corpus attestations and have no source-record identifier. No identifier has been assigned to them. Final punctuation is omitted from the short native analyses in the locator table where the manuscript likewise omits it.

## Lexical evidence and interpretive limits

`dictionary-evidence.tsv` identifies the relevant entries in the supplied Sejong predicate dictionary and the Standard Korean Language Dictionary. It preserves the distinction between the dictionary POS of a full predicate, the source corpus tag of a shorter base and the UPOS of a complete eojeol. The Sejong entry identifier `vv:아니다:1` has the lexical POS field `va`; its identifier prefix is not used to override that field. The sufficient-root entry is distinguished from unrelated homographic noun entries. The particle-marked 충분 occurrence remains an interpretive question, as stated in the manuscript's footnote.

Corpus locators and exact counts make the empirical comparisons inspectable. They do not establish that every source annotation is correct, nor do they resolve lexical adjudication by numerical agreement.
