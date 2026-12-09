"""Pyxelを使ったタイルマップ壁判定と重力付きの2D移動サンプル。"""

import pyxel

SCREEN_SIZE_X = 128  # 画面の幅（X方向・ピクセル）
SCREEN_SIZE_Y = 128  # 画面の高さ（Y方向・ピクセル）

TILE_SIZE = 8  # 1タイルの幅・高さ（ピクセル）

TILE_NONE = 0
TILE_WALL = 1

# タイルマップ上のタイル座標(u, v)を論理的なタイル種別にマッピングする
TILE_TO_TYPE = {
    (0, 2): TILE_WALL,
}

GRAVITY = 0.25
MAX_FALL_SPEED = 4.0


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


def collides_with_wall(sprite_x: int, sprite_y: int, direction: int) -> bool:
    """指定した向きへ1ピクセル進んだ際に壁と衝突するかを返す。

    Args:
        sprite_x: スプライトの現在X座標（ピクセル）。
        sprite_y: スプライトの現在Y座標（ピクセル）。
        direction: 移動方向（-1: 左, 1: 右）。

    Returns:
        壁と衝突する場合は True、衝突しない場合は False。
    """
    if direction < 0:
        check_x = int(sprite_x) - 1
    elif direction > 0:
        check_x = int(sprite_x + TILE_SIZE)
    else:
        return False

    # 画面の左端・右端（0〜127）を超える場合は衝突とみなす
    if check_x < 0 or check_x >= SCREEN_SIZE_X:
        return True

    tx = check_x // TILE_SIZE
    top_ty = int(sprite_y) // TILE_SIZE
    bottom_ty = int(sprite_y + TILE_SIZE - 1) // TILE_SIZE

    return is_wall(tx, top_ty) or is_wall(tx, bottom_ty)


def collides_with_floor(sprite_x: int, sprite_y: int, direction: int) -> bool:
    """指定した垂直方向へ1ピクセル進んだ際に床タイルと衝突するかを返す。

    スプライトの上端または下端の1ピクセル先にあるタイル行を求め、
    スプライトの左右両端が重なるタイルに床があるかを判定する。

    Args:
        sprite_x: スプライトの現在X座標（ピクセル）。
        sprite_y: スプライトの現在Y座標（ピクセル）。
        direction: 垂直方向の向き（-1: 上方向, 1: 下方向）。

    Returns:
        床タイルと衝突する場合は True、衝突しない場合は False。
    """
    if direction < 0:
        check_y = int(sprite_y) - 1
    elif direction > 0:
        check_y = int(sprite_y + TILE_SIZE)
    else:
        return False

    # 画面の上端・下端（0〜127）を超える場合は衝突とみなす
    if check_y < 0 or check_y >= SCREEN_SIZE_Y:
        return True

    ty = check_y // TILE_SIZE
    left_tx = int(sprite_x) // TILE_SIZE
    right_tx = int(sprite_x + TILE_SIZE - 1) // TILE_SIZE

    return is_wall(left_tx, ty) or is_wall(right_tx, ty)


class GameController:
    """ゲームの進行・入力処理・描画を管理するコントローラー。

    プレイヤーの左右移動、重力による落下、壁タイルとの着地判定をまとめて扱う。
    """

    def __init__(self):
        """画面やリソースを初期化し、ゲームループを開始する。

        プレイヤーの初期座標・向き・落下速度をセットしたうえで、
        Pyxelのウィンドウ初期化とメインループ実行を行う。
        """
        self.direction = 1  # スプライトの向き（1: 通常, -1: 水平反転）
        self.x = 50  # プレイヤーの現在X座標（ピクセル）
        self.y = 10  # プレイヤーの現在Y座標（ピクセル）

        # 重力の設置
        self.vy = 0.0
        self.on_ground = False

        pyxel.init(SCREEN_SIZE_X, SCREEN_SIZE_Y, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー座標の更新を行う。

        左右キーによる移動判定と、重力加算・足元タイルでの着地判定を順に行い、
        画面の上端・左端を超えないように座標を制限する。
        """

        # 移動先の隣接タイルが壁でなければ1ピクセル進める
        if pyxel.btn(pyxel.KEY_LEFT) and not collides_with_wall(self.x, self.y, -1):
            self.x -= 1
            self.direction = 1
        if pyxel.btn(pyxel.KEY_RIGHT) and not collides_with_wall(self.x, self.y, 1):
            self.x += 1
            self.direction = -1
        if pyxel.btn(pyxel.KEY_UP) and not collides_with_floor(self.x, self.y, -1):
            self.y -= 1
        if pyxel.btn(pyxel.KEY_DOWN) and not collides_with_floor(self.x, self.y, 1):
            self.y += 1

        # 画面の4辺（0〜128 - TILE_SIZE）からはみ出さないように制限する
        self.x = max(0, min(SCREEN_SIZE_X - TILE_SIZE, self.x))
        self.y = max(0, min(SCREEN_SIZE_Y - TILE_SIZE, self.y))
        
    def draw(self):
        """1フレームごとの画面描画を行う。

        背景をクリアしたあと、プレイヤーのスプライトとタイルマップを順番に描画する。
        """
        pyxel.cls(0)
        # 後に描画したものが手前に重なるため、タイルマップを先に描く構成にする場合は順序に注意する
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * 8, 8)
        pyxel.bltm(0, 0, 0, 0, 0, SCREEN_SIZE_X, SCREEN_SIZE_Y, 0)


GameController()
