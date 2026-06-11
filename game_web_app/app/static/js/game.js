const urlParams = new URLSearchParams(window.location.search);
const roomId = urlParams.get("room_id");
const playerName = urlParams.get("player_name") || "Unknown";
const aiMode = urlParams.get("ai_mode") || "false";
const playerId = window.playerId;

const ws = new WebSocket(`ws://${window.location.host}/ws?room_id=${roomId}&player_name=${playerName}&ai_mode=${aiMode}`);

let prevHands = {};

ws.onopen = () => console.log("WebSocket connected");
ws.onmessage = (msg) => {
    const data = JSON.parse(msg.data);
    console.log("Received:", data);

    if (!data.players) return;

    data.players.forEach(p => {
        const div = document.getElementById(`player-${p.id}`);
        if (!div) return;

        const handDiv = div.querySelector(".hand");
        handDiv.innerHTML = "";
        if (p.hand) {
            const oldHand = prevHands[p.id] || [];
            p.hand.forEach(tile => {
                const t = document.createElement("span");
                t.className = "tile";
                t.textContent = p.id === playerId ? tile : "🂠";
                if (p.id === playerId && !oldHand.includes(tile)) {
                    t.classList.add("new-tile");
                    setTimeout(() => t.classList.remove("new-tile"), 500);
                }
                if (p.id === playerId) {
                    t.addEventListener("click", () => {
                        ws.send(JSON.stringify({ type: "action_response", selected: tile }));
                    });
                }
                handDiv.appendChild(t);
            });
            prevHands[p.id] = [...p.hand];
        }

        const discDiv = div.querySelector(".discards");
        discDiv.innerHTML = "";
        if (p.discards) {
            p.discards.forEach(tile => {
                const t = document.createElement("span");
                t.className = "tile discarded";
                t.textContent = tile;
                discDiv.appendChild(t);
            });
        }
    });
};
ws.onerror = (e) => console.error("WS error:", e);
