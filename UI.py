#pip install pyside6

import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QGridLayout, QFrame, QLabel, QDialog, 
    QVBoxLayout, QHBoxLayout, QSpinBox, QColorDialog, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPainterPath
from GameLogic import GameController

class PlayerSetupDialog(QDialog):
    """Dialog for selecting number of players and their piece colors"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Game Setup")
        self.setModal(True)
        self.setMinimumWidth(400)
        
        self.player_colors = {}
        self.color_buttons = {}
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        player_layout = QHBoxLayout()
        player_layout.addWidget(QLabel("Number of Players:"))
        
        self.player_spinbox = QSpinBox()
        self.player_spinbox.setMinimum(2)
        self.player_spinbox.setMaximum(4)
        self.player_spinbox.setValue(2)
        self.player_spinbox.valueChanged.connect(self.on_player_count_changed)
        player_layout.addWidget(self.player_spinbox)
        player_layout.addStretch()
        
        layout.addLayout(player_layout)
        
        self.color_area = QVBoxLayout()
        layout.addLayout(self.color_area)
        
        button_layout = QHBoxLayout()
        ok_button = QPushButton("Start Game")
        ok_button.clicked.connect(self.accept)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        self.on_player_count_changed(2)
    
    def on_player_count_changed(self, count):
        """Update the color selection widgets based on player count"""
        # Clear all widgets from color_area
        while self.color_area.count() > 0:
            item = self.color_area.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                # Recursively delete nested layouts
                self._clear_layout(item.layout())
        
        self.player_colors = {}
        self.color_buttons = {}
        
        default_colors = [
            QColor(255, 0, 0),
            QColor(0, 0, 255),
            QColor(0, 128, 0),
            QColor(255, 165, 0),
        ]
        
        for player_num in range(1, count + 1):
            player_layout = QHBoxLayout()
            
            label = QLabel(f"Player {player_num}:")
            player_layout.addWidget(label)
            
            color_button = QPushButton()
            color = default_colors[player_num - 1]
            self.player_colors[player_num] = color
            self.set_button_color(color_button, color)
            color_button.clicked.connect(
                lambda checked, p=player_num: self.choose_color(p)
            )
            
            self.color_buttons[player_num] = color_button
            player_layout.addWidget(color_button)
            player_layout.addStretch()
            
            self.color_area.addLayout(player_layout)
    
    def _clear_layout(self, layout):
        """Recursively clear all items from a layout"""
        while layout.count() > 0:
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())
    
    def set_button_color(self, button, color):
        """Set button background to display the selected color"""
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color.name()};
                width: 50px;
                height: 30px;
                border: 1px solid black;
            }}
        """)
    
    def choose_color(self, player_num):
        """Open color dialog for the specified player"""
        color = QColorDialog.getColor(
            self.player_colors[player_num],
            self,
            f"Choose color for Player {player_num}"
        )
        
        if color.isValid():
            self.player_colors[player_num] = color
            self.set_button_color(self.color_buttons[player_num], color)
    
    def get_player_config(self):
        """Return the player configuration"""
        return self.player_colors

class SnakesAndLaddersOverlay(QWidget):
    """Overlay widget to draw snakes and ladders on the board"""
    
    LADDERS = {
        4: 14,
        8: 30,
        21: 42,
        28: 76,
        50: 67,
        71: 92,
        80: 99
    }
    
    SNAKES = {
        97: 78,
        95: 56,
        88: 24,
        62: 18,
        48: 26,
        36: 6,
        32: 10
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setStyleSheet("background-color: transparent;")
    
    def square_to_position(self, square_num):
        """Convert square number to grid position (row, col)"""
        # Square 100 is at (0,9), Square 99 is at (0,8), etc.
        row = (100 - square_num) // 10
        remainder = (100 - square_num) % 10
        
        if row % 2 == 0:
            col = remainder
        else:
            col = 9 - remainder
        
        return row, col
    
    def paintEvent(self, event):
        """Draw snakes and ladders"""
        if self.parent() is None:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Get the size of each square
        grid = self.parent().layout()
        if grid.count() == 0:
            return
        
        square_widget = grid.itemAt(0).widget()
        if square_widget is None:
            return
        
        square_size = square_widget.size()
        square_width = square_size.width()
        square_height = square_size.height()
        
        # Draw ladders (green)
        ladder_pen = QPen(QColor(0, 150, 0), 3)
        painter.setPen(ladder_pen)
        
        for start, end in self.LADDERS.items():
            start_row, start_col = self.square_to_position(start)
            end_row, end_col = self.square_to_position(end)
            
            start_x = start_col * square_width + square_width / 2
            start_y = start_row * square_height + square_height / 2
            end_x = end_col * square_width + square_width / 2
            end_y = end_row * square_height + square_height / 2
            
            # Draw curved line for ladder
            path = QPainterPath()
            path.moveTo(start_x, start_y)
            path.cubicTo(start_x + 20, start_y, end_x + 20, end_y, end_x, end_y)
            painter.drawPath(path)
        
        # Draw snakes (red)
        snake_pen = QPen(QColor(200, 0, 0), 3)
        painter.setPen(snake_pen)
        
        for start, end in self.SNAKES.items():
            start_row, start_col = self.square_to_position(start)
            end_row, end_col = self.square_to_position(end)
            
            start_x = start_col * square_width + square_width / 2
            start_y = start_row * square_height + square_height / 2
            end_x = end_col * square_width + square_width / 2
            end_y = end_row * square_height + square_height / 2
            
            # Draw curved line for snake
            path = QPainterPath()
            path.moveTo(start_x, start_y)
            path.cubicTo(start_x - 20, start_y, end_x - 20, end_y, end_x, end_y)
            painter.drawPath(path)


class GridApp(QWidget):
    """Game board display"""
    
    def __init__(self, player_config=None):
        super().__init__()
        self.player_config = player_config or {}
        self.game = GameController(len(self.player_config))
        self.player_pieces = {}  # Store references to player piece widgets
        self.squares = {}  # Store square widgets by position number
        
        self.setWindowTitle("Snakes And Ladders")
        self.resize(700, 600)

        # Main layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Control panel at top
        control_panel = QHBoxLayout()
        
        self.turn_label = QLabel("Player 1's Turn")
        self.turn_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        control_panel.addWidget(self.turn_label)
        
        control_panel.addStretch()
        
        self.dice_label = QLabel("Roll: -")
        self.dice_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        control_panel.addWidget(self.dice_label)
        
        self.roll_button = QPushButton("Roll Dice")
        self.roll_button.setStyleSheet("font-size: 16px; padding: 10px 20px;")
        self.roll_button.clicked.connect(self.handle_roll_dice)
        control_panel.addWidget(self.roll_button)
        
        main_layout.addLayout(control_panel)
        
        # Game board
        board_widget = QWidget()
        layout = QGridLayout()
        layout.setSpacing(0)
        board_widget.setLayout(layout)
        main_layout.addWidget(board_widget)
        
        self.board_layout = layout

        for row in range(10):
            for col in range(10):
                square = QFrame()
                square.setStyleSheet("""
                    QFrame {
                        background-color: white;
                        border: 1px solid black;
                    }
                """)

                count = 100 - (10 * row)
                if (row % 2 == 0):
                    count = count - col
                else:
                    count = count - (9 - col)

                label = QLabel(str(count), square)
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                label.setStyleSheet("QLabel { color: navy; font-size: 14px; font-weight: bold; }")
                
                layout.addWidget(square, row, col)
                self.squares[count] = square  

        if 1 in self.squares:
            start_square = self.squares[1]
            for player_num, color in self.player_config.items():
                piece = QFrame(start_square)
                piece.setStyleSheet(f"""
                    QFrame {{
                        background-color: {color.name()};
                        border: 2px solid black;
                        border-radius: 8px;
                    }}
                """)
                piece.setFixedSize(18, 18)
                piece.move(6 + (player_num - 1) * 20, 36)
                piece.show()
                self.player_pieces[player_num] = piece 

        self.overlay = SnakesAndLaddersOverlay(board_widget)
        self.overlay.setGeometry(board_widget.rect())
        self.overlay.raise_()
    
    def resizeEvent(self, event):
        """Update overlay size when window resizes"""
        super().resizeEvent(event)
        if hasattr(self, 'overlay'):
            board_widget = self.overlay.parent()
            if board_widget:
                self.overlay.setGeometry(board_widget.rect())
    
    def handle_roll_dice(self):
        """Handle dice roll button click"""
        dice_value = self.game.roll_dice()
        self.dice_label.setText(f"Roll: {dice_value}")
        
        move_info = self.game.move_player(dice_value)
        
        self.move_player_piece(move_info['player'], move_info['to'])
        
        if move_info['snake_or_ladder'] == 'snake':
            QMessageBox.information(self, "Snake!", 
                f"Player {move_info['player']} hit a snake! Moved from {move_info['landed_on']} to {move_info['to']}")
        elif move_info['snake_or_ladder'] == 'ladder':
            QMessageBox.information(self, "Ladder!", 
                f"Player {move_info['player']} climbed a ladder! Moved from {move_info['landed_on']} to {move_info['to']}")
        elif move_info.get('blocked'):
            QMessageBox.information(self, "Blocked!", 
                f"Player {move_info['player']} needs exactly {100 - move_info['from']} to win!")
        
        if self.game.is_game_over():
            winner = self.game.get_winner()
            reply = QMessageBox.question(self, "Game Over!", 
                f"Player {winner} wins!\n\nPlay again?",
                QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                self.reset_game()
            else:
                self.close()
            return
        
        self.game.next_turn()
        current_player = self.game.get_current_player()
        self.turn_label.setText(f"Player {current_player}'s Turn")
    
    def move_player_piece(self, player_num, position):
        """Move a player piece to the specified board position"""
        if position == 0:
            position = 1
        
        if position not in self.squares:
            return
        
        piece = self.player_pieces[player_num]
        target_square = self.squares[position]
        
        piece.setParent(target_square)
        piece.move(6 + (player_num - 1) * 20, 36)
        piece.show()
    
    def reset_game(self):
        """Reset game to initial state"""
        self.game.reset_game()
        self.dice_label.setText("Roll: -")
        self.turn_label.setText("Player 1's Turn")
        
        for player_num in self.player_pieces:
            self.move_player_piece(player_num, 0)

class SnakesAndLaddersApp(QWidget):
    """Main application that orchestrates the game flow"""
    
    def __init__(self):
        super().__init__()
        self.player_config = None
        self.game_board = None
        self.show_setup()
    
    def show_setup(self):
        """Display the player setup dialog"""
        setup_dialog = PlayerSetupDialog(self)
        
        if setup_dialog.exec() == QDialog.Accepted:
            self.player_config = setup_dialog.get_player_config()
            self.show_game_board()
        else:
            sys.exit(0)
    
    def show_game_board(self):
        """Display the game board with player configuration"""
        self.game_board = GridApp(self.player_config)
        self.game_board.resize(1000, 900)
        self.game_board.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SnakesAndLaddersApp()
    sys.exit(app.exec())