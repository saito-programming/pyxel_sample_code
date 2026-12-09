"""Pyxelを使ったタイルマップ壁判定と重力付きの2D移動サンプル。"""

import pyxel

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

        pyxel.init(128, 128, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー座標の更新を行う。

        左右キーによる移動判定と、重力加算・足元タイルでの着地判定を順に行い、
        画面の上端・左端を超えないように座標を制限する。
        """

        # ピクセル座標から現在のタイル座標へ変換する
        tx = int(self.x) // TILE_SIZE
        ty = int(self.y) // TILE_SIZE

        # 移動先の隣接タイルが壁でなければ1ピクセル進める
        if pyxel.btn(pyxel.KEY_LEFT) and not collides_with_wall(tx - 1, ty):
            self.x -= 1
            self.direction = 1
        if pyxel.btn(pyxel.KEY_RIGHT) and not collides_with_wall(tx + 1, ty):
            self.x += 1
            self.direction = -1

        # 画面の左端・上端より外に出ないよう下限を制限し、最新のタイル座標を求める
        self.x = max(0, self.x)
        self.y = max(0, self.y)
        tx = int(self.x) // TILE_SIZE
        right_tx = int(self.x + TILE_SIZE - 1) // TILE_SIZE

        # 接地中は重力加速を止め、着地位置の微細な上下揺れを防ぐ
        if not self.on_ground:
            self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

        if self.vy != 0.0 or self.on_ground:
            if self.vy > 0:
                fall_speed = self.vy
            else:
                # 接地中でも足元（スプライト底面の1px下）に床が続くか確認する
                fall_speed = GRAVITY

            next_y = self.y + fall_speed

            if self.on_ground and self.vy == 0.0:
                # 接地中はスプライト底面の1px下にあるタイル行を見て、穴の上に出たら落下へ切り替える
                check_ty = int(self.y + TILE_SIZE) // TILE_SIZE
                if collides_with_wall(tx, check_ty) or collides_with_wall(
                    right_tx, check_ty
                ):
                    self.y = float(check_ty * TILE_SIZE - TILE_SIZE)
                    self.vy = 0.0
                    self.on_ground = True
                else:
                    self.y = next_y
                    self.on_ground = False
            else:
                # 落下中はスプライト底面（next_y + TILE_SIZE - 1）が入るタイル行を左右両端で確認する
                foot_ty = int(next_y + TILE_SIZE - 1) // TILE_SIZE
                if collides_with_wall(tx, foot_ty) or collides_with_wall(
                    right_tx, foot_ty
                ):
                    # 衝突タイルの上端に底面を揃え、地面から浮いたりめり込んだりしないようにする
                    self.y = float(foot_ty * TILE_SIZE - TILE_SIZE)
                    self.vy = 0.0
                    self.on_ground = True
                else:
                    self.y = next_y
                    self.on_ground = False

        # 重力移動後も画面の上端・左端を超えないように制限する
        self.x = max(0, self.x)
        self.y = max(0, self.y)

    def draw(self):
        """1フレームごとの画面描画を行う。

        背景をクリアしたあと、プレイヤーのスプライトとタイルマップを順番に描画する。
        """
        pyxel.cls(0)
        # 後に描画したものが手前に重なるため、タイルマップを先に描く構成にする場合は順序に注意する
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * 8, 8)
        pyxel.bltm(0, 0, 0, 0, 0, 128, 128, 0)


GameController()
