"""Pyxelを使ったタイルマップ壁判定と重力・ジャンプ・移動リフト付きの2D移動サンプル。

MakeCode Arcadeの壁（通行不可タイル）の考え方にならい、
床や地形・天井タイルも壁として扱って左右移動、ジャンプ、
重力落下、天井での頭打ち、床タイルおよび移動リフトへの着地・追従移動を行う。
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

LIFT_WIDTH = TILE_SIZE * 2  # リフトの幅（16ピクセル）
LIFT_HEIGHT = TILE_SIZE * 3 / 8  # リフトの高さ（3ピクセル）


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


def collides_with_lift(
    sprite_x: float,
    prev_foot_y: float,
    next_foot_y: float,
    lift_x: float,
    lift_y: float,
) -> bool:
    """移動前後の足元Y座標がリフトの上面を通過・接触したかを判定する。

    高速落下時にも薄いリフトをすり抜けないよう、移動前後の足元Y座標の軌跡が
    リフトの上面をまたいだかどうかで接地・着地を判定する。

    Args:
        sprite_x: スプライトの現在X座標（ピクセル）。
        prev_foot_y: 移動前の足元Y座標（ピクセル）。
        next_foot_y: 移動後の足元Y座標（ピクセル）。
        lift_x: リフトの現在X座標（ピクセル）。
        lift_y: リフトの現在Y座標（ピクセル）。

    Returns:
        リフトの上面に着地・接地している場合は True、それ以外は False。
    """
    # 横方向の重なり判定
    is_x_overlapping = sprite_x < lift_x + LIFT_WIDTH and sprite_x + TILE_SIZE > lift_x
    if not is_x_overlapping:
        return False

    # 移動前はリフトの上面より上（1pxの誤差許容）にあり、
    # 移動後にリフトの上面以下へ到達したかを判定する
    was_above = prev_foot_y <= lift_y + 1
    crossed_top = lift_y <= next_foot_y

    return was_above and crossed_top


class GameController:
    """ゲームの進行・入力処理・描画を管理するコントローラー。

    プレイヤーの左右移動、ジャンプ、重力による落下、天井での頭打ち、
    壁タイルおよび移動リフトへの着地・追従移動をまとめて扱う。

    Attributes:
        direction: スプライトの描画向き（1: 通常, -1: 水平反転）。
        x: プレイヤーの現在X座標（ピクセル）。
        y: プレイヤーの現在Y座標（ピクセル）。
        lift_x: 移動リフトの現在X座標（ピクセル）。
        lift_y: 移動リフトの現在Y座標（ピクセル）。
        lift_direction: リフトの水平移動方向（1: 右, -1: 左）。
        vy: プレイヤーの現在の垂直方向速度（ピクセル/フレーム）。
        on_ground: 地面またはリフトに接地しているかどうかの真偽値。
        on_lift: 移動リフトの上に乗っているかどうかの真偽値。
    """

    def __init__(self):
        """画面やリソースを初期化し、ゲームループを開始する。

        プレイヤーおよびリフトの初期座標・向き・速度・接地状態をセットしたうえで、
        Pyxelのウィンドウ初期化、`main.pyxres` の読み込み、
        および `update` / `draw` によるメインループ実行を行う。
        """
        self.direction = 1  # スプライトの向き（1: 通常, -1: 水平反転）
        self.x = 50.0  # プレイヤーの現在X座標（ピクセル）
        self.y = 10.0  # プレイヤーの現在Y座標（ピクセル）

        self.lift_x = 60  # リフトの現在X座標（ピクセル）
        self.lift_y = 90  # リフトの現在Y座標（ピクセル）
        self.lift_direction = 1  # リフトの移動方向（1: 右, -1: 左）

        # 垂直速度と接地状態の初期化
        self.vy = 0.0
        self.on_ground = False
        self.on_lift = False

        pyxel.init(SCREEN_SIZE_X, SCREEN_SIZE_Y, title="Hello Pyxel")
        pyxel.load("main.pyxres")
        pyxel.run(self.update, self.draw)

    def update(self):
        """1フレームごとの入力受付とプレイヤー・リフト座標の更新を行う。

        左右キーによる壁判定付きの移動、上キーによるジャンプ開始、
        重力加算、上昇中の天井衝突（頭打ち）、床タイルおよびリフトへの着地・離脱判定、
        リフトの往復移動と搭乗中のプレイヤー追従移動を順に行い、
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
            self.on_lift = False

        # 空中にいる間は重力を加算し、最大落下速度で制限する
        if not self.on_ground:
            self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

        if self.on_ground and self.vy == 0.0:
            # 接地中はスプライト底面の1px下にリフトまたは壁が続くか確認し、外れたら落下へ切り替える
            foot_y = self.y + TILE_SIZE
            if self.on_lift:
                if not collides_with_lift(
                    self.x, foot_y, foot_y, self.lift_x, self.lift_y
                ):
                    self.on_ground = False
                    self.on_lift = False
                    self.vy = GRAVITY
            elif not collides_with_floor(self.x, foot_y):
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
                prev_foot_y = self.y + TILE_SIZE
                # 落下中（または vy == 0.0）は足元（底面 next_foot_y）で着地判定を行う
                next_foot_y = next_y + TILE_SIZE - 1
                if collides_with_lift(
                    self.x, prev_foot_y, next_foot_y, self.lift_x, self.lift_y
                ):
                    # リフトの上面（lift_y）にピタッと足を合わせる
                    self.y = float(self.lift_y - TILE_SIZE)
                    self.vy = 0.0
                    self.on_ground = True
                    self.on_lift = True
                elif collides_with_floor(self.x, next_foot_y):
                    land_ty = int(next_foot_y) // TILE_SIZE
                    self.y = float(land_ty * TILE_SIZE - TILE_SIZE)
                    self.vy = 0.0
                    self.on_ground = True
                    self.on_lift = False
                else:
                    self.y = next_y
                    self.on_ground = False
                    self.on_lift = False

        # リフトの移動と搭乗中プレイヤーの追従
        self.lift_x += self.lift_direction
        if self.lift_x > SCREEN_SIZE_X - 30 or self.lift_x < 10:
            self.lift_direction *= -1

        if self.on_lift:
            self.x += self.lift_direction

        # 画面の4辺（0〜128 - TILE_SIZE）からはみ出さないように制限する
        self.x = max(0.0, min(float(SCREEN_SIZE_X - TILE_SIZE), self.x))
        self.y = max(0.0, min(float(SCREEN_SIZE_Y - TILE_SIZE), self.y))

    def draw(self):
        """1フレームごとの画面描画を行う。

        背景をクリアしたあと、タイルマップを先に描画し、
        その上にプレイヤーのスプライトと移動リフトを重ねて描画する。
        """
        pyxel.cls(0)
        pyxel.bltm(0, 0, 0, 0, 0, SCREEN_SIZE_X, SCREEN_SIZE_Y, 0)
        pyxel.blt(self.x, self.y, 0, 16, 0, self.direction * TILE_SIZE, TILE_SIZE, 0)

        # リフト
        pyxel.blt(self.lift_x, self.lift_y, 0, 16, 16, LIFT_WIDTH, LIFT_HEIGHT, 0)


GameController()
