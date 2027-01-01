# Design: online profile for Dr Adrija Roy

Status: draft, waiting for approval. Size: a small project.
Note: this repository is public once pushed. Put no private data in any file here.

## Intent
An academic home at https://dradrijaroy.github.io. People who may want to work with
Dr Roy see research and papers first. It also shows degrees and offers a CV download.

## Goals
- Pages: Home, Research, Publications, Teaching, CV.
- Home: name, current post (Assistant Professor, Digital Health, PHFI Institute of Public
  Health Sciences, Hyderabad, from Nov 2026), photo, short bio, research interests,
  links (ORCID 0000-0002-2351-6259, Google Scholar, ResearchGate).
- Research: PhD topic, HPSR India Fellowship project, other projects with role and status.
- Publications: full list by year with DOI links.
- Teaching: UG and PG subjects, curriculum work, student mentorship, workshops.
- CV page: degrees, posts, training, distinctions, memberships (names only), skills,
  languages, and a button to download a PDF of the same content.

## Non-goals
Blog, contact form, analytics, custom domain, Hindi or other language versions.

## Anti-goals (any one of these is a failure)
- Any of these online: phone, street address, date of birth, age, gender, nationality,
  signature, referees, membership numbers, Aadhaar, certificates, marksheets, marks.
- The original CV or documents PDF copied into the repository.
- A fact or paper that is not in the CV or a checked public record.

## Constraints
- Only email shown: adrija.r@phfiiphs.ac.in.
- Source of facts: the CV dated 27 Nov 2026 (file CV_Adrija_Roy_Nov2026 (1).pdf in the Downloads folder; not copied here).
- Profile links:
  https://scholar.google.com/citations?user=gZdYGaYAAAAJ&hl=en
  https://www.researchgate.net/profile/Adrija_Roy4
  http://orcid.org/0000-0002-2351-6259
- Hosting: GitHub Pages, repository dradrijaroy/dradrijaroy.github.io (empty today).
- Works on a phone. Readable without JavaScript. Images have alt text.

## Approaches
1. Quarto website (chosen). Plain text files; site and CV PDF (Typst) from one source;
   easy to update. Plain look.
2. Hugo with an academic theme. Richer look; more setup and harder updates.

## Decided how
- Quarto website, stock theme with a very small stylesheet. No custom display fonts.
- CV content written once and used by both the CV page and the PDF.
- Publications come from the ORCID public record, checked against Crossref or PubMed,
  saved as a data file in the repository. The build does not call outside services.
  Adrija checks the list before it goes live.
- Builder's call by the drafter: merge ORCID and CV papers and remove repeats. List published
  journal papers, chapters and conference items, grouped by type; DOI is optional.
  Leave out preprints and unpublished work.
- Photo: cropped from the CV, unless a better one is given.
- Nothing is pushed until the site has been previewed and approved.

## Open before going live
- Adrija agrees to the content and the photo.
- The person pushing has write access to the repository.
- Fellowship (2023-2026) status: still ongoing or completed.

## Left to the builder
File layout, colours, page wording (from CV facts only), deploy method.
