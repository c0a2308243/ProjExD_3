import os
import random
import sys
import time
import math # ビームの回転角度を計算するために使用する
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ

# ゲーム画面に生成する爆弾の個数
# この値を変更することで爆弾の個数を調整できる
NUM_OF_BOMBS = 5

# 作業ディレクトリを設定する
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        # こうかとんの初期画像を右向きに設定する
        self.img = __class__.imgs[(+5, 0)]

        # こうかとん画像のRectを取得する
        self.rct: pg.Rect = self.img.get_rect()

        # こうかとんの初期位置を設定する
        self.rct.center = xy

        # こうかとんが向いている方向を記録する
        # 初期状態では右向きに設定する
        self.dire = (+5, 0)

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
                # こうかとんが移動しているか確認する
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):

            # 移動方向に合わせてこうかとんの画像を変更する
            self.img = __class__.imgs[tuple(sum_mv)]

            # 現在向いている方向をタプルとして記録する
            self.dire = tuple(sum_mv)

        # こうかとんをゲーム画面に描画する
        screen.blit(self.img, self.rct)


# ビームクラス:
class Beam:
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird: "Bird"):
        # ビームの画像を読み込む
        self.img = pg.image.load("fig/beam.png")

        # こうかとんの向きを取得する
        # 向いている方向をビームの移動速度に設定する
        self.vx, self.vy = bird.dire

        # 移動方向からビームの回転角度を求める
        # 画面のY座標は下方向が正なので符号を反転する
        theta = math.atan2(-self.vy, self.vx)

        # ラジアンから度数に変換する
        angle = math.degrees(theta)

        # こうかとんの向きに合わせてビーム画像を回転する
        self.img = pg.transform.rotozoom(self.img, angle, 1.0)

        # 回転後のビーム画像のRectを取得する
        self.rct = self.img.get_rect()

        # こうかとんの向きに応じてビームの発射位置を設定する

        # こうかとんの横幅と横方向の速度から横座標を求める
        self.rct.centerx = bird.rct.centerx + \
            bird.rct.width * self.vx // 5

        # こうかとんの高さと縦方向の速度から縦座標を求める
        self.rct.centery = bird.rct.centery + \
            bird.rct.height * self.vy // 5

    def update(self, screen: pg.Surface):
        # ビームが画面内にあるか確認する
        if check_bound(self.rct) == (True, True):

            # 設定した速度でビームを移動させる
            self.rct.move_ip(self.vx, self.vy)

            # 移動後のビームを画面に描画する
            screen.blit(self.img, self.rct)   


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)

class Score:
    """
    撃ち落とした爆弾の数を表示するクラス
    """
    def __init__(self):
        # フォントと文字サイズを設定する
        self.fonto = pg.font.Font(None, 50)

        # スコアの文字色を青色に設定する
        self.color = (0, 0, 255)

        # スコアの初期値を0に設定する
        self.score = 0

        # スコアを表示する文字列Surfaceを生成する
        self.img = self.fonto.render(
            f"Score: {self.score}", 0, self.color
        )

        # 文字列のRectを取得する
        self.rct = self.img.get_rect()

        # スコアの表示位置を画面左下に設定する
        self.rct.center = (100, HEIGHT-50)

    def update(self, screen: pg.Surface):
        # 現在のスコアに合わせて文字列を更新する
        self.img = self.fonto.render(
            f"Score: {self.score}", 0, self.color
        )

        # 更新したスコアを画面に描画する
        screen.blit(self.img, self.rct)

class Explosion:
    """
    爆弾を撃ち落としたときの爆発エフェクトに関するクラス
    """
    def __init__(self, bomb: "Bomb", life: int):
        # 爆発画像を読み込む
        img = pg.image.load("fig/explosion.gif")

        # 元の画像と上下左右を反転した画像をリストに格納する
        self.imgs = [img, pg.transform.flip(img, True, True)]

        # 爆発画像のRectを取得する
        self.rct = img.get_rect()

        # 爆発画像の中心を爆弾の中心位置に合わせる
        self.rct.center = bomb.rct.center

        # 爆発エフェクトの表示時間を設定する
        self.life = life

    def update(self, screen: pg.Surface):
        # 爆発エフェクトの残り時間を1減らす
        self.life -= 1

        # 残り時間がある場合のみ爆発画像を表示する
        if self.life > 0:

            # 5フレームごとに画像を切り替える
            # 画像を交互に表示して爆発を演出する
            self.img = self.imgs[self.life // 5 % 2]

            # 爆発画像をゲーム画面に描画する
            screen.blit(self.img, self.rct)

class GameClear:
    """
    すべての爆弾を撃ち落としたときの
    ゲームクリア画面に関するクラス
    """
    def __init__(self):
        # ゲームクリア文字のフォントとサイズを設定する
        self.fonto = pg.font.Font(None, 80)

        # 最終スコア用のフォントを設定する
        self.score_font = pg.font.Font(None, 50)

        # ゲームクリア文字を緑色で生成する
        self.img = self.fonto.render(
            "Game Clear!!", True, (0, 255, 0)
        )

        # 文字のRectを取得する
        self.rct = self.img.get_rect()

        # ゲームクリア文字を画面中央に配置する
        self.rct.center = (WIDTH//2, HEIGHT//2)

    def update(self, screen: pg.Surface, score: int):
        # ゲームクリア文字を画面に描画する
        screen.blit(self.img, self.rct)

        # 最終スコアの文字を生成する
        txt = self.score_font.render(
            f"Final Score: {score}", True, (255, 255, 255)
        )

        # 最終スコアの表示位置を設定する
        rct = txt.get_rect()
        rct.center = (WIDTH//2, HEIGHT//2+70)

        # 最終スコアを画面に描画する
        screen.blit(txt, rct)


def main():
    # ゲームウィンドウのタイトルを設定する
    pg.display.set_caption("たたかえ！こうかとん")

    # ゲーム画面を作成する
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    # 背景画像を読み込む
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんを生成する
    bird = Bird((300, 200))

    # 複数の爆弾を格納するリストを生成する
    # NUM_OF_BOMBSで指定した個数だけ爆弾を生成する
    # 爆弾の色は赤色、半径は10に設定する
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]

    # 複数のビームを格納するためのリストを作成する
    # ゲーム開始時にはビームが存在しないため空のリストにする
    beams = []

    # 複数の爆発エフェクトを格納するリストを作成する
    # ゲーム開始時には爆発が発生していないため空にする
    explosions = []

    # Scoreクラスのインスタンスを生成する
    # ゲーム開始時のスコアは0点とする
    score = Score()

    # GameClearクラスのインスタンスを生成する
    # ゲームクリア時の文字や最終スコアの表示に使用する
    game_clear = GameClear()

    # ゲームの進行速度を管理する
    clock = pg.time.Clock()
    tmr = 0

    # ゲームのメインループ
    while True:
        # イベントを取得する
        for event in pg.event.get():
            # ウィンドウを閉じたら終了する
            if event.type == pg.QUIT:
                return

            # スペースキーが押されたか判定する
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:

                # 新しいビームのインスタンスを生成する
                # 生成したビームをリストの末尾に追加する
                beams.append(Beam(bird))

        # 背景画像を描画する
        screen.blit(bg_img, [0, 0])

        # ビームと爆弾の衝突判定
        # リスト内の爆弾を1個ずつ取り出す
        for i, bomb in enumerate(bombs):

            # 爆弾が存在しているか確認する
            if bomb is not None:

                # リスト内のビームを1個ずつ取り出す
                for j, beam in enumerate(beams):

                    # ビームの存在確認と爆弾との衝突判定を行う
                    if beam is not None and beam.rct.colliderect(bomb.rct):

                        # 衝突したビームを消滅させる
                        beams[j] = None

                        # 爆弾の位置に爆発エフェクトを生成する
                        # 生成したExplosionインスタンスをリストに追加する
                        # 爆発の表示時間は50フレームに設定する
                        explosions.append(Explosion(bomb, 50))

                        # 衝突した爆弾を消滅させる
                        bombs[i] = None

                        # スコアを1点加算する
                        score.score += 1

                        # こうかとんが喜ぶ画像に切り替える
                        bird.change_img(6, screen)

                        # ゲーム画面を更新する
                        pg.display.update()

                        # 喜ぶ画像を0.5秒間表示する
                        time.sleep(0.5)

                        # 同じ爆弾に対する衝突判定を終了する
                        break

        # リスト内の爆弾を1個ずつ取り出す
        for bomb in bombs:

            # 爆弾が消滅していないか確認する
            if bomb is not None:

                # こうかとんと爆弾の衝突を判定する
                if bird.rct.colliderect(bomb.rct):

                    # ゲームオーバー画像に切り替える
                    bird.change_img(8, screen)

                    # 文字のフォントとサイズを設定する
                    fonto = pg.font.Font(None, 80)

                    # 赤色のGame Over文字を生成する
                    txt = fonto.render("Game Over", True, (255, 0, 0))

                    # 画面の中央付近に文字を描画する
                    screen.blit(txt, [WIDTH//2-150, HEIGHT//2])

                    # ゲーム画面を更新する
                    pg.display.update()

                    # ゲームオーバー画面を1秒間表示する
                    time.sleep(1)

                    # ゲームを終了する
                    return

        # キーボードの押下状態を取得する
        key_lst = pg.key.get_pressed()

        # こうかとんの位置を更新する
        bird.update(key_lst, screen)

        # 消滅したビームをリストから取り除く
        beams = [beam for beam in beams if beam is not None]

        # 画面外に出たビームをリストから取り除く
        # 不要なビームがリストに残ることを防ぐ
        beams = [beam for beam in beams
                 if check_bound(beam.rct) == (True, True)]

        # リスト内のビームを1個ずつ取り出す
        for beam in beams:
            # ビームの位置を更新する
            # 移動後のビームを画面に描画する
            beam.update(screen)

        # 消滅した爆弾（None）をリストから取り除く
        # 存在している爆弾だけでリストを作り直す
        bombs = [bomb for bomb in bombs if bomb is not None]

                # リスト内の爆弾を1個ずつ取り出す
        for bomb in bombs:
            # 爆弾の位置を更新する
            # 移動後の爆弾を画面に描画する
            bomb.update(screen)

        # 表示時間が終了した爆発をリストから取り除く
        # 残り時間が0より大きい爆発だけを残す
        explosions = [exp for exp in explosions if exp.life > 0]

        # リスト内の爆発エフェクトを1個ずつ取り出す
        for exp in explosions:
            # 爆発の残り時間を更新する
            # 爆発画像を切り替えて画面に描画する
            exp.update(screen)

        # 現在のスコアを更新する
        # 画面左下にスコアを描画する
        score.update(screen)

        # すべての爆弾が消滅したか確認する
        # 爆弾のリストが空になったらゲームクリアとする
        if len(bombs) == 0:

            # ゲームクリア画面と最終スコアを表示する
            game_clear.update(screen, score.score)

            # ゲーム画面を更新する
            pg.display.update()

            # ゲームクリア画面を3秒間表示する
            time.sleep(3)

            # ゲームを終了する
            return

        # ゲーム画面を更新する
        pg.display.update()

        # 経過フレーム数を増やす
        tmr += 1

        # 1秒間に50フレームで動作させる
        clock.tick(50)
if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
