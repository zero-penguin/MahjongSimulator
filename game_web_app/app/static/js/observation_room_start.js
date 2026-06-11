document.addEventListener("DOMContentLoaded", function () {
    const startBtn = document.getElementById("startBtn");

    // startBtn が存在しないページでは何もしない
    if (!startBtn) return;

    startBtn.addEventListener("click", function () {
        // room_id要素からroom_idを取得
        const roomIdElem = document.getElementById("room_id");
        const room_id = roomIdElem ? roomIdElem.textContent.trim() : "";

        if (!room_id) {
            alert("room_id を入力してください");
            return;
        }

        // observationRoomStartを非表示
        const observationRoomStart = document.getElementById("observationRoomStart");
        if (observationRoomStart) {
            observationRoomStart.style.display = "none";
        }
    });
});

