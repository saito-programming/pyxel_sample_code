import pyxel

TILE_SIZE = 8  # 1タイルの幅・高さ（ピクセル）

TILE_NONE = 0
TILE_WALL = 1

# タイルマップ上のタイル座標(u, v)を論理的なタイル種別にマッピングする
TILE_TO_TYPE = {
    (0, 2): TILE_WALL,
}


def is_wall(tx: int, ty: int) -> bool:
    """指定したタイル座標のタイルが壁かどうかを判定する。

    Args:
        tx: タイル単位のX座標。
        ty: タイル単位のY座標。

    Returns:
        壁タイルであれば True、それ以外は False。
    """
    tile = pyxel.tilemaps[0].pget(tx, ty)
    if tile in TILE_TO_TYPE:
        if TILE_TO_TYPE[tile] == TILE_WALL:
            return True
    return False


def collides_with_wall(tx: int, ty: int) -> bool:
    """指定したタイル座標へ移動した際に壁と衝突するかを返す。

    Args:
        tx: 移動先のタイルX座標。
        ty: 移動先のタイルY座標。

    Returns:
        壁と衝突する場合は True、衝突しない場合は False。
    """
    return is_wall(tx, ty)


class GameController:
    """ゲームの進行・入力処理・描画を管理するコントローラー。"""

    def __init__(self):
        """画面やリソースを初期化し、ゲームループを開始する。"""
        self.direction = 1  # スプライトの向き（1: 通常, -1: 水平反転）
        self.x = 50  # プレイヤーの現在X座標（ピクセル）
        self.y = 37  # プレイヤーの現在Y座標（ピクセル）
        pyxel.init(128, 128, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー座標の更新を行う。"""
        # ピクセル座標から現在のタイル座標へ変換する
        tx = self.x // TILE_SIZE
        ty = self.y // TILE_SIZE

        # 移動先の隣接タイルが壁でなければ1ピクセル進める
        if pyxel.btn(pyxel.KEY_LEFT) and not collides_with_wall(tx - 1, ty):
            self.x -= 1
            self.direction = 1
        if pyxel.btn(pyxel.KEY_RIGHT) and not collides_with_wall(tx + 1, ty):
            self.x += 1
            self.direction = -1
        if pyxel.btn(pyxel.KEY_UP) and not collides_with_wall(tx, ty - 1):
            self.y -= 1
        if pyxel.btn(pyxel.KEY_DOWN) and not collides_with_wall(tx, ty + 1):
            self.y += 1

        # 画面の左端・上端より外に出ないよう下限を制限する
        self.x = max(0, self.x)
        self.y = max(0, self.y)

    def draw(self):
        """1フレームごとの画面描画を行う。"""
        pyxel.cls(0)
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * 8, 8)
        pyxel.bltm(0, 0, 0, 0, 0, 128, 128, 0)


GameController()
