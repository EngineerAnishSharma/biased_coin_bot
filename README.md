# Biased Coin Betting Strategy Challenge

## Overview
You are faced with a mysterious coin-betting game where the coin has unknown biases that change over time. Your challenge is to discover these hidden patterns and create a betting strategy that maximizes your profits.

## The Game
- You bet on a coin that has changing bias (probability of landing heads)
- You start with 100 money units
- Each round, you choose how much to bet and whether to bet on heads or tails
- If you correctly guess the outcome, you win your bet amount
- If you're wrong, you lose your bet amount
- The game ends after 100 rounds or when you run out of money

## Your Task
Implement a strategy in the `decide_bet()` function of the `BettingBot` class that:
1. Discovers the patterns in the coin's bias by analyzing past results
2. Decides how much money to bet each round based on your confidence
3. Decides whether to bet on heads or tails based on your analysis

## Files Provided
- `biased_coin_game.py`: The game implementation with hidden coin bias rules
- `betting_bot.py`: Bot template with the `decide_bet()` function for you to implement

## Evaluation
Your solution will be evaluated by:
1. Running 1000 simulations of the game with your strategy
2. Measuring the average final money after each game
3. Calculating the success rate (percentage of games that end with more than 100 money)
4. Calulating the bankruptcy percentage

## Submission Requirements
1. Modify only the `decide_bet()` function in the `BettingBot` class
2. Submit your modified `betting_bot.py` file
3. Include a brief explanation of any patterns you discovered and your betting strategy

## Compilation Details
1. The `biased_coin_game.py` code is compiled on Python 3.10.12

## Benchmarks
While our primary focus is the approach you’ve taken, having some benchmark numbers certainly helps. Here are a few figures others have achieved:

=== Bot Performance over 10000 Games ===
Average final money: 229.33
Maximum final money: 5001.26
Minimum final money: 0.05
Success rate (ending with more than 100): 60.51%
Bankruptcy rate (ending with 0 money): 0.00%

=== Bot Performance over 10000 Games ===
Average final money: 421.58
Maximum final money: 10423.72
Minimum final money: 0.00
Success rate (ending with more than 100): 72.94%
Bankruptcy rate (ending with 0 money): 0.00%

=== Bot Performance over 10000 Games ===
Average final money: 133.19
Maximum final money: 319.81
Minimum final money: 46.63
Success rate (ending with more than 100): 85.36%
Bankruptcy rate (ending with 0 money): 0.00%

## Hints
- Analyze how recent outcomes might affect future probabilities
- Consider tracking both short-term and long-term patterns
- Look for cyclical patterns in the coin's behavior
- Think about optimal bet sizing strategies

## Getting Started
The provided default strategy in `decide_bet()` simply alternates between heads and tails with no understanding of the coin's bias. It will perform poorly. Your job is to create a smarter strategy that learns from the history of coin flips.

Good luck, and may the odds be ever in your favor!
