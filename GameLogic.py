import random

class GameController:
    """Manages game state and logic for Snakes and Ladders"""
    
    SNAKES = {
        97: 78,
        95: 56,
        88: 24,
        62: 18,
        48: 26,
        36: 6,
        32: 10
    }
    
    LADDERS = {
        4: 14,
        8: 30,
        21: 42,
        28: 76,
        50: 67,
        71: 92,
        80: 99
    }
    
    def __init__(self, num_players):
        """Initialize game with specified number of players"""
        self.num_players = num_players
        self.player_positions = {player: 1 for player in range(1, num_players + 1)}
        self.current_player = 1
        self.dice_value = 0
        self.game_over = False
        self.winner = None
        
    def roll_dice(self):
        """Roll a six-sided die and return the result"""
        self.dice_value = random.randint(1, 6)
        return self.dice_value
    
    def move_player(self, dice_roll):
        """
        Move current player by dice_roll spaces and handle snakes/ladders
        Returns: dict with move details {
            'player': player number,
            'from': starting position,
            'to': final position,
            'landed_on': position before snake/ladder,
            'snake_or_ladder': 'snake'/'ladder'/None
        }
        """
        player = self.current_player
        start_pos = self.player_positions[player]
        new_pos = start_pos + dice_roll
        
        if new_pos > 100:
            return {
                'player': player,
                'from': start_pos,
                'to': start_pos,
                'landed_on': new_pos,
                'snake_or_ladder': None,
                'blocked': True
            }
        
        snake_or_ladder = None
        landed_on = new_pos
        
        if new_pos in self.SNAKES:
            new_pos = self.SNAKES[new_pos]
            snake_or_ladder = 'snake'
        elif new_pos in self.LADDERS:
            new_pos = self.LADDERS[new_pos]
            snake_or_ladder = 'ladder'
        

        self.player_positions[player] = new_pos
        

        if new_pos == 100:
            self.game_over = True
            self.winner = player
        
        return {
            'player': player,
            'from': start_pos,
            'to': new_pos,
            'landed_on': landed_on,
            'snake_or_ladder': snake_or_ladder,
            'blocked': False
        }
    
    def next_turn(self):
        """Advance to next player's turn"""
        if not self.game_over:
            self.current_player = (self.current_player % self.num_players) + 1
    
    def get_current_player(self):
        """Get the current player number"""
        return self.current_player
    
    def get_player_position(self, player):
        """Get position of specified player"""
        return self.player_positions.get(player, 0)
    
    def get_all_positions(self):
        """Get all player positions"""
        return self.player_positions.copy()
    
    def is_game_over(self):
        """Check if game has ended"""
        return self.game_over
    
    def get_winner(self):
        """Get winning player number (None if game not over)"""
        return self.winner
    
    def reset_game(self):
        """Reset game to initial state"""
        self.player_positions = {player: 0 for player in range(1, self.num_players + 1)}
        self.current_player = 1
        self.dice_value = 0
        self.game_over = False
        self.winner = None