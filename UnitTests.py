from GameLogic import GameController as gl
from UI import SnakesAndLaddersOverlay as ui
from PySide6.QtWidgets import QWidget, QApplication

def test_dice_rolls():
    game = gl(num_players=2)
    
    # Test rolling the dice multiple times
    for _ in range(100):
        roll = game.roll_dice()
        assert 1 <= roll <= 6, f"Dice roll out of bounds: {roll}"
    print("All Dice Roll tests passed.")

def test_player_movement():
    game = gl(num_players=2)
    
    # Simulate a series of moves
    moves = [3, 4, 6, 2, 6]
    expected_positions = [14, 18, 24, 26, 10] # Considering snakes and ladders
    
    for move, expected in zip(moves, expected_positions):
        result = game.move_player(move)
        assert result['to'] == expected, f"Expected position {expected}, got {result['to']}"
    print("All Player Movement tests passed.")

def test_square_locations():
    QApplication([])
    ui_overlay = ui(QWidget())
    
    # Test known square locations
    test_cases = {
        1: (9, 0),
        10: (9, 9),
        25: (7, 4),
        50: (5, 9),
        100: (0, 0)
    }
    
    for square, expected_coords in test_cases.items():
        coords = ui_overlay.square_to_position(square)
        assert coords == expected_coords, f"Square {square} expected at {expected_coords}, got {coords}"
    print("All Square Location tests passed.")

test_dice_rolls()
test_player_movement()
test_square_locations()