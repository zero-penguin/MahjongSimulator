from app.game.model.jongs import Jong

class Hand:
    def __init__(self):
        self.hand_id: str = ""
        self.hand_name: str = ""
        self.is_disp: bool = False
        self.han: int = 0
        self.fu: int = 0
        self.point: int = 0

class HandDragon(Hand):
    def __init__(self):
        super().__init__()
        self.count: int = 0
