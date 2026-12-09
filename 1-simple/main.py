"""Pyxelを使って画面にスプライトとラベルを表示するサンプルスクリプト。

160x120の画面を初期化し、`p.pyxres` を読み込んだうえで、
イメージバンク0の座標(0, 0)から8x8ピクセルの描画とテキスト表示を行い、`pyxel.show()` で表示する。
"""

import pyxel

pyxel.init(160, 120, title="Hello Pyxel")

pyxel.load("p.pyxres")
pyxel.blt(
    80,
    60,
    0,
    0,
    0,
    8,
    8,
    0,
)

pyxel.text(73, 70, "rabbit", 11)

pyxel.show()
