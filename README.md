# Value Investing Toolkit

A comprehensive Python toolkit for portfolio analysis and investment simulation using Monte Carlo methods and historical stock data analysis.

## Technologies

This project is built with the following technologies:

- **Python 3.10+** - Core programming language
- **yfinance 1.0** - Historical stock data retrieval from Yahoo Finance
- **NumPy 2.4.0** - Numerical computations and array operations
- **Pandas 2.3.3** - Data manipulation and time series analysis
- **Matplotlib 3.10.8** - Data visualization and charting
- **Seaborn 0.13.2** - Statistical visualizations and enhanced plotting
- **BeautifulSoup4 4.14.3** - Web scraping support
- **Requests 2.32.5** - HTTP library for API calls

## Features

### 1. Monte Carlo Portfolio Simulator
Run thousands of simulations to project portfolio performance over time with:
- Multiple stock portfolio simulation
- Customizable initial investment and contribution schedules (monthly, biweekly, yearly)
- Percentile-based outcome analysis (10th, 25th, 50th, 75th, 90th)
- Comprehensive visualizations including growth paths, distribution histograms, and probability curves
- Support for custom correlation matrices between stocks

### 2. Historical Mean Returns Analysis
Calculate and visualize comprehensive return metrics:
- Daily, monthly, and annualized returns
- CAGR (Compound Annual Growth Rate) calculation
- Cumulative return tracking over time
- Return distribution analysis with statistical metrics
- Monthly and yearly return heatmaps
- Rolling 1-year annualized return trends

### 3. Volatility and Risk Analysis
Comprehensive risk assessment tools:
- Standard deviation and annualized volatility
- Downside deviation (volatility of negative returns only)
- Maximum drawdown analysis
- Value at Risk (VaR) at 95th and 99th percentiles
- Conditional VaR (CVaR) for tail risk assessment
- Rolling volatility windows (30-day, 90-day, 252-day)
- Volatility of volatility metrics

### 4. Stock Parameters Calculator
All-in-one tool combining returns and volatility analysis:
- Generates Monte Carlo simulation parameters automatically
- Calculates Sharpe ratios for risk-adjusted returns
- Exports results to CSV for further analysis
- Risk classification system (Low/Moderate/High/Very High)
- Pre-configured parameters for popular stocks and ETFs

## The Process

### How the Toolkit Works

#### 1. Data Collection
The toolkit uses `yfinance` to download historical stock price data from Yahoo Finance. You can specify the timeframe for analysis (typically 5-10 years for robust parameter estimation).

#### 2. Statistical Analysis
For each stock:
- **Returns Calculation**: Daily returns are computed from adjusted closing prices, then aggregated to calculate annualized metrics
- **Volatility Measurement**: Standard deviation of returns is calculated and annualized (multiplied by √252 for daily data)
- **Risk Metrics**: VaR, CVaR, and maximum drawdown are computed to assess downside risk
- **Performance Metrics**: CAGR and Sharpe ratio provide risk-adjusted performance measures

#### 3. Monte Carlo Simulation
The simulator uses the Geometric Brownian Motion model:
- Takes mean return (μ) and volatility (σ) as inputs
- Generates random price paths using: `S(t+1) = S(t) * exp((μ - σ²/2)Δt + σ√Δt * Z)`
  where Z is a random normal variable
- Runs thousands of simulations to capture the full probability distribution
- Accounts for regular contributions at specified intervals
- Considers correlation between stocks in multi-asset portfolios

#### 4. Visualization and Reporting
Results are presented through:
- Time series plots showing growth trajectories
- Distribution histograms for final values
- Percentile bands for confidence intervals
- Statistical summary tables with key metrics
- All visualizations are saved as high-resolution PNG files

## Running the Project

### Installation

#### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/value-investing.git
cd value-investing
```

#### Step 2: Create a Virtual Environment
```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Quick Start Examples

#### Run Default Monte Carlo Simulation
```bash
python monte_carlo.py
```
This runs a 10-year simulation for NVIDIA (NVDA) with 10,000 simulations and saves results to `default_portfolio_simulation.png`.

#### Analyze Stock Parameters
```bash
python stock_params_calculator.py
```
Analyzes a default set of tech stocks and generates Monte Carlo parameters, visualizations, and CSV export.

#### Custom Portfolio Simulation
```python
from monte_carlo import MonteCarloPortfolioSimulator
import matplotlib.pyplot as plt

# Create a diversified portfolio
simulator = MonteCarloPortfolioSimulator(
    tickers=['AAPL', 'MSFT', 'GOOGL'],
    allocations=[0.4, 0.3, 0.3],
    initial_investment=10000,
    contribution_amount=500,
    contribution_frequency='monthly',
    years=10,
    num_simulations=10000
)

simulator.run_simulation()
simulator.print_summary()

fig = simulator.plot_simulations()
plt.savefig('my_portfolio.png', dpi=150, bbox_inches='tight')
plt.show()
```

#### Analyze Historical Returns
```python
from mean_returns_calculator import MeanReturnAnalyzer
import matplotlib.pyplot as plt

analyzer = MeanReturnAnalyzer(
    tickers=['AAPL', 'MSFT', 'SPY'],
    years=5
)
analyzer.fetch_data()
analyzer.calculate_returns()
analyzer.print_summary()
analyzer.visualize()
plt.show()
```

#### Calculate Volatility Metrics
```python
from volatility_calculator import VolatilityAnalyzer
import matplotlib.pyplot as plt

analyzer = VolatilityAnalyzer(
    tickers=['NVDA', 'TSLA'],
    years=5
)
analyzer.fetch_data()
analyzer.calculate_volatility()
analyzer.print_summary()
analyzer.visualize()
plt.show()
```

### Command-Line Workflow

1. **Generate Parameters**: Run `stock_params_calculator.py` to analyze your stocks
2. **Copy Parameters**: Use the console output to get mean return and volatility values
3. **Run Simulation**: Use these parameters in `monte_carlo.py` for projections
4. **Analyze Results**: Review visualizations and statistical summaries

## Known Limitations and Potential Future Enhancements

### Current Limitations

1. **Normal Distribution Assumption**
   - Assumes stock returns follow a normal distribution
   - Real markets exhibit fat tails (more extreme events than normal distribution predicts)
   - Does not account for black swan events or market crashes

2. **Constant Volatility Assumption**
   - Volatility is assumed constant throughout the simulation period
   - Real market volatility clusters and changes over time
   - Does not model volatility regimes (low vs high volatility periods)

3. **Static Correlation**
   - Uses a constant correlation coefficient between stocks
   - Real correlations vary significantly during market stress
   - Does not capture correlation breakdown during crises

4. **No Transaction Costs**
   - Simulations do not account for:
     - Trading commissions
     - Bid-ask spreads
     - Tax implications
     - Slippage on large orders

5. **Historical Data Dependency**
   - Past performance does not guarantee future results
   - Market regimes change (e.g., low interest rate era vs rising rates)
   - Survivorship bias in historical data

6. **Single Currency**
   - Does not support multi-currency portfolios
   - No foreign exchange risk modeling

### Potential Future Enhancements

#### Near-Term Improvements
- [ ] Add support for tax-advantaged accounts (401k, IRA calculations)
- [ ] Include dividend reinvestment modeling
- [ ] Add inflation adjustment to future value projections
- [ ] Support for bonds and other asset classes
- [ ] Portfolio rebalancing simulation
- [ ] Transaction cost and fee modeling
- [ ] Export simulation data to Excel/CSV for custom analysis

#### Advanced Features
- [ ] **Dynamic Volatility Models**: Implement GARCH or stochastic volatility
- [ ] **Time-Varying Correlation**: Use DCC-GARCH for dynamic correlations
- [ ] **Regime Switching**: Model bull/bear market transitions
- [ ] **Fat-Tailed Distributions**: Use Student's t-distribution or empirical distributions
- [ ] **Machine Learning Integration**: Use ML for parameter estimation
- [ ] **Multi-Currency Support**: Add forex risk and international portfolios
- [ ] **Options and Derivatives**: Include options strategies in portfolios
- [ ] **Real-Time Data**: Integration with real-time market data feeds
- [ ] **Backtesting Engine**: Test historical portfolio strategies
- [ ] **Risk Parity Optimization**: Automated portfolio weight optimization
- [ ] **Scenario Analysis**: Stress testing under specific market scenarios
- [ ] **Web Interface**: Build a web dashboard for easier interaction
- [ ] **API Development**: REST API for integration with other tools

#### Data and Visualization
- [ ] Interactive plots using Plotly or Bokeh
- [ ] PDF report generation with automated analysis
- [ ] Comparison with benchmark indices
- [ ] Factor analysis (Fama-French, momentum, etc.)
- [ ] Sector and geographic diversification analysis

## Disclaimer

This toolkit is provided for **educational and analytical purposes only**. It is **not financial advice**.

- Past performance does not guarantee future results
- All investments carry risk, including potential loss of principal
- Monte Carlo simulations are models with inherent limitations
- Consult with qualified financial professionals before making investment decisions
- The authors assume no liability for investment decisions based on this tool

## Contributing

Contributions are welcome. Please submit pull requests or open issues for bugs and feature requests.

## License

This project is open source and available for educational and personal use.

## Acknowledgments

- Stock data provided by [yfinance](https://github.com/ranaroussi/yfinance)
- Built with Python, NumPy, Pandas, Matplotlib, and Seaborn
- Inspired by quantitative finance and portfolio theory

---

**Happy Investing!** Remember to do your own research and consult with financial professionals before making investment decisions.
