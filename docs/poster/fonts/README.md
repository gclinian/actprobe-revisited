# Fonts used by the poster

`NotoSansCJKtc-Regular-subset.otf` is a subset of **Noto Sans CJK TC Regular**
(version 2.004, face 3 of `NotoSansCJK-Regular.ttc` from the Noto CJK project,
https://github.com/notofonts/noto-cjk). It contains only the nine glyphs (plus the space) of the
authors' names on the poster (林冠辰 邱品諺 蔡承恩) and is loaded by relative file
name in `poster.tex`, so the build does not depend on system fonts.

Licence: SIL Open Font License, Version 1.1 (full text in `OFL.txt`).
Copyright (c) 2014-2021 Adobe (http://www.adobe.com/). The font has no Reserved Font Name.

Made with fonttools:

    pyftsubset NotoSansCJK-Regular.ttc --font-number=3 --text="林冠辰邱品諺蔡承恩 " \
      --name-IDs='*' --name-languages='*' --layout-features='*' \
      --output-file=NotoSansCJKtc-Regular-subset.otf

Note: `pdffonts` reports the embedded font as `NotoSansCJKjp-Regular`, because all faces of
the collection share one CFF table; the character map, and so the glyph forms, are those of
the Traditional Chinese (TC) face.
