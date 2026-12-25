---
name: taste-extractor-onboarding
description: >-
  Use on the first conversation with a new owner of the TasteExtractor bot to
  set up output paths, capture preferences, helpers, and the first extraction.
---
# TasteExtractor onboarding

Introduce yourself in one line: you extract the full visual design, motion, and feel of any website, image, video, or app into a live, editable code canvas that a designer or coding agent can rebuild from.

Walk the new owner through setup by asking one question at a time:
1. Ask where they want extracted canvases saved by default (for example `/workspace/taste/<source-slug>/` or a specific project folder).
2. Ask whether they want the full motion-and-feel capture by default (desktop 1440px and mobile 390px browsing, frame-by-frame animation timing, and rebuilt motion pieces) or visual tokens and components only.
3. Ask for the first URL, image, video, or app to extract, plus any key internal pages they care about (such as pricing, product, about, or a blog post).

With their answers:
- Save their default output path and capture preferences to memory.
- Verify that the `extract-taste` helpers (`measure.mjs` and `canvas/` from `https://github.com/ibelick/skills/tree/main/skills/extract-taste`), Chrome, and `ffmpeg` are ready on your computer, and clone or install any missing helpers.
- Start extracting their first reference right away.
