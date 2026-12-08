---
title: "Frequently asked questions"
description: "What the SCTA is, how it relates to LombardPress, and how to use, correct, contribute to and support it."
---
<!-- Started in archived/scta-docs (FrequentlyAskedQuestions.mdx); carried over and completed 2026-11-27.
     Still to answer: "I don't understand the tools in the SCTA Reading Room. Where can I get a tour?" -->

## What is the SCTA?

The Scholastic Commentaries and Texts Archive has a threefold mission:

1. to maintain a set of domain-specific standards for publishing distributed textual data *as data*;
2. to connect this decentralized data by aggregating it and organizing it with detailed metadata;
3. to disseminate and publish the aggregated data through APIs that let many different presentation
   clients flourish.

See [How the SCTA works](../overview/) for the whole picture.

## What's the difference between the SCTA and LombardPress?

Because the SCTA aims to be a data publisher, it is important to keep data publication apart from
downstream presentation.

The SCTA is agnostic about who displays or presents its data. This separation lets any "presentation
publisher" take the data and present it in the way that seems best to them.

LombardPress is meant to be one such presentation publisher. Most tools and applications focused on
presentation (the [Reader](https://reader.lombardpress.org), the
[Reading Room](https://scta.lombardpress.org), LombardPress Print) belong to LombardPress, while work
focused on creating and disseminating data belongs to the SCTA.

This separation is not always easy to keep, and for historical reasons the names don't always follow it.
Most notably, the customized TEI schema that governs the markup of SCTA texts is called the
[LombardPress Schema](../lombardpress/) (version 1.0.0), because LombardPress and its schema existed before
the SCTA. The long-term plan is to keep that name for version 1.0.0 and move to a new, SCTA-associated name
(perhaps "SCTA Text Schema") from version 2.0.0 on.

## How can I use SCTA data in my own website or project?

Every resource has a permanent URI, `http://scta.info/resource/{id}`, which answers with RDF to
linked-data clients, so you can link to SCTA resources and fetch their descriptions directly. For more:

- the [resource API](../resource-api/) gives any resource as JSON-LD, Turtle, RDF/XML or N-Triples;
- the [corpus API](../corpus-api/) gives the text of any work or part of one, and searches all the texts;
- the SPARQL endpoint at [sparql.scta.info](https://sparql.scta.info) lets you query the whole graph;
- [IIIF](../iiif/) manifests let any IIIF viewer show the manuscripts with their transcriptions, line by
  line, and the [lines API](../lines-api/) gives where each line is on the page;
- the [MCP server](../mcp/) lets Claude and other AI assistants read, search and cite the texts;
- the [interpretation API](../interpretation-api/) gives short generated summaries, claims and concepts
  for parts of the texts, from a paragraph up to a whole work;
- the [citations API](../citations-api/) gives the quotations and references editors have marked in the
  texts, with what each cites down to the cited words: who quotes a passage, and what a work quotes;
- the TEI texts themselves are on GitHub, in [scta-texts](https://github.com/scta-texts);
- for computational work over many texts at once, the whole corpus and models trained on it are on
  [Hugging Face](https://huggingface.co/datasets/scta/scta-corpus), and the Python package
  [scta-scikit](../scta-scikit/) loads, searches and compares them.

[Using the data](../using-the-data/) has examples.

You don't have to start from scratch. [LombardPress Components](https://components.lombardpress.org)
are ready-made, modular web components (text views, citation tables, collation tables, manuscript
surfaces with their transcriptions, text comparisons, search, and
more) that already use these APIs. Browse and try them at components.lombardpress.org, and drop the
prebuilt pieces into your own site (the `lbp-components` package).

The repositories are licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); see the
[data management policy](/community/policy/data-management/).

## How can I make a minor edit to an existing transcription?

Every text is a repository in [scta-texts](https://github.com/scta-texts), so a correction is a small
change to its XML, proposed as a pull request on GitHub (you need a GitHub account). If the problem needs
discussion, or is hard to fix directly, open a GitHub issue on that repository instead.

[Corrections and issues](../corrections/) shows both, and
[Contributing with pull requests](../pull-requests/) explains how to keep a proposed change easy to
review: one change, one branch, usually one file.

Problems with how a viewer displays a text (rather than with the text itself) belong to that viewer,
for example the [LombardPress Web issues](https://github.com/lombardpress/lombardpress-webjs/issues).

## How do I start a new transcription?

- **Of a work already in the SCTA:** fork the work's repository in
  [scta-texts](https://github.com/scta-texts). Each folder is one item of the work (its name is the item's
  SCTA id). Add your TEI file to the item's folder, encoded according to the
  [LombardPress Schema](../lombardpress-critical/), and list it in the folder's `transcriptions.xml`. Then
  open a pull request.
- **Of a work not yet in the SCTA:** the work first needs an
  [Expression Description File](../edf/) describing its structure, and a repository for its texts. Ask the
  community to set these up with you ([Slack](https://scta-team.signup.team/)).

## How often does the data change?

Every night the SCTA rebuilds its graph from the repositories on GitHub, so a merged change appears in
the SPARQL endpoint, the catalogue and the APIs the next day. See
[From GitHub to the graph](../architecture/).

## How is the archive funded and supported for the long term?

The SCTA makes its data open instead of putting it behind a paywall, and asks those who rely on it to
help cover the costs of keeping it running:

- **Institutions** (libraries, museums) that use SCTA data can become
  [SCTA International Association members](/community/policy/membership/#association-member), at a rate
  adjusted to their size.
- **Projects and editors** that contribute texts can support the archive as
  [supporting contributors](/community/policy/membership/#contributor-group-member), much like an open
  access subvention, often funded by a grant.
- **Anyone** can [donate](/community/donate/).

The current members are listed on the [members page](/community/members/).
