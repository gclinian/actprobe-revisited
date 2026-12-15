# Fonts used by the report

`NotoSerifCJKtc-Regular-subset.otf` is a subset of **Noto Serif CJK TC Regular**
(version 2.002, face 3 of `NotoSerifCJK-Regular.ttc` from the Noto CJK project,
https://github.com/notofonts/noto-cjk). It contains only the nine glyphs (plus the space) of the
authors' names (林冠辰 邱品諺 蔡承恩) and is loaded by relative file name in `main.tex`, so the
build does not depend on system fonts.

Licence: SIL Open Font License, Version 1.1 (full text in `OFL.txt`).
Copyright (c) 2017-2023 Adobe (http://www.adobe.com/). The font has no Reserved Font Name.

Made with fonttools:

    pyftsubset NotoSerifCJK-Regular.ttc --font-number=3 --text="林冠辰邱品諺蔡承恩 " \
      --name-IDs='*' --name-languages='*' --layout-features='*' \
      --output-file=NotoSerifCJKtc-Regular-subset.otf
