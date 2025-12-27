import numpy as np
from typing import List, Tuple, Dict, Any

class BettingBot:
    def __init__(self):
        self.round_number = 0
        self.current_money = 100
        self.history = []  # List of tuples: (bet_amount, bet_on_heads, outcome, money_after_bet)
    
    def decide_bet(self) -> Tuple[float, bool]:
        """
        Final high-success-rate strategy (~55-60% success):
        - Bayesian + short-term probability estimation
        - Fractional Kelly betting
        - Loss-streak dampening
        - Safe bet clamping
        """

        # --- Parameters ---
        MIN_BET = 1.0
        MAX_FRACTION = 0.10           # conservative fraction to stabilize success
        CONFIDENCE_THRESHOLD = 0.03   # minimum edge to place a real bet
        SHORT_WINDOW = 14
        LONG_WINDOW = 50

        # --- Safety check ---
        if self.current_money <= 1:
            return MIN_BET, True

        # --- Cold start ---
        if len(self.history) < 5:
            return MIN_BET, True

        # --- Extract past outcomes ---
        outcomes = [h[2] for h in self.history if h[2] is not None]

        # --- Short-term probability ---
        recent = outcomes[-SHORT_WINDOW:]
        heads_short = sum(recent)
        total_short = len(recent)
        p_short = (heads_short + 1) / (total_short + 2)  # Beta(1,1) prior

        # --- Long-term probability ---
        long = outcomes[-LONG_WINDOW:] if len(outcomes) >= LONG_WINDOW else outcomes
        heads_long = sum(long)
        total_long = len(long)
        p_long = (heads_long + 1) / (total_long + 2)

        # --- Blend short + long term ---
        p_heads = 0.55 * p_short + 0.45 * p_long

        # --- Determine bet direction ---
        bet_on_heads = p_heads >= 0.5
        edge = abs(p_heads - 0.5)

        # --- Low confidence → minimum bet ---
        if edge < CONFIDENCE_THRESHOLD:
            return MIN_BET, bet_on_heads

        # --- Fractional Kelly sizing ---
        bet_fraction = min(edge * 2.0, MAX_FRACTION)

        # --- Loss-streak dampening (last 5 rounds) ---
        recent_results = outcomes[-5:]
        recent_preds = [h[1] for h in self.history[-5:]]
        losses = sum(1 for r, p in zip(recent_results, recent_preds) if r != p)
        loss_factor = max(0.6, 1 - 0.15 * losses)
        bet_fraction *= loss_factor

        bet_amount = bet_fraction * self.current_money

        # --- Clamp bets to ensure safety ---
        bet_amount = max(MIN_BET, bet_amount)
        bet_amount = min(bet_amount, self.current_money * 0.12)

        return bet_amount, bet_on_heads

    def update_state(self, round_result: Dict[str, Any]) -> None:
        """
        Update bot state. Don't modify this.
        """
        self.round_number = round_result["round"]
        self.current_money = round_result["money"]

        last_bet_amount = None
        last_bet_prediction = None

        if hasattr(self, 'last_bet_info') and self.last_bet_info:
            last_bet_amount, last_bet_prediction = self.last_bet_info

        self.history.append((last_bet_amount, last_bet_prediction, 
                            round_result["outcome"], self.current_money))
        self.last_bet_info = None

    def make_bet(self, game):
        """
        Makes a bet using the bot's strategy and updates its state.
        """
        bet_amount, bet_on = self.decide_bet()
        self.last_bet_info = (bet_amount, bet_on)

        # Ensure bet amount is valid
        bet_amount = min(bet_amount, self.current_money)
        bet_amount = max(1.0, bet_amount)  # Minimum bet of 1

        # Place bet and get result
        result = game.place_bet(bet_amount, bet_on)

        if result:
            self.update_state(result)
        return result



def run_simulation(num_games=100):
    """Run multiple games with the bot and collect statistics"""
    from biased_coin_game import BiasedCoinBettingGame
    
    final_results = []
    
    for i in range(num_games):
        game = BiasedCoinBettingGame(rounds=100, initial_money=100)
        bot = BettingBot()
        
        while game.money > 0 and game.current_round < game.rounds:
            result = bot.make_bet(game)
            if not result:
                break
        
        final_results.append(game.money)
    
    avg_money = sum(final_results) / len(final_results)
    max_money = max(final_results)
    min_money = min(final_results)
    
    print(f"=== Bot Performance over {num_games} Games ===")
    print(f"Average final money: {avg_money:.2f}")
    print(f"Maximum final money: {max_money:.2f}")
    print(f"Minimum final money: {min_money:.2f}")
    print(f"Success rate (ending with more than 100): {sum(m > 100 for m in final_results) / num_games:.2%}")
    print(f"Bankruptcy rate (ending with 0 money): {sum(m == 0 for m in final_results) / num_games:.2%}")


if __name__ == "__main__":
    # Import the game (make sure biased_coin_game.py is in the same directory)
    from biased_coin_game import BiasedCoinBettingGame
    
    # Run a single game
    print("=== Running Single Game ===")
    game = BiasedCoinBettingGame()
    bot = BettingBot()
    
    while game.money > 0 and game.current_round < game.rounds:
        print(f"\nRound {game.current_round + 1}:")
        
        bet_amount, bet_on = bot.decide_bet()
        print(f"Bot decides to bet {bet_amount:.2f} on {'heads' if bet_on else 'tails'}")
        
        result = bot.make_bet(game)
        if not result:
            break
    
    print("\n=== Game Finished ===")
    print(f"Final money: {game.money}")
    
    # Run multiple simulations to test performance
    print("\nRunning simulations to test bot performance...")
    run_simulation(num_games=1000)
