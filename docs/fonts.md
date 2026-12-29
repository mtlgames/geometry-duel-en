# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| tools/latin.txt | Original pixel art drawn for this project, version 1 | MIT, same as repo | yes | All 95 printable ASCII characters in the paired renderer | 5×7 plus two descender rows, six-pixel advance |
| fonts/RussoOne-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/russoone | SIL OFL 1.1 | yes | Phase banners and badges (GFX-08) | none; rendered to pixels, licence in fonts/licenses/ |
| fonts/LiberationSans-Bold.ttf | Liberation Fonts 2.1.5 | SIL OFL 1.1 | yes | Gallery legend (GFX-09), tutorial slides | none; rendered to pixels |
| fonts/LiberationSans-BoldItalic.ttf | Liberation Fonts 2.1.5 | SIL OFL 1.1 | yes | Tutorial slides (GFX-10, 11) | none; rendered to pixels |
| fonts/LiberationSansNarrow-Bold.ttf | Liberation Fonts 1.07.6 | GPLv2 with font exception | yes, as rendered pixels | Name-entry button legends (GFX-02..04) | none; rendered to pixels |
