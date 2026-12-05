---
title: "From GitHub to the graph"
description: "Where the data lives, how it is indexed (an RDF graph, and search and line indexes), and what serves it."
---
<!-- Adapted from scta-wiki/docs/architecture.md (its first section, "GitHub to the published services"),
     with the build steps from scta-rdf's readme. The RDF is not the only way the data is indexed (J. Witt,
     2026-11-27). Updated 2026-12-05: the Lucene index in eXist gave way to scta-api's search and line indexes. -->

Everything the SCTA publishes is derived from source files kept in repositories on GitHub. Those
repositories are the **source of truth**. From them the SCTA builds **indexes**, and serves everything
from those: the RDF graph, rebuilt every night, and indexes of the words of the transcriptions and of their
lines on the manuscript pages. Any of it can be rebuilt from the repositories.

<figure class="arch">
<svg viewBox="0 0 880 300" role="img" aria-labelledby="arch-title" xmlns="http://www.w3.org/2000/svg">
<title id="arch-title">The repositories on GitHub feed the indexes: the RDF graph, and the search and line indexes built from the texts and the line coordinates; all the outputs (SPARQL, the resource API and catalogue, IIIF, OAI-PMH, texts and search, lines, the MCP server, viewers) are served from these indexes.</title>
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" style="fill:var(--scta-muted)"/></marker></defs>
<g style="font-family:var(--scta-sans);font-size:14.5px">
<rect x="6" y="8" width="214" height="284" rx="5" style="fill:var(--scta-parchment);stroke:var(--scta-rule)"/>
<text x="20" y="32" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">ON GITHUB</text>
<rect x="20" y="46" width="186" height="50" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="67" style="font-weight:600;fill:var(--scta-ink)">scta-projectfiles</text><text x="31" y="85" style="font-size:12px;fill:var(--scta-muted)">EDF: work structure</text>
<rect x="20" y="104" width="186" height="50" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="125" style="font-weight:600;fill:var(--scta-ink)">scta-codices</text><text x="31" y="143" style="font-size:12px;fill:var(--scta-muted)">CDF: codices</text>
<rect x="20" y="162" width="186" height="50" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="183" style="font-weight:600;fill:var(--scta-ink)">scta-coordinates etc.</text><text x="31" y="201" style="font-size:12px;fill:var(--scta-muted)">lines, people, articles</text>
<rect x="20" y="220" width="186" height="58" rx="3" style="fill:#fff;stroke:var(--scta-rubric)"/><text x="31" y="241" style="font-weight:600;fill:var(--scta-ink)">scta-texts</text><text x="31" y="258" style="font-size:12px;fill:var(--scta-muted)">TEI transcriptions,</text><text x="31" y="272" style="font-size:12px;fill:var(--scta-muted)">one repository per text</text>
<rect x="270" y="8" width="336" height="284" rx="5" style="fill:none;stroke:var(--scta-rule);stroke-dasharray:4 4"/>
<text x="286" y="32" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">INDEXES</text>
<rect x="286" y="46" width="304" height="110" rx="5" style="fill:var(--scta-ink)"/>
<text x="302" y="70" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:#e0a39c">RDF GRAPH · NIGHTLY BUILD</text>
<text x="302" y="94" style="font-weight:600;fill:#fff">scta-rdf → triple store</text>
<text x="302" y="114" style="font-size:12px;fill:#cfd3d7">structure, witnesses, people, citations</text>
<text x="302" y="132" style="font-size:12px;fill:#cfd3d7">Jena TDB + Fuseki · sparql.scta.info</text>
<rect x="286" y="168" width="304" height="110" rx="5" style="fill:var(--scta-charcoal)"/>
<text x="302" y="192" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:#e0a39c">SEARCH AND LINES · DAILY</text>
<text x="302" y="216" style="font-weight:600;fill:#fff">scta-api → its own indexes</text>
<text x="302" y="236" style="font-size:12px;fill:#cfd3d7">every word of every canonical text,</text>
<text x="302" y="254" style="font-size:12px;fill:#cfd3d7">every line on the manuscript pages</text>
<rect x="654" y="8" width="220" height="284" rx="5" style="fill:#fff;stroke:var(--scta-rule)"/>
<text x="668" y="32" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">OUTPUTS</text>
<text x="668" y="60" style="fill:var(--scta-ink)">SPARQL</text>
<text x="668" y="88" style="fill:var(--scta-ink)">Resource API, catalogue</text>
<text x="668" y="116" style="fill:var(--scta-ink)">IIIF, OAI-PMH</text>
<text x="668" y="144" style="fill:var(--scta-ink)">Texts and search</text>
<text x="668" y="172" style="fill:var(--scta-ink)">Lines</text>
<text x="668" y="200" style="fill:var(--scta-ink)">MCP for AI assistants</text>
<text x="668" y="228" style="fill:var(--scta-ink)">Viewers</text>
<path d="M220 150 H266" style="stroke:var(--scta-muted);stroke-width:1.6;fill:none" marker-end="url(#arr)"/>
<path d="M606 150 H650" style="stroke:var(--scta-muted);stroke-width:1.6;fill:none" marker-end="url(#arr)"/>
</g>
</svg>
<figcaption>Everything to the right of GitHub is derived: the indexes are built from the repositories, and every output is served from the indexes.</figcaption>
</figure>

## The sources of truth

| Repository | Holds | Format |
| --- | --- | --- |
| **scta-projectfiles** | One file per work: its structure (books, distinctions, questions, ...), its parts' titles, its author, its manuscripts. The entry point of the build. | [EDF](../edf/) |
| **scta-texts** | One repository per text, one folder per item, with the TEI transcriptions (critical, diplomatic, translations) and a `transcriptions.xml` naming the file to use. The source of truth for the texts themselves. | [LombardPress Schema](../lombardpress/) |
| **scta-codices** | Manuscripts and printed editions: their surfaces (folios, pages) and which items they carry. | [CDF](../cdf/) |
| **scta-coordinates** | Where each line is on each page image, for the codices whose lines have been recorded (without the text, which comes from the transcriptions). | PAGE XML |
| **scta-people** | The prosopography: names, dates, religious orders, links to Wikidata. | |
| **scta-articles**, **scta-misc-data** | Article registries; hand-made lists such as work groups and expression types. | [TDF](../tdf/), RDF |

## The nightly build

Every night the build (`scta-rdf`) turns these files into one RDF graph, following the
[SCTA RDF schema](../rdf-classes/):

1. **Update** its copies of the repositories from GitHub.
2. **Build** the graph. Each Expression Description File becomes a tree of expressions, with their
   manifestations (one per witness) and transcriptions. The transcription marked for extraction in
   `transcriptions.xml` supplies the paragraphs and what the text itself records: quotations, references,
   the names and works it mentions. Codices, people, work groups and articles are added from their own
   files, and inverse relations are filled in, so that a link can be followed from either end.
3. **Load** the result into the triple store (Apache Jena TDB), which Fuseki serves for SPARQL queries.

The build keeps a hash of every file it processes and every graph it loads, and skips what hasn't
changed, so a nightly run only does the work the day's changes require.

## The search and line indexes

The graph knows a text's structure and what it cites, but not every word of it. For the words, the API
service (`scta-api`) keeps its own copy of the texts, downloaded from GitHub every morning, and builds two
more indexes from them:

- a **search index** of every word of every canonical paragraph, with the paragraph's place from the graph
  (work, author, question), so a search can be narrowed by them;
- a **line index**, which joins the line positions in scta-coordinates with the transcriptions of each
  witness: which words are on which line of which page, and where on the page image.

The RDF graph is not the only way the data is indexed, and needn't be: each index answers the questions it
is good at. (These replace the full-text index that eXist, at exist.scta.info, used to keep; eXist still
answers its old addresses while their clients move.)

## What reads the indexes

Nothing serves the source files directly; every output reads one of the indexes (or the TEI they were
built from):

- the **SPARQL endpoint** ([sparql.scta.info](https://sparql.scta.info)), for anyone;
- the **resource API** and the **catalogue**: every resource's description at its own URI
  ([Using the data](../using-the-data/));
- **IIIF** manifests for the manuscripts, with every recorded line on the page; **OAI-PMH** for library
  aggregators;
- the **texts** themselves ([corpus API](../corpus-api/)), resolved through the graph to the TEI, and
  **search** over them, which uses both indexes: the search index to find the words, the graph to say where
  they are and to narrow the search;
- the **lines** of the manuscripts ([lines API](../lines-api/)), from the line index;
- the **MCP server** for AI assistants ([MCP](../mcp/)), which reads all of the above;
- the **viewers**, for titles, structure and links.

## What this means in practice

- **A change appears the next day.** A pull request merged into a text or a project file is in the graph
  after the following nightly build, and in the texts, search and lines the morning after it is merged.
- **Fix data at its source.** A wrong title or a missing part is corrected in the EDF, a transcription
  error in the TEI ([Corrections and issues](../corrections/)), never in the graph or a service.
- **Anything downstream can be rebuilt.** The indexes, the API caches and the catalogue hold nothing that
  isn't in the repositories.
