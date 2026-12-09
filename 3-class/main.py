import pyxel

rabbit_x = 80
rabbit_y = 60

class GameConstoller():
    def draw(self):
    # 背景黒で上書き
    pyxel.cls(0)
    
    pyxel.blt(
        rabbit_x,
        rabbit_y,
        0,
        0,
        0,
        8,
        8,
        0,
    )
    pyxel.text(73, 70, "rabbit", 11)

def update():
    # update関数内でrabbit_xの値を更新したい
    global rabbit_x
    
    # Qキーで終了できるようにする例
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()

    # ラビット(rabbit)を右に移動
    if rabbit_x < 150:
        rabbit_x += 1

pyxel.init(160, 120, title="Hello Pyxel")
pyxel.load("p.pyxres")
pyxel.run(update, draw)
