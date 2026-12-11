# LAPS Vanderbilt

**Learning, AI & Pathway Systems Lab · Vanderbilt University**

## Preview

### [Open the LAPS Vanderbilt HTML website](https://lapslab.github.io/)

[![Preview of the LAPS Vanderbilt website — click to open the live HTML](media/homepage-preview.webp)](https://lapslab.github.io/)

Click the image or the link above to explore Home, Research, People, News, and Contact.

[**Download the offline HTML**](https://github.com/lapslab/lapslab.github.io/raw/refs/heads/main/LAPS-Lab.html)

## Project files

This repository includes the finished website and its editable source files. GitHub Pages publishes the original `index.html` from the root of `main`. The original repository and its earlier commit history remain private.

A portable copy of the Learning, AI & Pathway Systems Lab website, prepared December 11, 2026. The People page includes Conrad Borchers, Xiaoshan Huang, Jasmine Zhang, Tonci Yason Rafael, Zuzanna Szul, and Harshita Ahuja.

```

The checked-in `docs/` directory is ready to serve as a static website. The links work when the site is mounted under a repository subdirectory. Deployment and custom domain configuration are separate from this repository.

## Edit the site

- **Page content.** The five files in `wordpress/pages/` contain editable WordPress block markup. Edit a member's profile in `people.html` and their homepage card in `home.html`.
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

## Media availability

All six member portraits are included locally. The homepage uses three Vanderbilt University campus photographs. The research illustrations and horizontal lab wordmark are also bundled locally. See [MEDIA.md](MEDIA.md) for credits.

Changes committed here do not automatically synchronize back to WordPress.
