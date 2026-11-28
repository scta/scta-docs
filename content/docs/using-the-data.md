---
title: "Using the data"
description: "Look up any resource by its URI, in HTML or RDF; query the graph; load manuscripts in a IIIF viewer."
---
## Every URI dereferences

Every SCTA resource is named by a URI of the form `http://scta.info/resource/{id}`, and that URI answers.
What you get depends on what you ask for:

- a **browser** gets the catalogue page for the resource;
- a **linked-data client** gets RDF, in the format its `Accept` header asks for.

```bash
curl -H 'Accept: text/turtle' https://scta.info/resource/lectio1
```

```bash
curl -H 'Accept: application/ld+json' https://scta.info/resource/lectio1
```

Each format also has a URL of its own, for clients that can't set headers:

```text
https://scta.info/api/resource/v1/resources/lectio1?format=jsonld   (or ttl, rdf, nt)
```

A description contains every statement about the resource, plus the titles of the resources it links
to, so a client can label links without further requests. The details, and the JSON-LD shape, are in
the [resource API](../resource-api/) documentation.

## Query the whole graph

The SPARQL endpoint at [sparql.scta.info](https://sparql.scta.info) holds the complete graph. For
example, the titles of the works in the commentaries on the *Sentences*:

```sparql
PREFIX sctap: <http://scta.info/property/>
PREFIX dc: <http://purl.org/dc/elements/1.1/>
SELECT ?expression ?title WHERE {
  <http://scta.info/resource/sententiae> sctap:hasExpression ?expression .
  ?expression dc:title ?title .
}
```

The classes and properties are documented in the [SCTA RDF schema](../rdf-classes/).

## Manuscript images (IIIF)

Manuscripts and their transcriptions are published as IIIF Presentation manifests, so any IIIF viewer
can show them. Start from the collection: `https://scta.info/iiif/scta/collection`, or the collection for
one text, such as `https://scta.info/iiif/lectio1/collection`.

## The texts themselves

The TEI transcriptions live in one GitHub repository per text, in the
[scta-texts](https://github.com/scta-texts) organization. They follow the
[LombardPress Schema](../lombardpress-critical/).
