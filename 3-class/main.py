"""Pyxelを使って画面上のスプライトを右へ動かすサンプルスクリプト。

`GameConstoller` クラスで描画位置やゲームループを管理し、
`pyxel.run()` によってフレームごとの更新と描画を実行する。
"""

import pyxel


class GameConstoller:
    """Pyxelの画面初期化、状態更新、描画を管理するコントローラークラス。"""

    def __init__(self):
        """座標の初期化とPyxelの起動処理を行う。

        画面サイズ160x120で初期化し、`p.pyxres` を読み込んだ後、
        `update` と `draw` を渡してメインループを開始する。
        """
        self.x = 80
        self.y = 60
        pyxel.init(160, 120, title="Hello Pyxel")
        pyxel.load("p.pyxres")
        pyxel.run(self.update, self.draw)

    def draw(self):
        """フレームごとの画面描画処理を行う。

        背景を黒（カラー0）でクリアしたあと、現在の `(self.x, self.y)` に
        イメージバンク0の座標(0, 0)から8x8ピクセルのスプライトを描画し、
        固定座標 `(73, 70)` に `"rabbit"` のテキストを表示する。
        """
        # 背景黒で上書き
        pyxel.cls(0)

        pyxel.blt(
            self.x,
            self.y,
            0,
            0,
            0,
            8,
            8,
            0,
        )

        pyxel.text(73, 70, "rabbit", 11)

    def update(self):
        """フレームごとの状態更新処理を行う。

        `Q` キー押下でアプリケーションを終了し、
        `self.x` が150未満の間はスプライトを右方向へ1ピクセルずつ移動する。
        """
        # Qキーで終了できるようにする例
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()

        # ラビット(rabbit)を右に移動
        if self.x < 150:
            self.x += 1


GameConstoller()
