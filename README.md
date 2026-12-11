# LAPS Vanderbilt

**Learning, AI & Pathway Systems Lab · Vanderbilt University**

## Preview

### [Open the LAPS Vanderbilt HTML website](https://lapslab.github.io/)

[![Preview of the LAPS Vanderbilt website — click to open the live HTML](media/homepage-preview.webp)](https://lapslab.github.io/)

Click the image or the link above to explore Home, Research, People, News, and Contact.

[**Download the offline HTML**](https://github.com/lapslab/lapslab.github.io/raw/refs/heads/main/LAPS-Lab.html)

## Project files

This repository includes the website and its editable source files. GitHub Pages publishes the `docs/` folder of `main`, which `tools/build.py` generates. `index.html` and `LAPS-Lab.html` in the root are single-file copies kept for offline viewing; they are not updated by the build.

A portable copy of the Learning, AI & Pathway Systems Lab website, prepared December 11, 2026. The People page lists the members in `data/people.json`.

```

The checked-in `docs/` directory is ready to serve as a static website. The links work when the site is mounted under a repository subdirectory. Deployment and custom domain configuration are separate from this repository.

## Edit the site

- **Lab members.** Each member's profile and homepage card come from `data/people.json`: name, role, bio, research interests, links and photo (a file in `docs/assets/media/`). `portrait_style` adjusts how a photo is cropped. Members are shown in role order: Principal Investigator, postdoctoral scholars, PhD students, graduate research assistants, then undergraduate research assistants.
- **Page content.** The five files in `wordpress/pages/` contain editable WordPress block markup for everything else on the site.
- **Shared layout.** `tools/build.py` builds the HTML navigation, footer, accessibility panel and slideshow controls. The static version uses local CSS and JavaScript for the pinned navigation, rotating campus images, moving team cards, and reading settings.
- **Images.** `wordpress/media-map.json` maps the WordPress filenames to portable filenames in `docs/assets/media/`. The map preserves the source page markup. Credits are in [MEDIA.md](MEDIA.md).
- **Styles.** `docs/assets/wordpress-base.css` comes from the saved WordPress styles. `docs/assets/site.css` supplies the portable layout. The WordPress base styles and saved template parts predate the final live design. The static layout is an adaptation of that design.
- **WordPress reference.** `wordpress/earlier-template-parts/` and `wordpress/presets.json` preserve the earlier theme configuration. The current raw pages can be edited in the WordPress block editor. The original WordPress homepage uses a theme-specific carousel block.

After editing the block markup or shared template, rebuild and preview:

```sh
python3 -m pip install -r requirements.txt
python3 tools/build.py
python3 -m http.server 8000 --directory docs
```

## Member updates from the form

The workflow `.github/workflows/sync-bios.yml` reads the responses to the LAPS Lab Website Bio & Photo Submission form once a day (or when run from the Actions tab). When there are new responses, it updates `data/people.json`, downloads the portraits, rebuilds the site and opens a pull request named "Member bio updates from the form". Check spelling, add research interests for new members, then merge it to publish.

It needs:

- the repository variable `SHEET_CSV_URL`: the response sheet published as CSV (File → Share → Publish to web → Comma-separated values);
- the portrait photo folder shared as "Anyone with the link can view", so the photos can be downloaded.

If the organization does not allow workflows to open pull requests, the workflow opens an issue with a link to create the pull request instead. An organization owner can allow it under Organization settings → Actions → General → Workflow permissions.

`data/form-sync.json` records the newest response already applied.

## Media availability

All six member portraits are included locally. The homepage uses three Vanderbilt University campus photographs. The research illustrations and horizontal lab wordmark are also bundled locally. See [MEDIA.md](MEDIA.md) for credits.

Changes committed here do not automatically synchronize back to WordPress.
