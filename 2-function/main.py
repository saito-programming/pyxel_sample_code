import pyxel


def draw():
    """画面の描画処理を行う。

    イメージバンク0の座標(0, 0)から8x8ピクセルのスプライトを画面中央付近に描画し、
    その下にラベルテキストを表示する。
    """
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


def update():
    """フレームごとの更新処理を行う。

    `Q` キーが押された場合にアプリケーションを終了する。
    """
    # Qキーで終了できるようにする例
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()


pyxel.init(160, 120, title="Hello Pyxel")
# pyxel.loadはpyxel.initよりも必ず下で実行
pyxel.load("p.pyxres")
pyxel.run(update, draw)
