# Any researcher: build the bench from their own record

Use this when someone gives their name, asks to be looked up, or works in a field with no pack. The published record is the best description of what a researcher does. Read it, then build the bench their actual work calls for.

A person's record is public, but looking someone up is still personal. Tell them what you are about to search before you search, show them what you found, and let them correct it. Look up only the person in front of you, on their own request. The one exception is a demonstration on a deceased public figure whose record is already widely studied: say that it is a demonstration, ask no one to confirm on their behalf, and open no private material.

Budget: about forty requests and ten minutes for steps 1 to 3. When the budget runs out, stop and show what you have. A short, true map beats a complete one that took an hour.

## 1. Find them

Ask for their name as they publish it and one disambiguator: an institution, an ORCID iD, a co-author or a paper title.

Identity is settled by a paper, not by a name. Open one paper the person names (or, with an ORCID iD, one work listed on that ORCID record), read the byline and affiliation, and follow that paper's DOI to the author record in each index. An ORCID iD that they give you still has to match a work they recognise.

Query every source in the first three rows, even after identity is certain, because the comparison between them is part of the result:

| Source | Request | Gives | Access |
| --- | --- | --- | --- |
| ORCID public API | `pub.orcid.org/v3.0/expanded-search/?q=given-names:X AND family-name:Y` with `Accept: application/json` | Identity, affiliations, the works they list themselves. Often empty for researchers who never registered | No key |
| OpenAlex | `api.openalex.org/authors?search=NAME&select=id,display_name,works_count,cited_by_count,summary_stats,last_known_institutions,orcid`; the h-index is `summary_stats.h_index` | Candidates, works, citations, h-index, topics, open-access locations | No key on a small shared daily budget. A free key gives more; it is tied to the person's email, so ask before requesting one |
| Semantic Scholar Graph API | `api.semanticscholar.org/graph/v1/paper/DOI:THE_DOI?fields=title,authors` to get the author id, then `/author/ID?fields=name,affiliations,paperCount,citationCount,hIndex` | A second count of papers, citations and h-index | No key at low volume. The author search endpoint is the first to rate-limit; the DOI route usually works |
| Crossref | `api.crossref.org/works/THE_DOI` | Bibliographic metadata for anything with a DOI | No key |
| arXiv API | `export.arxiv.org/api/query` | Preprints with full text. It is a preprint index, not an authority on who an author is | No key |
| Field indexes: NASA ADS (astronomy, free token), INSPIRE-HEP, zbMATH Open, DBLP, PubMed and Europe PMC | | Field-complete records and identifiers | Mostly no key |

Requests fail. On a 429 or a timeout, wait once and retry once, then take another route and write the failure down. Use `curl` with a five-minute limit for anything large; a truncated download parses as garbage, so check that JSON parses and that a count of returned records matches the count the response declares.

Name searches return several people, and indexes both split one person into several profiles and merge strangers into one. Never merge or add profiles by guesswork. Record every candidate in `sources/identity.md`:

```text
candidate: OpenAlex A5075169706
decision: accepted | rejected | possible split | contaminated
evidence: byline and affiliation of DOI 10.1086/158003 match
decided by: the paper | the researcher (their words, quoted)
```

Show the candidates with affiliation, field and two titles each, and ask which are theirs.

Report the h-index from each source with its date, and say that they disagree: each index counts a different set of papers, and a contaminated profile inflates or deflates it. These are raw database values. It is a number about a database, and it is the person's to interpret.

## 2. Read the record

1. Pull the works list sorted by citations, 200 per page, following `page=2` and onward until the declared count is reached. Ask for the fields you will use and no more: `select=id,doi,title,publication_year,authorships,cited_by_count,primary_location,open_access` (full records for hundreds of works are too large to download reliably). Save the raw responses under `sources/record/` and log every request, with its status, in `sources/record/requests.jsonl`.
2. Fetch the full text of what is legally open: arXiv, the publisher's open-access copy, a repository copy. Start with their five most recent papers and their five most cited. For a researcher who is no longer publishing, "recent" means the last five years of their own publishing, not the calendar. Do not use shadow libraries. A paper you could not open is listed as "not opened", with the reason.
3. Ask once whether they keep their own papers, drafts or a reference library on this computer and whether you may read them. Read only the folder they name. A Zotero or EndNote library, if present and permitted, is the best map of what they read.
4. From what you opened (never from titles alone, never from memory), extract for each line of work: the question, the methods, the data and where it lives, the software named, the stated limitations, and the "future work" they wrote themselves. Keep the paper and section for each item.

## 3. Draw the map

Write `sources/research-map.md` and show it to them:

- **Lines of work.** One thread for each cluster of papers you actually opened, each with its years, key papers and collaborators. Three opened papers support at most three threads. Say how many of their works the map rests on.
- **Methods and tools.** What they actually use, by evidence: named in methods sections, acknowledgements and code links.
- **Data.** Archives, instruments, collections and field sites their work draws on; which are open.
- **Open questions in their own words.** Quoted from their papers' closing sections, with the reference. A question from an old paper is a historical question until you have checked whether it has been answered.
- **Where the field moved.** For the one or two threads they care about most, what has been published since their last paper on it. Search, open, cite. Offer the rest as menu items.
- **What you could not determine.**

Then ask: "What did I get wrong, and what are you working on now that is not in here yet?" Save their exact words. Their word decides which records are theirs, what they meant and what they are doing now. It does not overwrite what a paper or a dataset says: where they and the record disagree on a fact, keep both and mark the conflict.

## 4. Build the bench for that map

Follow BENCH.md. Install what their methods sections name and nothing speculative. Where a pack in `research/fields/` covers one of their threads, use its Bench and Traps sections. Write `AGENTS.md` for the bench from the map: their field's conventions as their own papers practise them (units, notation, reference styles, statistical habits).

## 5. First light, from their own work

Take one number, figure or small result from one of their own open papers and get it again. Choose the lightest one that is real. Nothing shows a researcher what a staff is faster than watching it re-derive a result they know to be true.

Before computing, write `receipts/criterion.md`: the published value with its page and table, the estimator you will use, the exact selection (which rows, which interval), the tolerance that counts as agreement, and the errors your number will leave out. Then compute, compare and write the receipt. Check the arithmetic by a second route (another library, another agent) and say that this checks arithmetic and not the data.

Label what you did with one of these, and use no stronger word:

| Label | Meaning |
| --- | --- |
| reproduced | Their data, their method, their number |
| corroborated with later data | A newer open dataset on the same object or sample gives a consistent value. The estimator usually differs; say how |
| standard result with their toolchain | Their data are not open or the result is too heavy, so you reproduced a well-known result in their field with the tools their papers name |

A mismatch is not a failure of the session. Report it plainly, find the cause together (a data release, a parameter, a typo in the paper, your error) and record it.

## 6. The menu, written for this person

Offer things that only make sense for them. Shapes that usually land:

- "Re-run the analysis from my [year] paper on the data released since."
- "Find every paper that cites my [paper] and disagrees with it, and show me the passage."
- "What have my five closest competitors published in the last eighteen months?"
- "Take the future-work paragraph from my [paper] and tell me which of those have now been done, and by whom."
- "Check every reference in my draft resolves and says what I say it says."
- "Build the table I keep meaning to build": every measurement of some quantity across their subfield's literature, with the page each came from.
- "Turn my methods section into code that runs."
- "Set up a second agent as a hostile referee for this draft."

Then the guide: GUIDE.md, on request.

## Limits

- An index can be wrong about who wrote what, especially for common names. A paper's byline and the person's own word decide; a profile page does not.
- Citation counts and h-indexes differ between sources and lag. Report, do not rank.
- Reading abstracts is not reading papers. Say which you did for each claim.
- Unpublished work, grant proposals and referee reports in their folders are confidential by default. Read only with their say-so and keep everything on their computer.

## Tested

A fresh agent followed an earlier version of this page on one name, Vera C. Rubin, on 2026-12-03. It reported eleven problems with the instructions, and this version answers them. The receipt, including every request that failed and everything it did not finish, is [receipts/profile-vera-rubin.md](receipts/profile-vera-rubin.md). This version has not been run again.
