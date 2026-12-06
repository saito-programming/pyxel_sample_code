import pyxel

def draw():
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
    # Qキーで終了できるようにする例
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()

pyxel.init(160, 120, title="Hello Pyxel")
# pyxel.loadはpyxel.initよりも必ず下で実行
pyxel.load("p.pyxres")
pyxel.run(update, draw)
