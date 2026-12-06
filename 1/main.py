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
