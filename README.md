# Value Investing Toolkit

A comprehensive Python toolkit for portfolio analysis and investment simulation. This project provides tools to analyze historical stock performance, calculate risk metrics, and run Monte Carlo simulations to project future portfolio outcomes.

## Features

- **Monte Carlo Portfolio Simulator**: Run thousands of simulations to project portfolio performance over time
- **Historical Mean Returns Analysis**: Calculate and visualize annualized returns, CAGR, and return distributions
- **Volatility Analysis**: Comprehensive volatility metrics including VaR, CVaR, maximum drawdown, and rolling volatility
- **Combined Stock Parameter Calculator**: All-in-one tool to generate parameters for Monte Carlo simulations

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Tools Overview](#tools-overview)
  - [Monte Carlo Simulator](#1-monte-carlo-simulator)
  - [Mean Returns Calculator](#2-mean-returns-calculator)
  - [Volatility Calculator](#3-volatility-calculator)
  - [Stock Parameters Calculator](#4-stock-parameters-calculator)
- [Understanding the Outputs](#understanding-the-outputs)
- [Requirements](#requirements)
- [Examples](#examples)

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/value-investing.git
cd value-investing
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

The project uses the following key libraries:
- `yfinance` - Download historical stock data
- `pandas` - Data manipulation
- `numpy` - Numerical computations
- `matplotlib` & `seaborn` - Data visualization
- Additional dependencies for data processing and web scraping

## Quick Start

### Run a Default Simulation

The easiest way to get started is to run the default Monte Carlo simulation:

```bash
python monte_carlo.py
```

This will:
- Run a 10-year simulation for NVIDIA (NVDA)
- Simulate 10,000 different portfolio outcomes
- Generate comprehensive visualizations
- Save results to `default_portfolio_simulation.png`

### Analyze Your Own Stocks

To analyze your own portfolio, use the Stock Parameters Calculator:

```bash
python stock_params_calculator.py
```

This will analyze a default set of tech stocks and generate:
- Monte Carlo parameters (mean return and volatility)
- Detailed visualizations
- CSV export of all metrics

## Tools Overview

### 1. Monte Carlo Simulator

**File**: `monte_carlo.py`

Simulates thousands of possible portfolio outcomes based on historical stock parameters.

#### Basic Usage

```python
from monte_carlo import MonteCarloPortfolioSimulator
import matplotlib.pyplot as plt

# Create simulator with your portfolio
simulator = MonteCarloPortfolioSimulator(
    tickers=['AAPL', 'MSFT', 'GOOGL'],      # Your stock picks
    allocations=[0.4, 0.3, 0.3],            # Portfolio weights (must sum to 1.0)
    initial_investment=10000,                # Starting amount ($10,000)
    contribution_amount=500,                 # Monthly contribution ($500)
    contribution_frequency='monthly',        # 'monthly', 'biweekly', or 'yearly'
    years=10,                                # Simulation timeframe
    num_simulations=10000                    # Number of simulations
)

# Run the simulation
simulator.run_simulation()
simulator.print_summary()

# Generate visualizations
fig = simulator.plot_simulations()
plt.savefig('my_portfolio_simulation.png', dpi=150, bbox_inches='tight')
plt.show()
```

#### Advanced Options

```python
# Use custom stock parameters not in the default list
custom_params = {
    'CUSTOM': {
        'mean_return': 0.15,    # 15% annual return
        'volatility': 0.30      # 30% volatility
    }
}

simulator = MonteCarloPortfolioSimulator(
    tickers=['AAPL', 'CUSTOM'],
    allocations=[0.6, 0.4],
    custom_stock_params=custom_params,
    correlation=0.7,                    # Stock correlation (0-1)
    initial_investment=10000,
    contribution_amount=500,
    contribution_frequency='monthly',
    years=10,
    num_simulations=10000
)
```

#### Default Stock Parameters

The simulator includes pre-configured parameters for:
- **Individual Stocks**: NVDA, AAPL, MSFT, GOOGL, AMZN, TSLA
- **ETFs**: SPY, VOO, VTI, QQQ

### 2. Mean Returns Calculator

**File**: `mean_returns_calculator.py`

Downloads historical data and calculates comprehensive return metrics.

#### Usage

```python
from mean_returns_calculator import MeanReturnAnalyzer
import matplotlib.pyplot as plt

# Analyze historical returns
analyzer = MeanReturnAnalyzer(
    tickers=['AAPL', 'MSFT', 'GOOGL'],
    years=5  # Years of historical data
)

# Fetch data and calculate returns
analyzer.fetch_data()
analyzer.calculate_returns()
analyzer.print_summary()

# Generate visualizations
fig = analyzer.visualize()
plt.savefig('mean_returns_analysis.png', dpi=150, bbox_inches='tight')
plt.show()
```

#### What It Calculates

- **Daily Returns**: Mean, best day, worst day, positive days percentage
- **Annualized Returns**: Arithmetic mean, geometric mean, CAGR
- **Total Return**: Overall performance over the analysis period
- **Time-Series Analysis**: Monthly and yearly return breakdowns

#### Visualizations Include

1. Cumulative returns over time
2. Distribution of daily returns
3. Annualized returns comparison (arithmetic vs geometric vs CAGR)
4. Monthly returns heatmap
5. Yearly returns bar chart
6. Rolling 1-year annualized returns

### 3. Volatility Calculator

**File**: `volatility_calculator.py`

Calculates comprehensive volatility and risk metrics.

#### Usage

```python
from volatility_calculator import VolatilityAnalyzer
import matplotlib.pyplot as plt

# Analyze volatility
analyzer = VolatilityAnalyzer(
    tickers=['AAPL', 'MSFT', 'GOOGL'],
    years=5
)

analyzer.fetch_data()
analyzer.calculate_volatility()
analyzer.print_summary()

# Generate visualizations
fig = analyzer.visualize()
plt.savefig('volatility_analysis.png', dpi=150, bbox_inches='tight')
plt.show()
```

#### What It Calculates

- **Standard Volatility**: Daily and annualized
- **Downside Deviation**: Volatility of negative returns only
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Value at Risk (VaR)**: 95th and 99th percentile worst-case scenarios
- **Conditional VaR (CVaR)**: Expected loss in worst 5% of cases
- **Rolling Volatility**: 30-day, 90-day, and 252-day windows
- **Volatility of Volatility**: How stable the volatility itself is

#### Visualizations Include

1. Rolling 30-day volatility over time
2. Current rolling volatilities (30/90/252-day comparison)
3. Return distribution showing volatility spread
4. Volatility ranking across tickers
5. Historical drawdown chart
6. Maximum drawdown comparison
7. Value at Risk metrics (VaR and CVaR)
8. Volatility cone
9. Downside vs total volatility scatter plot

### 4. Stock Parameters Calculator

**File**: `stock_params_calculator.py`

**Most Important Tool**: Combines mean returns and volatility analysis to generate Monte Carlo simulation parameters.

#### Usage

```python
from stock_params_calculator import StockParameterCalculator

# Analyze stocks and get Monte Carlo parameters
calculator = StockParameterCalculator(
    tickers=['AAPL', 'MSFT', 'GOOGL', 'NVDA'],
    years=5
)

# Run complete analysis
calculator.calculate_all_parameters()
calculator.print_monte_carlo_parameters()

# Export results
calculator.export_to_csv('my_stock_parameters.csv')

# Generate all visualizations
calculator.create_visualizations()
```

#### Outputs

1. **Console Output**: Monte Carlo parameters formatted for easy copy-paste
2. **CSV Export**: All metrics in structured format
3. **Visualizations**:
   - `mean_returns_analysis.png` - Complete returns analysis
   - `volatility_analysis.png` - Complete volatility analysis

#### Metrics Calculated

- Mean return (CAGR)
- Annualized volatility
- Sharpe ratio
- Maximum drawdown
- Total return over period
- Risk classification (Low/Moderate/High/Very High)

## Understanding the Outputs

### Monte Carlo Simulation Results

The simulation generates comprehensive visualizations showing:

1. **Portfolio Growth Over Time**
   - 100 sample simulation paths
   - Percentile bands (10th, 25th, 50th, 75th, 90th)
   - Shows range of possible outcomes

2. **Final Value Distribution**
   - Histogram of all final portfolio values
   - Median and mean values highlighted
   - Shows probability distribution of outcomes

3. **Cumulative Probability**
   - What percentage of simulations result in each value
   - Key percentiles marked

4. **Returns Over Time**
   - Box plots showing return distribution at different time points
   - Shows how uncertainty increases over time

5. **Summary Statistics Table**
   - Total invested
   - Median/mean final values
   - Percentile outcomes
   - Best/worst cases
   - Probability of profit

### Key Metrics Explained

- **CAGR (Compound Annual Growth Rate)**: The most accurate measure of annualized return, recommended for Monte Carlo simulations
- **Volatility**: Annualized standard deviation of returns; higher = more risk
- **Sharpe Ratio**: Return per unit of risk (higher is better); above 1.0 is good
- **Maximum Drawdown**: Largest peak-to-trough decline; measures worst-case loss
- **VaR (Value at Risk)**: Expected worst-case daily loss at given confidence level
- **Percentiles**:
  - 50th percentile (median) = middle outcome
  - 90th percentile = optimistic scenario
  - 10th percentile = pessimistic scenario

## Requirements

See `requirements.txt` for full list. Key dependencies:

```txt
yfinance==1.0
pandas==2.3.3
numpy==2.4.0
matplotlib==3.10.8
seaborn==0.13.2
```

## Examples

### Example 1: Analyze a Single Stock

```python
from stock_params_calculator import StockParameterCalculator

# Analyze Apple stock
calculator = StockParameterCalculator(tickers=['AAPL'], years=10)
calculator.calculate_all_parameters()
calculator.print_monte_carlo_parameters()
```

### Example 2: Compare Tech vs Index Funds

```python
from mean_returns_calculator import MeanReturnAnalyzer
import matplotlib.pyplot as plt

# Compare individual tech stocks to S&P 500
analyzer = MeanReturnAnalyzer(
    tickers=['AAPL', 'MSFT', 'NVDA', 'SPY'],
    years=5
)
analyzer.fetch_data()
analyzer.calculate_returns()
analyzer.print_summary()
analyzer.visualize()
plt.show()
```

### Example 3: Retirement Portfolio Simulation

```python
from monte_carlo import MonteCarloPortfolioSimulator
import matplotlib.pyplot as plt

# 30-year retirement portfolio with monthly contributions
simulator = MonteCarloPortfolioSimulator(
    tickers=['VTI', 'SPY'],           # Total market + S&P 500
    allocations=[0.6, 0.4],           # 60/40 split
    initial_investment=50000,          # $50k starting
    contribution_amount=1000,          # $1k/month
    contribution_frequency='monthly',
    years=30,                          # 30-year horizon
    num_simulations=10000
)

simulator.run_simulation()
simulator.print_summary()

fig = simulator.plot_simulations()
plt.savefig('retirement_portfolio.png', dpi=150, bbox_inches='tight')
plt.show()
```

### Example 4: High-Risk Growth Portfolio

```python
from monte_carlo import MonteCarloPortfolioSimulator
import matplotlib.pyplot as plt

# Aggressive tech portfolio
simulator = MonteCarloPortfolioSimulator(
    tickers=['NVDA', 'TSLA', 'AMZN'],
    allocations=[0.4, 0.3, 0.3],
    initial_investment=25000,
    contribution_amount=1500,
    contribution_frequency='monthly',
    years=10,
    num_simulations=10000,
    correlation=0.6  # Tech stocks tend to correlate
)

simulator.run_simulation()
simulator.print_summary()
simulator.plot_simulations()
plt.show()
```

## Tips for Best Results

1. **Use 5+ Years of Data**: More historical data provides better parameter estimates
2. **CAGR for Returns**: Use CAGR (not arithmetic mean) for Monte Carlo simulations
3. **Consider Correlation**: Tech stocks often move together; adjust correlation parameter
4. **Run Many Simulations**: 10,000+ simulations provide stable results
5. **Check Multiple Metrics**: Don't rely only on median outcomes; check percentiles
6. **Update Regularly**: Stock parameters change over time; re-run analysis periodically

## Understanding Risk

- **Low Risk** (< 15% volatility): Blue-chip stocks, index funds
- **Moderate Risk** (15-25% volatility): Large-cap stocks, diversified portfolios
- **High Risk** (25-40% volatility): Growth stocks, individual tech stocks
- **Very High Risk** (> 40% volatility): Volatile growth stocks (e.g., TSLA)

## Limitations & Disclaimers

- **Not Financial Advice**: This toolkit is for educational and analytical purposes only
- **Historical Data**: Past performance does not guarantee future results
- **Simplified Model**: Assumes normal distribution of returns, which may not reflect reality
- **No Transaction Costs**: Simulations don't account for fees, taxes, or slippage
- **Correlation Assumption**: Uses constant correlation, which varies in real markets

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is open source and available for educational and personal use.

## Acknowledgments

- Stock data provided by [yfinance](https://github.com/ranaroussi/yfinance)
- Built with Python, NumPy, Pandas, and Matplotlib

---

**Happy Investing!** Remember to do your own research and consult with financial professionals before making investment decisions.
