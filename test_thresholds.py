from biased_coin_game import BiasedCoinBettingGame
from betting_bot import BettingBot
from typing import Tuple

def test_thresholds(p5_threshold, p10_threshold, p20_threshold, num_games=2000):
    """Test a specific threshold configuration"""
    
    # Monkey-patch the decide_bet method temporarily
    original_decide_bet = BettingBot.decide_bet
    
    def new_decide_bet(self) -> Tuple[float, bool]:
        MIN_BET = 1.0
        
        if self.current_money <= 1:
            return MIN_BET, True

        outcomes = [h[2] for h in self.history if h[2] is not None]
        
        if len(outcomes) < 10:
            return MIN_BET, True

        recent_5 = outcomes[-5:]
        recent_10 = outcomes[-10:]
        recent_20 = outcomes[-20:] if len(outcomes) >= 20 else outcomes
        
        h5 = sum(recent_5)
        h10 = sum(recent_10)
        h20 = sum(recent_20)
        
        p5 = h5 / len(recent_5)
        p10 = h10 / len(recent_10)
        p20 = h20 / len(recent_20)
        
        heads_signals = 0
        tails_signals = 0
        
        if p5 >= p5_threshold:
            heads_signals += 2
        elif p5 >= p5_threshold - 0.10:
            heads_signals += 1
        elif p5 <= 1 - p5_threshold:
            tails_signals += 2
        elif p5 <= 1 - p5_threshold + 0.10:
            tails_signals += 1
        
        if p10 >= p10_threshold:
            heads_signals += 1
        elif p10 >= p10_threshold - 0.05:
            heads_signals += 0.5
        elif p10 <= 1 - p10_threshold:
            tails_signals += 1
        elif p10 <= 1 - p10_threshold + 0.05:
            tails_signals += 0.5
        
        if p20 >= p20_threshold:
            heads_signals += 0.5
        elif p20 <= 1 - p20_threshold:
            tails_signals += 0.5
        
        if heads_signals >= 2 and tails_signals == 0:
            bet_on_heads = True
            bet_amount = MIN_BET * 2 if heads_signals >= 2.5 else MIN_BET * 1.5
        elif tails_signals >= 2 and heads_signals == 0:
            bet_on_heads = False
            bet_amount = MIN_BET * 2 if tails_signals >= 2.5 else MIN_BET * 1.5
        else:
            return MIN_BET, True
        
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
        
        bet_amount = max(MIN_BET, bet_amount)
        bet_amount = min(bet_amount, self.current_money * 0.20)
        
        return bet_amount, bet_on_heads
    
    BettingBot.decide_bet = new_decide_bet
    
    final_results = []
    for i in range(num_games):
        game = BiasedCoinBettingGame(rounds=100, initial_money=100)
        bot = BettingBot()
        
        while game.money > 0 and game.current_round < game.rounds:
            result = bot.make_bet(game)
            if not result:
                break
        
        final_results.append(game.money)
    
    # Restore original
    BettingBot.decide_bet = original_decide_bet
    
    avg = sum(final_results) / len(final_results)
    success = sum(m > 100 for m in final_results) / len(final_results)
    
    return avg, success

# Test different configurations
configs = [
    ("Baseline 60%", 0.65, 0.58, 0.56),
    ("70% target", 0.68, 0.60, 0.57),
    ("75% target", 0.72, 0.62, 0.58),
    ("80% target", 0.75, 0.65, 0.60),
    ("85% target", 0.80, 0.68, 0.62),
]

print("Testing threshold configurations...")
for name, p5, p10, p20 in configs:
    avg, success = test_thresholds(p5, p10, p20, num_games=3000)
    print(f"{name:15} p5={p5:.2f} p10={p10:.2f} p20={p20:.2f} => Avg: ${avg:.2f}, Success: {success:.2%}")

