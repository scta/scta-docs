---
title: "Privacy"
description: "What the SCTA keeps when you sign in to write notes and lists, who can see it, and how to delete it"
date: 2026-12-17
---
# Privacy

This page is about **SCTA annotations**: the service at `scta.info/api/annotation/v1` that keeps the notes, bookmarks and
lists you write while reading SCTA texts, in LombardPress viewers and other apps. Reading texts and data on scta.info
needs no account, and nothing on this page applies to it except "Web server logs" below.

The service is run by the SCTA, on servers at Loyola University Maryland.

## What we keep

When you sign in, we keep:

- **Who you are at the service you signed in with** (Google, ORCID or GitHub): its id for your account there, and your
  name as it gives it. You can change the name we show.
- **What you write:** your notes, bookmarks, tags and lists, with the passages they point to and when you wrote them.
- **Which apps you allowed** to use your notes, and the sign-in tokens they hold (stored only in a form that can't be
  turned back into a token).

We don't ask for or keep your email address, a password, your contacts, or anything else from your account at Google,
ORCID or GitHub. Google, for example, also sends a profile picture; we don't keep it.

## Signing in

You sign in with Google, ORCID or GitHub. That service learns that you signed in to the SCTA; we learn only what is listed
above. We don't use what Google, ORCID or GitHub tell us for anything but signing you in, and we don't pass it on to
anyone. Each of them gives you a separate account here: notes written after signing in with Google aren't in the account
you have through ORCID.

## Who can see your notes

- **You**, in any app you have allowed.
- **Apps you allow.** When an app asks to use your notes, a page on scta.info says which app it is and what it will be
  able to do, and nothing happens unless you agree. An app you allow can read your notes, and so could keep a copy of
  them: allow only apps you trust. Only the SCTA's own viewers can share a list or delete your account. You can sign an
  app out at any time.
- **Anyone with a link, for a list you share.** Sharing a list makes it, its notes and your name readable by anyone who
  has the link. Turning sharing off stops the link from working, but anyone who read the list may have kept a copy.
- **The people who run scta.info** can technically read the database. They look at it only to keep the service
  running, and to answer a request the law requires them to answer.

No one else. There is no advertising, tracking or analytics in the service, and we don't sell or give your notes or
account to anyone.

To show where your notes are in a text, the service asks the SCTA's own text API about the passages they point to. It
sends the ids of those passages, never what you wrote.

## Web server logs

Like every page on scta.info, requests to the service pass through the site's web server, which logs the address your
request came from, the page asked for and the time. These logs are used to keep the site running and to stop abuse, are
kept for a short time (they are overwritten as new requests come in), and aren't shared. The service's own log records
only what kind of request was made, not who made it or what it asked for.

## Cookies

The sign-in pages on scta.info set two cookies: one for the few minutes of signing in, and one that keeps you signed in
to scta.info for 30 days, so that allowing another app doesn't mean signing in again. They are used for nothing else.
Apps keep their own sign-in in their own way.

## Keeping and deleting

Your notes are kept until you delete them or your account.

- **Download** all your notes and lists at any time, as a file you can keep or bring to another account.
- **Delete** a note, a list, or your whole account from an SCTA viewer. Deleting your account removes your notes, lists
  and sign-ins at once and can't be undone.
- The service makes a copy of its database every night, in case something goes wrong, and keeps each copy 14 days. So
  something you delete is gone from the service at once, and from its copies within 14 days.

## Changes

If this page changes in a way that matters for what we keep or who can see it, the change will be noted here with its
date.

## Contact

Questions? Reach out to the SCTA at [scta.info](https://scta.info).
