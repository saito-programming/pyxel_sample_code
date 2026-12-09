"""Pyxelを使ったタイルマップ壁判定と重力・ジャンプ付きの2D移動サンプル。

MakeCode Arcadeの壁（通行不可タイル）の考え方にならい、
床や地形・天井タイルも壁として扱って左右移動、ジャンプ、
重力落下、天井での頭打ち、着地判定を行う。
"""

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

GRAVITY = 0.25  # 1フレームあたりの重力加速度
MAX_FALL_SPEED = 4.0  # 落下速度の上限（ピクセル/フレーム）
JUMP_SPEED = -4.2  # ジャンプ初速（上方向なのでマイナス）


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


def collides_with_wall(sprite_x: float, sprite_y: float, direction: int) -> bool:
    """指定した水平方向へ1ピクセル進んだ際に壁と衝突するかを返す。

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

    # 画面の左端・右端（0〜127）を超える場合は壁とみなす
    if check_x < 0 or check_x >= SCREEN_SIZE_X:
        return True

    tx = check_x // TILE_SIZE
    top_ty = int(sprite_y) // TILE_SIZE
    bottom_ty = int(sprite_y + TILE_SIZE - 1) // TILE_SIZE

    return is_wall(tx, top_ty) or is_wall(tx, bottom_ty)


def collides_with_floor(sprite_x: float, check_y: float) -> bool:
    """指定したY座標（足元または頭頂部）の水平ライン上に壁タイルがあるかを返す。

    床・地形・天井タイルも壁タイルとして扱い、スプライトの左右両端が
    重なるタイル列に壁タイルがあるかを判定する。

    Args:
        sprite_x: スプライトの現在X座標（ピクセル）。
        check_y: 判定したい垂直位置のY座標（ピクセル）。

    Returns:
        壁タイルと衝突する場合は True、衝突しない場合は False。
    """
    # 画面の上端・下端（0〜127）を超える場合は壁とみなす
    if check_y < 0 or check_y >= SCREEN_SIZE_Y:
        return True

    ty = int(check_y) // TILE_SIZE
    left_tx = int(sprite_x) // TILE_SIZE
    right_tx = int(sprite_x + TILE_SIZE - 1) // TILE_SIZE

    return is_wall(left_tx, ty) or is_wall(right_tx, ty)


class GameController:
    """ゲームの進行・入力処理・描画を管理するコントローラー。

    プレイヤーの左右移動、ジャンプ、重力による落下、
    天井での頭打ち、壁タイルとの着地判定をまとめて扱う。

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
        self.direction = 1  # スプライトの向き（1: 通常, -1: 水平反転）
        self.x = 50.0  # プレイヤーの現在X座標（ピクセル）
        self.y = 10.0  # プレイヤーの現在Y座標（ピクセル）

        # 垂直速度と接地状態の初期化
        self.vy = 0.0
        self.on_ground = False

        pyxel.init(SCREEN_SIZE_X, SCREEN_SIZE_Y, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー座標の更新を行う。

        左右キーによる壁判定付きの移動、上キーによるジャンプ開始、
        重力加算、上昇中の天井衝突（頭打ち）および落下中の着地判定を順に行い、
        画面の4辺を超えないように座標を制限する。
        """
        # 移動先の隣接タイルが壁でなければ1ピクセル進める
        if pyxel.btn(pyxel.KEY_LEFT) and not collides_with_wall(self.x, self.y, -1):
            self.x -= 1.0
            self.direction = 1
        if pyxel.btn(pyxel.KEY_RIGHT) and not collides_with_wall(self.x, self.y, 1):
            self.x += 1.0
            self.direction = -1

        # 接地中に上キーを押した瞬間にジャンプ初速を与える
        if self.on_ground and pyxel.btnp(pyxel.KEY_UP):
            self.vy = JUMP_SPEED
            self.on_ground = False

        # 空中にいる間は重力を加算し、最大落下速度で制限する
        if not self.on_ground:
            self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

        if self.on_ground and self.vy == 0.0:
            # 接地中はスプライト底面の1px下に壁が続くか確認し、段差・穴の上に出たら落下へ切り替える
            foot_y = self.y + TILE_SIZE
            if not collides_with_floor(self.x, foot_y):
                self.on_ground = False
                self.vy = GRAVITY
        else:
            # 垂直移動（上昇中・落下中）
            next_y = self.y + self.vy

            if self.vy < 0.0:
                # 上昇中は頭頂部（上端 next_y）で天井タイルとの衝突を判定する
                if collides_with_floor(self.x, next_y):
                    ceil_ty = int(next_y) // TILE_SIZE
                    self.y = float((ceil_ty + 1) * TILE_SIZE)
                    self.vy = 0.0
                else:
                    self.y = next_y
                self.on_ground = False
            else:
                # 落下中（または vy == 0.0）は足元（底面 next_foot_y）で着地判定を行う
                next_foot_y = next_y + TILE_SIZE - 1
                if collides_with_floor(self.x, next_foot_y):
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

        背景をクリアしたあと、タイルマップを先に描画し、その上にプレイヤーのスプライトを重ねる。
        """
        pyxel.cls(0)
        pyxel.bltm(0, 0, 0, 0, 0, SCREEN_SIZE_X, SCREEN_SIZE_Y, 0)
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * TILE_SIZE, TILE_SIZE, 0)


GameController()
