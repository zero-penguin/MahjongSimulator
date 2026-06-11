// Room_id決定ボタンを押下すると、ゲーム開始ボタンを表示する
document.getElementById("room_set").addEventListener("click", function () {
    const room_id = document.getElementById("roomInput").value;

    if (!room_id) {
        alert("room_id を入力してください");
        return;
    }
    // ゲーム開始前画面に遷移する
    const dynamicUrl = `/observation_room_start.html/${room_id}`;
    window.location.href = dynamicUrl;

    // リクエストしたURLをコンソール上でJson形式で表示する
    console.log(JSON.stringify({ 'requested_url': dynamicUrl }));
    
}); 


