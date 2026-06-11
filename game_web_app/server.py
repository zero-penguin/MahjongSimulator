# from fastapi import FastAPI, Request, status, WebSocket, WebSocketDisconnect, BackgroundTasks
# from fastapi.templating import Jinja2Templates
# from fastapi.staticfiles import StaticFiles
# from fastapi.responses import HTMLResponse
# from fastapi.responses import JSONResponse
# from fastapi.exceptions import RequestValidationError
# import asyncio
# from collections import defaultdict

# from app.websocket_manager import ConnectionManager
# from app.game.model.game_state import GameState
# from app.game.service.game_initializer import initialize_game
# from app.game.service.round_service import start_round
# from app.game.service.turn_service import turn_progress
# from app.game.service.analytics_service import plot_shanten_progress
# from app.engine.judgement import Judge
# from app.game.model.players import Player

# import json
# from pydantic import BaseModel
# from app.game.model.Game_States import GameStates

# app = FastAPI()
# app.mount("/static", StaticFiles(directory="app/static"), name="static")
# templates = Jinja2Templates(directory="app/templates")

# manager = ConnectionManager()
# game_states: dict[str, GameState] = {}  # room_id -> GameState

# # -----------------------------
# # 卓選択画面
# # -----------------------------
# @app.get("/choose-room", response_class=HTMLResponse)
# async def choose_room(request: Request):
#     return templates.TemplateResponse("choose_room.html", {"request": request})

# # -----------------------------
# # ゲーム画面
# # -----------------------------
# @app.get("/index.html", response_class=HTMLResponse)
# async def game(request: Request, room_id: str, player_name: str = "Unknown", ai_mode: str = "false"):
#     is_ai_mode = ai_mode.lower() == "true"

#     state = game_states.get(room_id)
#     if state:
#         # room_id から player_id を判定
#         player_id = next((p.id for p in state.players if p.name == player_name), None)
#         # players 情報を作成
#         # ゲーム状態から players を取得し、自分の名前を含める
#         current_player = [
#             {
#                 "id": p.id,
#                 "name": p.name,            # ← 必須: 自分の手牌判定用
#                 "seat_wind": p.seat_wind,
#                 "points": p.points,
#                 "hand": [tile_to_unicode(t) for t in p.hand],
#                 "discards": [tile_to_unicode(t) for t in p.discards]
#             }
#             for p in state.players
#         ]

#     return templates.TemplateResponse("index.html", {
#         "request": request,
#         "room_id": room_id,
#         "player_name": player_name,
#         "ai_mode": is_ai_mode,
#         "current_player": current_player,
#         "player_id": player_id
#     })

# # -----------------------------
# # 入室確認 & ゲーム開始通知
# # -----------------------------
# @app.websocket("/ws-join")
# async def websocket_join(ws: WebSocket):
#     room_id = ws.query_params.get("room_id")
#     player_name = ws.query_params.get("player_name") or "Unknown"
#     ai_mode = ws.query_params.get("ai_mode", "false").lower() == "true"

#     if not room_id:
#         await ws.close(code=1008)
#         return

#     try:
#         await manager.connect(ws, room_id, player_name, ai_mode)
#         # 接続直後に、そのクライアントに割り当てられた player_id を返す
#         try:
#             player_names = await manager.get_player_names(room_id)
#             # player_id は 1 から始まる想定（GameState のプレイヤーID に合わせる）
#             player_id = player_names.index(player_name) + 1
#             await manager.send_json(ws, {"type": "assign_player_id", "player_id": player_id})
#         except Exception:
#             # ここで失敗しても接続自体は維持する（後続処理に影響させない）
#             pass

#         count = await manager.count(room_id)
#         if count < 4:
#             # await ws.send_json({
#             #     "type": "waiting",
#             #     "msg": f"{count}/4 人が揃うのを待っています"
#             # })
#             pass
#         elif count == 4:
#             await manager.broadcast(room_id, {"type": "start"})
#             # ConnectionManager からプレイヤー情報を取得
#             players_info = manager.get_players_info(room_id)

#             # ① GameState を一度生成
#             print("players_info:",players_info)
#             game_state = initialize_game(players_info,room_id)

#             # ② そのまま start_round に渡す
#             game_state = start_round(game_state,room_id)

#             # ③ game_states に保存
#             game_states[room_id] = game_state

#             # ゲームループ開始
#             asyncio.create_task(run_game_loop(game_states,room_id))

#         while True:
#             try:
#                 await ws.receive_text()
#             except WebSocketDisconnect:
#                 break
#     finally:
#         await manager.disconnect(ws, room_id, player_name)

# # -----------------------------
# # ゲーム画面 WebSocket
# # -----------------------------
# @app.websocket("/ws")
# async def websocket_game(ws: WebSocket):
#     room_id = ws.query_params.get("room_id")
#     player_name = ws.query_params.get("player_name") or "Unknown"
#     ai_mode = ws.query_params.get("ai_mode", "false").lower() == "true"

#     if not room_id:
#         await ws.close(code=1008)
#         return

#     await ws.accept()  # accept するのを忘れない

#     try:
#         while True:
#             data = await ws.receive_json()
#             # プレイヤー操作処理
#             if data.get("type") == "action_response":
#                 state = game_states[room_id]
#                 player = next(p for p in state.players if p.id == state.waiting_player_id)

#                 action = state.waiting_action_type
#                 # 打牌
#                 if action == "discard":
#                     tile_id = data["selected"]
#                     tile = next(t for t in player.hand if t.tile_id == tile_id)
#                     player.hand.remove(tile)
#                     player.discards.append(tile)
#                 # ポン
#                 elif action == "pon":
#                     discard_tile = state.current_player.discards[-1]
#                     Judge.pon(player, discard_tile)
#                     player.is_meldsed = True
#                     player.exclude_pon = True
#                     state.turn_index = player.id - 1
#                 # チー
#                 elif action == "chi":
#                     tiles = data["selected"]
#                     discard_tile = state.current_player.discards[-1]
#                     Judge.chi(player, tiles, discard_tile)
#                     player.is_meldsed = True
#                     player.exclude_chi = True
#                     state.turn_index = player.id - 1
#                 # カン
#                 elif action == "kan":
#                     discard_tile = state.current_player.discards[-1]
#                     Judge.kan(player, discard_tile)
#                     player.is_meldsed = True
#                     player.exclude_kan = True
#                     state.turn_index = player.id - 1
#                 # ロン
#                 elif action == "ron":
#                     from app.game.service.round_end_service import end_round
#                     end_round(state, winner=player, loser=state.current_player, win_type="ron")

#                 # 入力待ち解除
#                 state.waiting_for_action = False
#                 state.waiting_player_id = None
#                 state.waiting_action_type = None
#                 state.waiting_options = None

#     except WebSocketDisconnect:
#         pass
#     finally:
#         await manager.disconnect(ws, room_id, player_name)

# # -----------------------------
# # ゲーム進行ループ
# # -----------------------------
# async def run_game_loop(game_states:GameState,room_id: str):
#     game_end_flag = False
#     kyoku_num = 100

#     while kyoku_num > 0 and not game_end_flag:
#         state = game_states[room_id]

#         if state.waiting_for_action:
#             await manager.broadcast(room_id, {
#                 "type": "request_action",
#                 "player_id": state.waiting_player_id,
#                 "action": state.waiting_action_type,
#                 "options": serialize_options(state.waiting_options)
#             })
#             await asyncio.sleep(0.3)
#             return

#         game_states[room_id] = turn_progress(state)

#         await manager.broadcast(room_id, {
#             "players": [player_to_dict(p) for p in game_states[room_id].players],
#             "wall_count": len(game_states[room_id].wall.tiles),
#             "current_player_id": game_states[room_id].current_player.id,
#             "game_end": game_states[room_id].game_end,
#             "winner_id": game_states[room_id].winner_id,
#             "win_type": game_states[room_id].win_type
#         })

#         if game_states[room_id].game_end:
#             game_end_flag = True
#             plot_shanten_progress(game_states[room_id])
#         else:
#             kyoku_num -= 1

#         await asyncio.sleep(0.5)

# # -----------------------------
# # ユーティリティ
# # -----------------------------
# def serialize_options(options):
#     if not options:
#         return []
#     return [t.tile_id for t in options]

# def tile_to_unicode(tile):
#     TILE34_UNICODE = {
#         "1m":"🀇","2m":"🀈","3m":"🀉","4m":"🀊","5m":"🀋","6m":"🀌","7m":"🀍","8m":"🀎","9m":"🀏",
#         "1p":"🀙","2p":"🀚","3p":"🀛","4p":"🀜","5p":"🀝","6p":"🀞","7p":"🀟","8p":"🀠","9p":"🀡",
#         "1s":"🀐","2s":"🀑","3s":"🀒","4s":"🀓","5s":"🀔","6s":"🀕","7s":"🀖","8s":"🀗","9s":"🀘",
#         "1z":"🀀","2z":"🀁","3z":"🀂","4z":"🀃","5z":"🀄","6z":"🀅","7z":"🀆"
#     }
#     return TILE34_UNICODE.get(tile.tile_id, "?")

# def player_to_dict(p):
#     return {
#         "id": p.id,
#         "seat_wind": p.seat_wind,
#         "points": p.points,
#         "hand": [tile_to_unicode(t) for t in p.hand],
#         "discards": [tile_to_unicode(t) for t in p.discards],
#         "melds": [[tile_to_unicode(t) for t in m["tiles"]] for m in p.melds] if p.melds else [],
#         "is_riichi": p.is_riichi,
#         "is_tsumo": p.is_tsumo,
#         "ai_mode": p.ai_mode  # AIモード情報も渡す
#     }

# # -----------------------------
# # Chrome DevTools 404 無視用ルート
# # -----------------------------
# @app.get("/.well-known/appspecific/{path:path}")
# async def ignore_chrome_devtools(path: str):
#     return HTMLResponse(status_code=204)  # 空レスポンスで無害化



# # -----------------------------
# # 先頭ページ
# # -----------------------------
# @app.get("/", response_class=HTMLResponse)
# async def get_mahjong():
#     f = open('mahjong.html', 'r', encoding='UTF-8')
#     html = f.read()
#     f.close()
#     return html

# # グローバル変数としてGameStatesのインスタンスを作成
# game_states = GameStates()

# # リクエストbody
# class RequestBody(BaseModel):
#     room_id: str

# class ResponsePlayer(BaseModel):
#     hand:list[str]
#     discards:list[str]

# class ResponseGameState(BaseModel):
#     players: list[ResponsePlayer]

# # レスポンスbody
# class ResponseBody(BaseModel):
#     room_id: str
#     status: int
#     state: ResponseGameState

# # -----------------------------
# # 卓描画
# # -----------------------------
# @app.post("/observation_room_draw/")
# async def get_observation_draw(r: Request,request: RequestBody):

#     # 卓単体を取得
#     game_state = game_states.get(request.room_id)

#     game_states.set(request.room_id, game_state)

#     # 戻り値html返却
#     html = templates.TemplateResponse(
#         "observation_room_start.html",
#         {
#             "request": r,
#             "room_id": request.room_id,
#             "game_state": game_state
#         }
#     ).body

#     return HTMLResponse(content=html)

# # -----------------------------
# # ゲーム情報取得
# # -----------------------------
# @app.post("/observation_room_info/")
# def get_observation_info(request: RequestBody):

#     # 卓単体を取得
#     game_state = game_states.get(request.room_id)

#     status=0
#     if(game_state is None or game_state.game_end is None):
#         status=1

#     if(status!=1):
#         cnt =len(game_state.wall.tiles)
#         if(game_state.game_end or cnt<=0):
#             status=2
#         players = list[ResponsePlayer]()
#         for player in game_state.players:
#             hands = list[str]()
#             for h in player.hand:
#                 hands.append(str(h.tile_id))
#             discards = list[str]()
#             for d in player.discards:
#                 discards.append(d.tile_id)
#             p = ResponsePlayer(hand=hands, discards=discards)
#             players.append(p)
    
#         state = ResponseGameState(players=players)

#         response = ResponseBody(room_id=request.room_id,status=status,state=state)

#         return response
#     return None


# async def room_start(room_id: str):

#     # 卓単体を取得
#     game_state = game_states.get(room_id)

#     # リクエストされた内容をコンソールに表示
#     print(f"観戦卓アクセス: room_id={room_id}, 現在のゲーム状態={game_state}")

#     players_info = [
#         {'name': 'test1', 'ai_mode': True},
#         {'name': 'test2', 'ai_mode': True},
#         {'name': 'test3', 'ai_mode': True},
#         {'name': 'test4', 'ai_mode': True},
#     ]

#     game_state = initialize_game(players_info, room_id)
#     game_state = start_round(game_state, room_id)
#     # 1ターン目にセットする
#     game_state.turn_play_index = 1
#     game_states.set(room_id, game_state)

#     canFetch=True
#     while(canFetch):
#         turn_progress(game_state)
    
#         # 戻り値json返却
#         cnt =len(game_state.wall.tiles)
#         if(game_state.game_end or cnt<=0):
#             canFetch = False

#         # n秒待機
#         await asyncio.sleep(0.1)




# # -----------------------------
# # ゲーム開始
# # ----------------------------- 
# @app.post("/observation_room_start/")
# async def observation_room_start(request: RequestBody, bgtasks: BackgroundTasks):
#     # 自動処理に投げる
#     bgtasks.add_task(room_start, request.room_id)
    
#     # 戻り値返却
#     return get_observation_info(request=request)


# @app.exception_handler(RequestValidationError)
# async def handler(request:Request, exc:RequestValidationError):
#     print(exc)
#     return JSONResponse(content={}, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

