from app.game.model.tiles import Tile
from mahjong.shanten import Shanten
from mahjong.hand_calculating.hand import HandCalculator
from mahjong.hand_calculating.hand_config import HandConfig
from mahjong.tile import TilesConverter
# # from engine.points import PointCalculator
# from engine.db import SessionLocal, points_table
from mahjong.constants import EAST
import collections
from app.game.model.game_state import GameState
from app.game.model.jongs import Jong
from app.game.model.players import Player
from app.game.model.discards import Discard
from app.game.model.melds import Meld
from app.game.model.tiles import Tile
from app.game.service.shanten_service import Shanten


class Judge:
    
    """
    プレイヤー手牌クラス（DB連携版）
    """
    def __init__(self, tile_id):
        # self.tile_id = tile_id
        # self.tiles = list[Tile]()      # Tileオブジェクトリスト
        # self.melds = list[Meld]()      # 鳴き情報
        # self.conceal = None  # 引いた牌（未実装）
        # self.discards = []   #捨て牌

        # # ===== 状態 =====
        # self.is_riichi = False
        # self.is_double_riichi = False
        # self.is_tsumo = False
        # self.is_parent = False

        # # ===== 牌情報 =====
        # self.dora_indicators = []   # ["3m", "p", ...]
        pass

    @staticmethod
    def remove_tile(player:Player, tile: Tile):
        """手牌から牌を削除"""
        if player.conceal is None:
            print("警告: 手牌が初期化されていません。")
            return
        else:
            if tile in player.conceal:
                player.conceal.remove(tile)
            else:
                print(f"警告: {tile.tile_id} は手牌に存在しません。")

    # def sort_tiles(self):
    #     """TileID順に手牌をソート"""
    #     self.tiles.sort(key=lambda t: t.TileID)

    # # =========================
    # # 表示
    # # =========================
    # def __str__(self):
    #     """手牌をマスタ画面風に文字列表示"""
    #     return " | ".join(str(tile) for tile in self.tiles)

    # =========================
    # mahjong 連携
    # =========================
    # 通常牌の変換
    @staticmethod
    def to_34_array(conceal: list[Tile]):
        """
        Tileリストを mahjong ライブラリ用 34配列に変換
        """
        tiles_34 = [0] * 34
        for tile in conceal:
            index = Tile.to_mahjong_index(tile)

            tiles_34[index] += 1
        return tiles_34
    
    # 赤牌の変換（通常牌とは別物として）
    def to_136_array(self) -> list[int]:
        """
        conceal 内の Tile オブジェクトを 136 配列に変換
        赤牌を正しく 0 に変換
        """
        tile_strs = []

        for t in self:
            tile_id = t.tile_id

            # 数牌のみ処理、字牌はそのまま
            if len(tile_id) == 2 and tile_id[1] in ["m","p","s"]:
                num, suit = tile_id[0], tile_id[1]

                # 赤牌なら 0 に置き換え
                if getattr(t, "Red", "0") == "1":
                    num = "0"

                tile_strs.append(f"{num}{suit}")
            else:
                # 字牌はそのまま
                tile_strs.append(tile_id)

        # 1行文字列にまとめて 136 配列に変換
        tiles_line = "".join(tile_strs)
        return TilesConverter.one_line_string_to_136_array(tiles_line, has_aka_dora=True)
    
    # =========================
    # 向聴数を計算
    # =========================
    # @staticmethod
    # def calculate_shanten(jong: Jong, conceal: list[Tile], melds: list[Meld]):
    #     return Shanten(jong=jong, conceal=conceal, melds=melds)
    
    # =========================
    # ドラ　裏ドラ判定
    # =========================

    def get_dora_indicators_136(self):
        tiles = []
        for tid in self.dora_indicators:
            tiles.append(Tile(self.tile_id, tid, "", "").to_mahjong_index() * 4)
        return tiles

    # =========================
    # 和了判定
    # =========================
    @staticmethod
    def is_win(jong: Jong, player: Player):
        """
        和了判定
        mahjong ライブラリの仕様に従い、
        shanten == -1 のときのみ和了とする
        """
        shanten = Shanten(jong=jong, conceal=player.conceal, melds=player.melds)
        return shanten == -1
    
    # =========================
    # 点数計算
    # =========================
    
    def calculate_conceal_value(self, win_tile: Tile):
        """
        和了前提の役・点数計算
        """
        if len(win_tile) != 14:
            return None

        tiles_136 = Judge.to_136_array(win_tile)
        for t in win_tile:
            win_tile_136 = Tile.to_mahjong_index(t) * 4

        # 親か子かを player_wind に反映
        player_wind = EAST if getattr(self, "is_parent", False) else None
        config = concealConfig(
            is_riichi=self.is_riichi,
            is_tsumo=self.is_tsumo,
            player_wind=player_wind
        )

        calc = concealCalculator()
        result = calc.estimate_conceal_value(
            tiles_136,
            win_tile_136,
            melds=self.melds,
            dora_indicators=Judge.get_dora_indicators_136(self),
            config=config
        )
        return result

    # =========================
    # 鳴き判定と実行
    # =========================

    @staticmethod
    def can_pon(player:Player, tile: Tile) -> bool:
        """ポンできるか判定"""
        count = sum(1 for t in player.conceal if t.tile_id == tile.tile_id)
        # print(f"tile:{tile.tile_id},pon-count:{count}")
        return count >= 2

    @staticmethod
    def pon(player:Player, from_player_id:int, discard: Discard):
        """ポンする"""
        if Judge.can_pon(player=player, tile=discard.tile):
            # 1. 手牌からポンに使う2枚を取り出す
            discard.is_meld = True      # 捨て牌に鳴きフラグ
            pon_tiles = list[Tile]()
            pon_tiles.append(discard.tile)  # まず相手の捨て牌を入れる
            removed_count = 0
            
            # 手牌をコピーしてループ（削除中のエラーを防ぐ）
            for t in list(player.conceal):
                if t.tile_id == discard.tile.tile_id and removed_count < 2:
                    pon_tiles.append(t)  # 鳴きメンツに加える
                    Judge.remove_tile(player,t)  # 自分の手牌から削除
                    removed_count += 1
            
            # 2. 副露（フーロ）リストに追加（実際に使った3枚を格納）
            meld = Meld()
            meld.meld_type = "pon"
            meld.meld_branch = "pon"
            meld.tiles = pon_tiles
            meld.from_player_id = from_player_id
            meld.meld_tile_id = discard.tile.tile_id
            player.melds.append(meld)

    @staticmethod
    def can_chi(player:Player, use_tiles: list[Tile], tile: Tile) -> list[list[str]]:
        """
        チーできる形を返す。
        返り値: チーできる順子候補リストのリスト
        """
        if not tile.shuntsu:
            return []  # 字牌はチー不可

        num = tile.value
        suit = tile.color
        candidates = list[list[str]]()

        for offset in [-2, -1, 0]:
            buflist = list(filter(lambda t:t.color == suit and t.value == num+offset+0, use_tiles))
            tile1 = None
            if len(buflist) > 0:
                tile1 = buflist[0]
            buflist = list(filter(lambda t:t.color == suit and t.value == num+offset+1, use_tiles))
            tile2 = None
            if len(buflist) > 0:
                tile2 = buflist[0]
            buflist = list(filter(lambda t:t.color == suit and t.value == num+offset+2, use_tiles))
            tile3 = None
            if len(buflist) > 0:
                tile3 = buflist[0]
            # print(f"tile1={tile1},tile2={tile2},tile3={tile3}")
            if tile1 is None or tile2 is None or tile3 is None:
                continue
            # tile以外の2枚が手牌にあるか
            seq = [tile1.tile_id, tile2.tile_id, tile3.tile_id]
            if all(
                any(
                    t.tile_id == tid for t in player.conceal)
                    for tid in seq if tid != tile.tile_id):
                candidates.append(seq)
            print(f"chi-count:{len(candidates)}")
        return candidates

    @staticmethod
    def chi(player: Player, selected_seq: list[str], from_player_id: int, discard: Discard):
        """
        selected_seq: ['2m', '3m', '4m'] のような文字列リスト
        tile: 相手が捨てた Tile オブジェクト
        """
        # 1. 鳴き面子として格納するためのTileオブジェクトリストを作成
        discard.is_meld = True
        # まず、相手の捨て牌をリストの最初に入れる
        meld_tiles = list[Tile]()
        meld_tiles.append(discard.tile)
        
        # 2. selected_seq の各文字列に対してループ
        for tid in selected_seq:
            # 捨て牌と同じIDの場合は、既にmeld_tilesに入っているのでスキップ
            if tid == discard.tile.tile_id:
                continue
                
            # 手牌 (player.conceal) の中から、IDが一致するTileオブジェクトを探す
            target_tile = None
            for h_tile in player.conceal:
                if h_tile.tile_id == tid:
                    target_tile = h_tile
                    break
            
            # もし手牌に一致する牌が見つかったら、手牌から削除して副露リストに加える
            if target_tile:
                meld_tiles.append(target_tile)
                Judge.remove_tile(player,target_tile)

        # 3. 副露（フーロ）リストに追加
        # "tiles" には、見つかったTileオブジェクト3枚のリストを格納
        meld = Meld()
        meld.meld_type = "chi"
        meld.meld_branch = "chi"
        meld.tiles = meld_tiles
        meld.from_player_id = from_player_id
        meld.meld_tile_id = discard.tile.tile_id
        player.melds.append(meld)

    @staticmethod
    def can_kan(player:Player, tile: Tile) -> bool:
        """明槓できるか判定"""
        count = sum(1 for t in player.conceal if t.tile_id == tile.tile_id)
        # print(f"tile:{tile.tile_id},kan-count:{count}")
        #countが３の時にTrueを返す#
        return count == 3
    
    @staticmethod
    def kan(player:Player, from_player_id:int, discard: Discard):
        """明槓する"""
        if Judge.can_kan(player, discard.tile):
            discard.is_meld = True
            tiles = list[Tile]()
            tiles.append(discard.tile)
            removed = 0
            for t in list(player.conceal):
                if t.tile_id == discard.tile.tile_id and removed < 3:
                    tiles.append(t)
                    Judge.remove_tile(player, t)
                    removed += 1

            meld = Meld()
            meld.meld_type = "kan"
            meld.meld_branch = "minkan"
            meld.tiles = tiles
            meld.from_player_id = from_player_id
            meld.meld_tile_id = discard.tile.tile_id
            player.melds.append(meld)
    
    @staticmethod
    def can_kakan(player:Player):
        """加槓できるか判定"""
        for meld in player.melds:
            if meld.meld_type == "pon" and meld.tiles[0] == player.conceal[-1].tile_id:
                return True

    @staticmethod
    def kakan(player:Player):
        """加槓する"""
        if Judge.can_kakan(player):
            # ツモした牌を取得
            tumo_tile = player.conceal[-1]
            for meld in player.melds:
                if meld.meld_type == "pon" and meld.tiles[0] == tumo_tile.tile_id:
                    meld.meld_type = "kan"
                    meld.meld_branch = "kakan"
                    meld.tiles.append(tumo_tile)
                    Judge.remove_tile(player, tumo_tile)
                    return

    @staticmethod
    def can_ankan(player:Player):
        """暗カン出来るか判定"""
        counter = collections.Counter(list(map(lambda tile:tile.tile_id,player.conceal)))
        kanlist = list(filter(lambda cnt:cnt==4,counter.values()))
        return len(kanlist) > 0
    
    @staticmethod
    def ankan(player:Player):
        """暗カンする"""
        if Judge.can_ankan(player):
            counter = collections.Counter(list(map(lambda tile:tile.tile_id,player.conceal)))
            ankanlist = [i[0] for i in counter.items() if i[1] == 4]
            for tile_id in ankanlist:
                tiles = list[Tile]()
                removed = 0
                for t in list(player.conceal):
                    if t.tile_id == tile_id and removed < 4:
                        tiles.append(t)
                        Judge.remove_tile(player, t)
                        removed += 1
                meld = Meld()
                meld.meld_type = "kan"
                meld.meld_branch = "ankan"
                meld.tiles = tiles
                meld.from_player_id = player.id
                meld.meld_tile_id = tile_id
                player.melds.append(meld)

    @staticmethod
    def kan_draw(game_state: GameState, player: Player):
        if len(game_state.wall.wang_tile.rinshan_tile.states) == 4:
            # 嶺上牌が４枚の時、ツモる
            discard_rinshan_tile = game_state.wall.wang_tile.rinshan_tile.states[-1].tile
            # ツモった嶺上牌をプレイヤーの手牌に加える
            player.conceal.append(discard_rinshan_tile)
            print(discard_rinshan_tile)
            player.draw_tile = discard_rinshan_tile

        elif len(game_state.wall.wang_tile.rinshan_tile.states) == 3:
            # 嶺上牌が3枚の時、ツモる
            discard_rinshan_tile = game_state.wall.wang_tile.rinshan_tile.states[-1].tile
            # ツモった嶺上牌をプレイヤーの手牌に加える
            player.conceal.append(discard_rinshan_tile)
            print(discard_rinshan_tile)
            player.draw_tile = discard_rinshan_tile

        elif len(game_state.wall.wang_tile.rinshan_tile.states) == 2:
            # 嶺上牌が2枚の時、ツモる
            discard_rinshan_tile = game_state.wall.wang_tile.rinshan_tile.states[-1].tile
            # ツモった嶺上牌をプレイヤーの手牌に加える
            player.conceal.append(discard_rinshan_tile)
            print(discard_rinshan_tile)
            player.draw_tile = discard_rinshan_tile

        elif len(game_state.wall.wang_tile.rinshan_tile.states) == 1:
            # 嶺上牌が1枚の時、ツモる
            discard_rinshan_tile = game_state.wall.wang_tile.rinshan_tile.states[-1].tile
            # ツモった嶺上牌をプレイヤーの手牌に加える
            player.conceal.append(discard_rinshan_tile)
            print(discard_rinshan_tile)
            player.draw_tile = discard_rinshan_tile

    @staticmethod
    def ron(player:Player ,from_player_id:int, discard: Discard):
        """ロンする"""
        discard.is_meld = True
        # Judge.remove_tile(self,discard.tile)
        meld_tiles = [discard.tile]
     
        #  副露（フーロ）リストに追加
        # "tiles" には、見つかったTileオブジェクトを格納
        meld = Meld()
        meld.meld_type = "ron"
        meld.meld_branch = "ron"
        meld.tiles = meld_tiles
        meld.from_player_id = from_player_id
        meld.meld_tile_id = discard.tile.tile_id
        player.melds.append(meld)

    
    # リーチ判定
    @staticmethod
    def can_riichi(jong: Jong, player:Player) -> bool:
        if player.is_riichi:
            return False

        # 門前チェック
        if any(m.meld_branch in ("chi", "pon", "kakan", "minkan") for m in player.melds):
            return False

        shanten = Shanten(jong=jong, conceal=player.conceal, melds=player.melds)
        return shanten == 0
    # リーチ状態に遷移
    @staticmethod
    def riichi(jong: Jong, player: Player):
        if not Judge.can_riichi(jong=jong, player=player):
            return False
        player.is_riichi = True
        return True



   