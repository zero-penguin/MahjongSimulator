from fastapi import FastAPI, Request, status, BackgroundTasks,WebSocket
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.exceptions import RequestValidationError
import asyncio
from collections import defaultdict

from app.game.model.jongs import Jong
from app.game.model.room import RoomState, RequestMeet
from app.game.model.discards import Discard
from app.game.model.game_state import GameState
from app.game.service.round_service import start_round
from app.game.service.turn_service import turn_progress
import pdb

import json
from pydantic import BaseModel

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# グローバル変数としてRoomStateのインスタンス管理
room_states = dict[str, RoomState]()

# -----------------------------
# WebSocket接続管理
# -----------------------------
waiting_connections: dict[str, dict[str, WebSocket]] = defaultdict(dict)

# リクエスト(APIが受け取るjsonの型)
class RequestBody(BaseModel):
    room_id: str
    display_player: str = ""
    is_spectating: str = ""

class RequestMeld(BaseModel):
    room_id: str
    player_id: str
    meld_type: str
    is_spectating: str = ""

class RequestDiscard(BaseModel):
    room_id: str
    player_id: str
    tile_index: int
    is_riichi: bool = False
    is_spectating: str = ""

# レスポンス(クライアントに返却するjsonの型)
class ResponseTile(BaseModel):
    tile_id:str

class ResponseDiscard(BaseModel):
    tile: ResponseTile
    is_meld: bool = False
    is_riichi: bool = False

class ResponsePlayer(BaseModel):
    conceal:list[str]
    discards:list[ResponseDiscard]

class ResponseGameState(BaseModel):
    players: list[ResponsePlayer]
    is_spectating: bool = False

class ResponseBody(BaseModel):
    room_id: str
    status: int
    state: ResponseGameState


# -----------------------------
# indexページ(人間様確認用ページ)
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def get_mahjong():
    f = open("app/contents/mahjong.html", "r", encoding="UTF-8")
    html = f.read()
    f.close()
    return html


# -----------------------------
# 卓コンテンツ(人間様確認用ページ)
# -----------------------------
async def get_roominfo(request: Request, room_id:str, room_state: RoomState, player_id: str):
    game_state:GameState = None
    if(not room_state is None):
        game_state = room_state.current_game()
    
    is_spectating=(player_id == "")
    html = ""
    if room_state is None or game_state is None:
        # 卓設定・面子待ち画面
        jongs = Jong.GetJongs()
        html = templates.TemplateResponse(
            "room_meet.html",
            {
                "request": request,
                "room_id": room_id,
                "jongs": jongs,
                "is_spectating": is_spectating,
            }
        ).body
    elif game_state.game_end:
        room_game_tiles_html = dict[int, str]()
        for player in game_state.players:
            room_game_tiles_html[player.id] = templates.TemplateResponse(
                    "room_game_tiles.html",
                    {
                        "request": request,
                        "room_id": room_id,
                        "room_state": room_state,
                        "player": player,
                        "is_spectating": is_spectating,
                    }
                ).body.decode("utf-8")
        room_end_html = ""
        if room_state.room_end:
            # 順位リザルト画面
            room_end_html = templates.TemplateResponse(
                "room_result.html",
                {
                    "request": request,
                    "room_id": room_id,
                    "room_state": room_state,
                    "is_spectating": is_spectating,
                }
            ).body.decode("utf-8")
        # 局終了画面
        html = templates.TemplateResponse(
            "room_game_result.html",
            {
                "request": request,
                "room_state": room_state,
                "round_state": room_state.round_state,
                "game_state": game_state,
                "is_room_end": len(room_end_html)>0,
                "room_end": room_end_html,
                "room_game_tiles": room_game_tiles_html,
                "is_spectating": is_spectating,
            }
        ).body
    else:
        room_game_tiles_html = dict[int, str]()
        if player_id == "":
            # 観戦画面
            for player in game_state.players:
                room_game_tiles_html[player.id] = templates.TemplateResponse(
                        "room_game_tiles.html",
                        {
                            "request": request,
                            "room_id": room_id,
                            "room_state": room_state,
                            "player": player,
                            "is_spectating": True,
                        }
                    ).body.decode("utf-8")
            html = templates.TemplateResponse(
                "room_game_spectating.html",
                {
                    "request": request,
                    "room_state": room_state,
                    "round_state": room_state.round_state,
                    "game_state": game_state,
                    "room_game_tiles": room_game_tiles_html,
                    "is_spectating": True,
                }
            ).body
        else:
            # player画面
            for player in game_state.players:
                room_game_tiles_html[player.id] = templates.TemplateResponse(
                        "room_game_tiles.html",
                        {
                            "request": request,
                            "room_id": room_id,
                            "room_state": room_state,
                            "player": player,
                            "is_spectating": False,
                        }
                    ).body.decode("utf-8")
            html = templates.TemplateResponse(
                "room_game_player.html",
                {
                    "request": request,
                    "room_state": room_state,
                    "round_state": room_state.round_state,
                    "game_state": game_state,
                    "room_game_tiles": room_game_tiles_html,
                }
            ).body

    # 戻り値html返却
    return html

# -----------------------------
# 卓ページ(人間様確認用ページ)
# -----------------------------
@app.get("/r/{room_id}", response_class=HTMLResponse)
async def get_mahjong(request: Request, room_id:str):
    room_state = room_states.get(room_id)
    game_state = None
    player_id=0
    if(not room_state is None):
        game_state = room_state.current_game()
        player_id = game_state.waiting_player_id

    #TODO: 表示player(room_state.player.keyの値)をどっかから持ってくる。(理想は暗号化したcookie)
    content_html = await get_roominfo(request=request, room_id=room_id, room_state=room_state, player_id=player_id)

    view_mode = ""
    is_debug = False
    if game_state is None:
        view_mode = "none"
    elif game_state.game_end:
        view_mode = "end"
    else:
        view_mode = "game"
        is_debug = game_state.is_debug

    html = templates.TemplateResponse(
        "room_page.html",
        {
            "request": request,
            "room_id": room_id,
            "view_mode": view_mode,
            "is_debug": is_debug,
            "content": content_html.decode("utf-8"),
            "is_spectating": False,
        }
    ).body

    return html

# -----------------------------
# 卓ページ(観戦用ページ)
# -----------------------------
@app.get("/s/{room_id}", response_class=HTMLResponse)
async def get_mahjong(request: Request, room_id:str):
    room_state = room_states.get(room_id)
    game_state = None
    if(not room_state is None):
        game_state = room_state.current_game()

    #TODO: 表示playerをどっかから持ってくる。(理想は暗号化したcookie)
    content_html = await get_roominfo(request=request, room_id=room_id, room_state=room_state, player_id="")

    view_mode = ""
    is_debug = False
    if game_state is None:
        view_mode = "none"
    elif game_state.game_end:
        view_mode = "end"
    else:
        view_mode = "game"

    html = templates.TemplateResponse(
        "room_page.html",
        {
            "request": request,
            "room_id": room_id,
            "view_mode": view_mode,
            "is_debug": is_debug,
            "content": content_html.decode("utf-8"),
            "is_spectating": True,
        }
    ).body

    return html

def generate_player_id(room_id: str) -> str:

    if room_id not in waiting_connections:
        return "1"

    used_ids = waiting_connections[room_id].keys()

    for i in range(1, 5):
        if str(i) not in used_ids:
            return str(i)

    return None

# -----------------------------
# リアル対戦プレイヤー待機画面
# -----------------------------
@app.get("/w/{room_id}", response_class=HTMLResponse)
async def get_waiting_room(request: Request, room_id: str):

    html = templates.TemplateResponse(
        "waiting_room.html",
        {
            "request": request,
            "room_id": room_id,
        }
    )

    return html

# -----------------------------
# WebSocket接続(待機画面用)
# -----------------------------
@app.websocket("/ws/{room_id}")
async def websocket_waiting(websocket: WebSocket, room_id: str):

    await websocket.accept()

    # player_id発行
    player_id = generate_player_id(room_id)

    if player_id is None:
        await websocket.send_json({"type": "room_full"})
        await websocket.close()
        return

    # 接続登録
    waiting_connections[room_id][player_id] = websocket

    print(f"player {player_id} connected to room {room_id}")

    # -----------------------------
    # RoomState生成
    # -----------------------------
    room_state = room_states.get(room_id)

    if room_state is None:
        request = RequestMeet(room_id=room_id)
        room_state = RoomState.initialize_room(request=request)
        room_states[room_id] = room_state

    # Player生成
    player = room_state.get_player(player_id)

    if player:
        player.is_connected = True

    # clientへplayer_id送信
    await websocket.send_json({
        "type": "player_id",
        "player_id": player_id
    })

    try:

        while True:

            player_count = len(waiting_connections[room_id])

            # 全員へ人数通知
            for ws in waiting_connections[room_id].values():

                await ws.send_json({
                    "type": "waiting",
                    "count": player_count
                })

            # 4人揃った
            if player_count == 4:

                for ws in waiting_connections[room_id].values():

                    await ws.send_json({
                        "type": "start"
                    })

                break

            await websocket.receive_text()

    except Exception as e:

        print(f"disconnect player {player_id}")

        waiting_connections[room_id].pop(player_id, None)

        if room_id in room_states:
            for p in room_states[room_id].players:
                if p.id == player_id:
                    p.is_connected = False
                    
# -----------------------------
# 捨て牌選択(人間様操作)
# -----------------------------
@app.post("/game_discard/")
def post_game_discard(request: RequestDiscard):

    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    is_spectating = not request.is_spectating == ""
    if(not room_state is None):
        game_state = room_state.current_game()

    if (game_state is None):
        return Response(status_code=500)

    # print(f"discardtile:{request.tile_index}")
    for tile in game_state.current_player.conceal:
        # print(f"concealtile:{tile.index}")
        if tile.index == request.tile_index:
            # print(f"discardtile:{tile}")
            discard = Discard(tile=tile)
            game_state.current_player.discards.append(discard)
            game_state.waiting_for_action = False
            if game_state.is_debug:
                post_room_debug_gamenext(request=request)
            break

    canFetch=True
    while(canFetch):
        if not game_state.waiting_for_action:
            game_state = turn_progress(room_state)
        else:
            canFetch = False

    return Response(status_code=200)


# -----------------------------
# 捨て牌選択(人間様操作)
# -----------------------------
@app.post("/game_meld/")
def post_game_meld(request: RequestMeld):

    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    is_spectating = not request.is_spectating == ""
    if(not room_state is None):
        game_state = room_state.current_game()

    if (game_state is None):
        return Response(status_code=500)

    discard = game_state.current_player.discards[len(game_state.current_player.discards)-1]
    game_state.waiting_action_tile = discard.tile

    game_state.waiting_for_action = False
    for player in game_state.players:
        print(f"player:{player}/ meld: {request.player_id}: type: {request.meld_type}")
        if str(player.id) == request.player_id:
            player.meld_type = request.meld_type
            break
    if game_state.is_debug:
        post_room_debug_gamenext(request=request)
        # game_state = turn_progress(room_state)

    return Response(status_code=200)


# -----------------------------
# 人間様確認用卓描画
# -----------------------------
@app.post("/room_draw/")
async def post_game_draw(request: Request, body: RequestBody):
    # 卓単体を取得
    room_state = room_states.get(body.room_id)
    player_id = ""
    if not body.is_spectating:
        player_id = room_state.current_game().current_player.id

    # 戻り値html返却
    #html = await get_roominfo(request=request, room_id=body.room_id, room_state=room_state, player_id=body.display_player)
    html = await get_roominfo(request=request, room_id=body.room_id, room_state=room_state, player_id=player_id)

    return HTMLResponse(content=html)


# -----------------------------
# ゲーム情報取得(API用。しばらく封印)
# -----------------------------
@app.post("/room_info/")
def post_game_info(request: RequestBody):

    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    is_spectating = not (request.is_spectating == "")
    if(not room_state is None):
        game_state = room_state.current_game()

    if (game_state is None):
        players = list[ResponsePlayer]()
        state = ResponseGameState(players=players, is_spectating=is_spectating)
        return ResponseBody(room_id=request.room_id, status=-1, state=state)

    status = 0
    if(game_state is None or game_state.game_end is None):
        status = 1

    if(status < 1):
        players = list[ResponsePlayer]()
        for player in game_state.players:
            conceals = list[str]()
            for h in player.conceal:
                conceals.append(str(h.tile_id))
            discards = list[str]()
            for d in player.discards:
                t = ResponseTile(tile_id=d.tile.tile_id)
                discards.append(ResponseDiscard(tile=t,is_meld=d.is_meld,is_riichi=d.is_riichi))
            p = ResponsePlayer(conceal=conceals, discards=discards)
            players.append(p)
    
        state = ResponseGameState(players=players, is_spectating=is_spectating)

        response = ResponseBody(room_id=request.room_id, status=status, state=state)

        return response

    return None


# -----------------------------
# ゲーム自動実行の中身
# ----------------------------- 
async def room_start(request: RequestMeet):

    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    if(not room_state is None):
        game_state = room_state.current_game()

    # リクエストされた内容をコンソールに表示
    print(f"観戦卓アクセス: room_id={request.room_id}, 現在のゲーム状態={game_state}")

    # 卓状態をグロ変数にセット
    room_state = room_states.get(request.room_id)
    if(room_state is None):
        room_state = RoomState.initialize_room(request=request)
        room_states[request.room_id] = room_state

    # ゲーム初期化
    game_state = start_round(room_state=room_state)
    # 1ターン目にセットする
    game_state.turn_play_index = 1

    canFetch=True
    while(canFetch):
        if not game_state.waiting_for_action:
            game_state = turn_progress(room_state)

            # 戻り値json返却
            cnt =len(game_state.wall.wall_tiles)
            if(game_state.game_end or cnt <= 0):
                canFetch = False

        # n秒待機
        await asyncio.sleep(0.3)




# -----------------------------
# ゲーム開始
# ----------------------------- 
@app.post("/room_gamestart/")
async def post_room_gamestart(request: RequestMeet, bgtasks: BackgroundTasks):
    # 自動処理に投げる
    bgtasks.add_task(room_start, request)
    
    # 戻り値返却
    return post_game_info(request=request)


# -----------------------------
# ゲーム終了
# ----------------------------- 
@app.post("/room_gameend/")
async def post_room_gameend(request: RequestBody):
    
    # 戻り値
    game_info = post_game_info(request=request)

    # remove
    if(not room_states.get(request.room_id) is None):
        room_states.pop(request.room_id)

    return game_info


# -----------------------------
# ゲーム開始(デバグ用)
# ----------------------------- 
@app.post("/room_debug_gamestart/")
async def post_room_debug_gamestart(request: RequestMeet):

    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    if(not room_state is None):
        game_state = room_state.current_game()

    # リクエストされた内容をコンソールに表示
    print(f"観戦卓アクセス: room_id={request.room_id}, 現在のゲーム状態={game_state}")


    # 卓状態をグロ変数にセット
    room_state = room_states.get(request.room_id)
    if(room_state is None):
        room_state = RoomState.initialize_room(request=request)
        room_states[request.room_id] = room_state

    # ゲーム初期化
    game_state = start_round(room_state=room_state)
    # 1ターン目にセットする
    game_state.turn_play_index = 1
    # デバグモード
    game_state.is_debug = True

    if not game_state.current_player.ai_mode:
        game_state = turn_progress(room_state)
    # 戻り値返却
    #return get_game_info(request=request)


# -----------------------------
# ゲーム次ターン(デバグ用)
# ----------------------------- 
@app.post("/room_debug_gamenext/")
def post_room_debug_gamenext(request: RequestBody):
    # 卓単体を取得
    room_state = room_states.get(request.room_id)
    game_state = None
    if(not room_state is None):
        game_state = room_state.current_game()
        game_state.is_debug = True

    print(f"next-turn")

    # 次ターン
    turn_progress(room_state)

    # 戻り値返却
    #return get_game_info(request=request)


# -----------------------------
# デバグ用エラーハンドラ
# ----------------------------- 
@app.exception_handler(RequestValidationError)
async def handler(request:Request, exc:RequestValidationError):
    print(exc)
    return JSONResponse(content={}, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

