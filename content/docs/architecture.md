---
title: "From GitHub to the graph"
description: "Where the data lives, how the nightly build turns it into one linked-data graph, and what serves it."
---
<!-- Adapted from scta-wiki/docs/architecture.md (its first section, "GitHub to the published services"),
     with the build steps from scta-rdf's readme. -->

Everything the SCTA publishes is derived from source files kept in repositories on GitHub. Those
repositories are the **source of truth**: everything downstream (the graph, the APIs, the catalogue)
can be rebuilt from them, and is, every night.

<figure class="arch">
<svg viewBox="0 0 880 280" role="img" aria-labelledby="arch-title" xmlns="http://www.w3.org/2000/svg">
<title id="arch-title">GitHub repositories feed a nightly build, which produces the SCTA graph; services read the graph, and the texts are also served directly from the TEI.</title>
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" style="fill:var(--scta-muted)"/></marker></defs>
<g style="font-family:var(--scta-sans);font-size:14.5px">
<rect x="6" y="8" width="214" height="264" rx="5" style="fill:var(--scta-parchment);stroke:var(--scta-rule)"/>
<text x="20" y="32" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">ON GITHUB</text>
<rect x="20" y="44" width="186" height="46" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="64" style="font-weight:600;fill:var(--scta-ink)">scta-projectfiles</text><text x="31" y="81" style="font-size:12px;fill:var(--scta-muted)">EDF: work structure</text>
<rect x="20" y="98" width="186" height="46" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="118" style="font-weight:600;fill:var(--scta-ink)">scta-codices</text><text x="31" y="135" style="font-size:12px;fill:var(--scta-muted)">CDF: codices</text>
<rect x="20" y="152" width="186" height="46" rx="3" style="fill:#fff;stroke:var(--scta-rule)"/><text x="31" y="172" style="font-weight:600;fill:var(--scta-ink)">scta-people etc.</text><text x="31" y="189" style="font-size:12px;fill:var(--scta-muted)">people, articles, groups</text>
<rect x="20" y="206" width="186" height="56" rx="3" style="fill:#fff;stroke:var(--scta-rubric)"/><text x="31" y="226" style="font-weight:600;fill:var(--scta-ink)">scta-texts</text><text x="31" y="242" style="font-size:12px;fill:var(--scta-muted)">TEI transcriptions,</text><text x="31" y="256" style="font-size:12px;fill:var(--scta-muted)">one repository per text</text>
<rect x="268" y="80" width="172" height="100" rx="5" style="fill:var(--scta-ink)"/>
<text x="282" y="104" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:#e0a39c">NIGHTLY BUILD</text>
<text x="282" y="128" style="font-weight:600;fill:#fff">scta-rdf</text><text x="282" y="148" style="font-size:12px;fill:#cfd3d7">pull, build, load</text><text x="282" y="165" style="font-size:12px;fill:#cfd3d7">(only what changed)</text>
<rect x="484" y="80" width="168" height="100" rx="5" style="fill:var(--scta-charcoal)"/>
<text x="498" y="104" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:#e0a39c">THE GRAPH</text>
<text x="498" y="128" style="font-weight:600;fill:#fff">RDF triple store</text><text x="498" y="148" style="font-size:12px;fill:#cfd3d7">Jena TDB + Fuseki</text><text x="498" y="165" style="font-size:12px;fill:#cfd3d7">sparql.scta.info</text>
<rect x="696" y="8" width="178" height="178" rx="5" style="fill:#fff;stroke:var(--scta-rule)"/>
<text x="710" y="32" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">READ THE GRAPH</text>
<text x="710" y="58" style="fill:var(--scta-ink)">SPARQL</text><text x="710" y="82" style="fill:var(--scta-ink)">Resource API</text><text x="710" y="106" style="fill:var(--scta-ink)">Catalogue</text><text x="710" y="130" style="fill:var(--scta-ink)">IIIF, OAI-PMH</text><text x="710" y="154" style="fill:var(--scta-ink)">Viewers</text>
<rect x="696" y="206" width="178" height="66" rx="5" style="fill:#fff;stroke:var(--scta-rule)"/>
<text x="710" y="230" style="font-size:11.5px;letter-spacing:.14em;font-weight:600;fill:var(--scta-rubric)">READ THE TEI</text>
<text x="710" y="254" style="fill:var(--scta-ink)">Text, search</text>
<path d="M220 130 H264" style="stroke:var(--scta-muted);stroke-width:1.6;fill:none" marker-end="url(#arr)"/>
<path d="M440 130 H480" style="stroke:var(--scta-muted);stroke-width:1.6;fill:none" marker-end="url(#arr)"/>
<path d="M652 120 L692 100" style="stroke:var(--scta-muted);stroke-width:1.6;fill:none" marker-end="url(#arr)"/>
<path d="M206 236 H692" style="stroke:var(--scta-muted);stroke-width:1.6;stroke-dasharray:5 4;fill:none" marker-end="url(#arr)"/>
<text x="380" y="227" style="font-size:12px;fill:var(--scta-muted)">texts served from the TEI</text>
</g>
</svg>
<figcaption>Every box to the right of GitHub is derived, and can be rebuilt from the repositories.</figcaption>
</figure>

## The sources of truth

| Repository | Holds | Format |
| --- | --- | --- |
| **scta-projectfiles** | One file per work: its structure (books, distinctions, questions, ...), its parts' titles, its author, its manuscripts. The entry point of the build. | [EDF](../edf/) |
| **scta-texts** | One repository per text, one folder per item, with the TEI transcriptions (critical, diplomatic, translations) and a `transcriptions.xml` naming the file to use. The source of truth for the texts themselves. | [LombardPress Schema](../lombardpress/) |
| **scta-codices** | Manuscripts and printed editions: their surfaces (folios, pages) and which items they carry. | [CDF](../cdf/) |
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

## What reads the graph

Everything else reads the graph rather than the source files:

- the **SPARQL endpoint** ([sparql.scta.info](https://sparql.scta.info)), for anyone;
- the **resource API** and the **catalogue**: every resource's description at its own URI
  ([Using the data](../using-the-data/));
- **IIIF** manifests for the manuscripts, **OAI-PMH** for library aggregators;
- the **viewers**, for titles, structure and links.

The texts themselves are the exception: services that deliver or search the text read the TEI files
directly.

## What this means in practice

- **A change appears the next day.** A pull request merged into a text or a project file is in the graph
  after the following nightly build.
- **Fix data at its source.** A wrong title or a missing part is corrected in the EDF, a transcription
  error in the TEI ([Corrections and issues](../corrections/)), never in the graph or a service.
- **Anything downstream can be rebuilt.** The graph, the API caches and the catalogue hold nothing that
  isn't in the repositories.
