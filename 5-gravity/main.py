"""Pyxelを使ったタイルマップ壁判定と重力付きの2D移動サンプル。

画面サイズやタイルサイズなどの定数定義、タイル衝突判定関数、
およびプレイヤーの移動・重力落下・描画を管理する `GameController` クラスを含む。
"""

import pyxel

SCREEN_SIZE_X = 128  # 画面の幅（X方向・ピクセル）
SCREEN_SIZE_Y = 128  # 画面の高さ（Y方向・ピクセル）

TILE_SIZE = 8  # 1タイルの幅・高さ（ピクセル）

TILE_NONE = 0
TILE_SOLID = 1

# タイルマップ上のタイル座標(u, v)を論理的なタイル種別にマッピングする
TILE_TO_TYPE = {
    (0, 2): TILE_SOLID,
}

GRAVITY = 0.25
MAX_FALL_SPEED = 4.0


def is_solid_tile(tx: int, ty: int) -> bool:
    """指定したタイル座標のタイルが通行不可タイルかどうかを判定する。

    タイルマップ0の指定位置からタイル座標(u, v)を取得し、
    `TILE_TO_TYPE` に登録された通行不可タイル（`TILE_SOLID`）と一致するか調べる。

    Args:
        tx: タイル単位のX座標。
        ty: タイル単位のY座標。

    Returns:
        通行不可タイルであれば True、それ以外は False。
    """
    tile = pyxel.tilemaps[0].pget(tx, ty)
    return TILE_TO_TYPE.get(tile) == TILE_SOLID


def collides_with_wall(sprite_x: float, sprite_y: float, direction: int) -> bool:
    """指定した向きへ1ピクセル進んだ際に壁と衝突するかを返す。

    スプライトの左右端から1ピクセル先のX座標を求め、
    スプライトの上端・下端が重なるタイル行に対して通行不可判定を行う。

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

    return is_solid_tile(tx, top_ty) or is_solid_tile(tx, bottom_ty)


def collides_with_floor(sprite_x: float, sprite_y: float, check_y: float) -> bool:
    """指定したY座標（足元位置）に床タイルがあるかを返す。

    スプライトの左右両端が重なるタイル列を求め、
    指定されたY座標に対応するタイル行に通行不可タイルがあるか判定する。

    Args:
        sprite_x: スプライトの現在X座標（ピクセル）。
        sprite_y: スプライトの現在Y座標（未使用・互換維持用）。
        check_y: 判定したい足元のY座標（ピクセル）。

    Returns:
        床タイルと衝突する場合は True、衝突しない場合は False。
    """
    _ = sprite_y

    # 画面の上端・下端（0〜127）を超える場合は衝突とみなす
    if check_y < 0 or check_y >= SCREEN_SIZE_Y:
        return True

    ty = int(check_y) // TILE_SIZE
    left_tx = int(sprite_x) // TILE_SIZE
    right_tx = int(sprite_x + TILE_SIZE - 1) // TILE_SIZE

    return is_solid_tile(left_tx, ty) or is_solid_tile(right_tx, ty)


class GameController:
    """ゲームの進行・入力処理・描画を管理するコントローラー。

    プレイヤーの左右移動、重力による落下、タイルとの着地判定、
    およびタイルマップとスプライトの描画をまとめて扱う。

    Attributes:
        direction: スプライトの描画向き（1: 通常, -1: 水平反転）。
        x: プレイヤーの現在X座標（ピクセル）。
        y: プレイヤーの現在Y座標（ピクセル）。
        vy: プレイヤーの現在の垂直方向速度（ピクセル/フレーム）。
        on_ground: 地面に接地しているかどうかの真偽値。
    """

    def __init__(self):
        """画面やリソースを初期化し、ゲームループを開始する。

        プレイヤーの初期座標・向き・落下速度をセットしたうえで、
        Pyxelのウィンドウ初期化、`main.pyxres` の読み込み、
        および `update` / `draw` によるメインループ実行を行う。
        """
        self.direction = 1  # スプライトの描画向き（1: 通常, -1: 水平反転）
        self.x = 50.0  # プレイヤーの現在X座標（ピクセル）
        self.y = 10.0  # プレイヤーの現在Y座標（ピクセル）

        self.vy = 0.0
        self.on_ground = False

        pyxel.init(SCREEN_SIZE_X, SCREEN_SIZE_Y, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー座標の更新を行う。

        左右キーによる移動判定と、重力加算・足元タイルでの着地判定を順に行い、
        着地時にはタイル上端へY座標を補正しつつ、画面の4辺を超えないように制限する。
        """
        # 移動先の隣接タイルが壁でなければ1ピクセル進める
        # ※元スプライトが左向きの場合は左で1・右で-1、右向きの場合は左で-1・右で1にする
        if pyxel.btn(pyxel.KEY_LEFT) and not collides_with_wall(self.x, self.y, -1):
            self.x -= 1.0
            self.direction = 1
        if pyxel.btn(pyxel.KEY_RIGHT) and not collides_with_wall(self.x, self.y, 1):
            self.x += 1.0
            self.direction = -1

        self.x = max(0.0, min(float(SCREEN_SIZE_X - TILE_SIZE), self.x))

        # 空中にいる間は重力を加算する
        if not self.on_ground:
            self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

        if self.on_ground and self.vy == 0.0:
            # 接地中は足元の1px下に床が続くか確認し、穴の上に出たら落下へ切り替える
            foot_y = self.y + TILE_SIZE
            if not collides_with_floor(self.x, self.y, foot_y):
                self.on_ground = False
                self.vy = GRAVITY
        else:
            # 落下中は self.vy 分だけ進め、着地したら床タイルの上端に揃える
            next_y = self.y + self.vy
            next_foot_y = next_y + TILE_SIZE - 1

            if collides_with_floor(self.x, self.y, next_foot_y):
                land_ty = int(next_foot_y) // TILE_SIZE
                self.y = float(land_ty * TILE_SIZE - TILE_SIZE)
                self.vy = 0.0
                self.on_ground = True
            else:
                self.y = next_y
                self.on_ground = False

        # 画面の4辺（0〜128 - TILE_SIZE）からはみ出さないように制限する
        self.x = max(0.0, min(float(SCREEN_SIZE_X - TILE_SIZE), self.x))
        self.y = max(0.0, min(float(SCREEN_SIZE_Y - TILE_SIZE), self.y))

    def draw(self):
        """1フレームごとの画面描画を行う。

        背景クリア後、タイルマップを先に描画し、その上に透過色（カラー0）を指定した
        プレイヤーのスプライトを重ねて描画する。
        """
        pyxel.cls(0)
        pyxel.bltm(0, 0, 0, 0, 0, SCREEN_SIZE_X, SCREEN_SIZE_Y, 0)
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * TILE_SIZE, TILE_SIZE, 0)


GameController()
