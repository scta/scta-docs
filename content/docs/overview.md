---
title: "How the SCTA works"
description: "Data apart from display: from shared schemas, through one linked-data graph, to many viewers."
---
## Data apart from display

The SCTA is a **data layer**. It describes texts, codices and transcriptions in structured,
schema-governed files and compiles them into one linked-data graph. Reading and display belong to
separate applications (the LombardPress viewers and others), and there can be as many of them as
research needs. Keeping the two apart means a viewer can change without touching the data, and the data
never depends on one viewer.

## How the data moves

1. **Schemas** define the formats. The [LombardPress Schema](../lombardpress-critical/) (a TEI
   customization) governs the transcriptions; the [EDF](../edf/), [CDF](../cdf/) and [TDF](../tdf/) schemas govern
   the descriptions of works, codices and transcriptions.
2. **Data repositories** hold files in those formats: one Expression Description File per work, one
   repository per text in [scta-texts](https://github.com/scta-texts) (TEI transcriptions, one folder per
   item), Codex Description Files for manuscripts and printed editions, and the prosopography.
3. **A nightly build** reads all of it into one RDF graph, following the
   [SCTA RDF schema](../rdf-classes/), and loads it into a SPARQL endpoint.
4. **Services** serve the graph and the texts: every resource's [description](../resource-api/) at its own
   URI, the texts themselves and search over them ([corpus API](../corpus-api/)), the manuscripts line by line
   ([lines API](../lines-api/), [IIIF](../iiif/)), [OAI-PMH](../oai/) for library aggregators, and an
   [MCP server](../mcp/) for AI assistants.
5. **Viewers** display it: the [LombardPress Reader](https://reader.lombardpress.org), the
   [SCTA Reading Room](https://scta.lombardpress.org), [Mirador](https://mirador.scta.info) for manuscript
   images. Every catalogue page links to the viewers that can show that resource.

## The main kinds of resource

| Kind | What it is | Example |
| --- | --- | --- |
| Work group | A collection of related works | `sententiae`, the commentaries on the *Sentences* |
| Expression | A work, or a part of one (a book, a question, a paragraph), independent of any copy | `plaoulcommentary`, `lectio1`, `l1-cpspfs` |
| Manifestation | An expression as it appears in one witness: a manuscript, a printed edition, or the critical text | `lectio1/reims`, `lectio1/critical` |
| Transcription | A transcription of a manifestation, in TEI | `lectio1/critical/transcription` |
| Codex, surface | A manuscript or printed edition, and its pages | `reims`, `reims/1r` |
| Person | An author, editor or other person | `peter-plaoul` |

Every resource has a permanent URI, `http://scta.info/resource/{id}`. See [Using the data](../using-the-data/).
