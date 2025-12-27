from typing import List, Tuple, Dict, Any
import math

class BettingBot:
    def __init__(self):
        self.round_number = 0
        self.current_money = 100
        self.history = []  # List of tuples: (bet_amount, bet_on_heads, outcome, money_after_bet)
    
    def decide_bet(self) -> Tuple[float, bool]:
        """
        65-75% success strategy - SELECTIVE THRESHOLD OPTIMIZATION:
        - Increase selectivity thresholds from baseline (60%)
        - Only bet on CLEARER patterns
        - Require stronger consensus across scales
        - Conservative bet sizing
        """

        MIN_BET = 1.0
        
        if self.current_money <= 1:
            return MIN_BET, True

        outcomes = [h[2] for h in self.history if h[2] is not None]
        
        if len(outcomes) < 10:
            return MIN_BET, True

        # ========== MULTI-SCALE PATTERN ANALYSIS ==========
        recent_5 = outcomes[-5:]
        recent_10 = outcomes[-10:]
        recent_20 = outcomes[-20:] if len(outcomes) >= 20 else outcomes
        
        h5 = sum(recent_5)
        h10 = sum(recent_10)
        h20 = sum(recent_20)
        
        p5 = h5 / len(recent_5)
        p10 = h10 / len(recent_10)
        p20 = h20 / len(recent_20)
        
        # ========== CONSENSUS-BASED BETTING ==========
        # INCREASED SELECTIVITY: Require clearer patterns
        
        heads_signals = 0
        tails_signals = 0
        
        # Scale 1 (most recent, highest weight): 65%+ or 35%-
        if p5 >= 0.65:
            heads_signals += 2
        elif p5 >= 0.55:
            heads_signals += 1
        elif p5 <= 0.35:
            tails_signals += 2
        elif p5 <= 0.45:
            tails_signals += 1
        else:
            # Neutral zone near 50%, no signal
            pass
        
        # Scale 2 (medium term, medium weight): 58%+ or 42%-
        if p10 >= 0.58:
            heads_signals += 1
        elif p10 >= 0.54:
            heads_signals += 0.5
        elif p10 <= 0.42:
            tails_signals += 1
        elif p10 <= 0.46:
            tails_signals += 0.5
        
        # Scale 3 (long term, lower weight but used for validation): 56%+ or 44%-
        if p20 >= 0.56:
            heads_signals += 0.5
        elif p20 <= 0.44:
            tails_signals += 0.5
        
        # ========== BET DECISION - REQUIRE STRONG CONSENSUS ==========
        if heads_signals >= 2 and tails_signals == 0:
            # Strong heads signal
            bet_on_heads = True
            if heads_signals >= 3:
                bet_amount = MIN_BET * 2.5
            elif heads_signals >= 2.5:
                bet_amount = MIN_BET * 2
            else:
                bet_amount = MIN_BET * 1.5
        elif tails_signals >= 2 and heads_signals == 0:
            # Strong tails signal
            bet_on_heads = False
            if tails_signals >= 3:
                bet_amount = MIN_BET * 2.5
            elif tails_signals >= 2.5:
                bet_amount = MIN_BET * 2
            else:
                bet_amount = MIN_BET * 1.5
        else:
            # Not enough consensus - minimum bet
            return MIN_BET, True
        
        # ========== PERFORMANCE FEEDBACK ==========
        if len(self.history) >= 25:
            recent_bets = self.history[-25:]
            correct = sum(1 for b in recent_bets 
                         if b[1] is not None and b[2] is not None and b[1] == b[2])
            valid = len([b for b in recent_bets if b[1] is not None and b[2] is not None])
            
            if valid > 0:
                accuracy = correct / valid
                if accuracy >= 0.75:
                    bet_amount *= 1.5
                elif accuracy >= 0.68:
                    bet_amount *= 1.2
                elif accuracy <= 0.50:
                    bet_amount *= 0.7
        
        
        # ========== CONSTRAINTS ==========
        bet_amount = max(MIN_BET, bet_amount)
        bet_amount = min(bet_amount, self.current_money * 0.20)
        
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
