"""
Combined Stock Analysis Tool

This tool combines both mean returns and volatility analysis to provide
complete statistics for Monte Carlo simulation parameters.
"""

import sys
import os

# Import the analyzers
from mean_returns_calculator import MeanReturnAnalyzer
from volatility_calculator import VolatilityAnalyzer

import matplotlib.pyplot as plt
import pandas as pd
from typing import List


class StockParameterCalculator:
    """
    Combined tool to calculate both mean returns and volatility for stocks.
    Outputs the exact parameters needed for Monte Carlo simulation.
    """
    
    def __init__(self, tickers: List[str], years: int = 5):
        """
        Initialize the parameter calculator.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock tickers to analyze
        years : int
            Number of years of historical data
        """
        self.tickers = tickers
        self.years = years
        self.mean_analyzer = None
        self.vol_analyzer = None
        self.parameters = None
        
    def calculate_all_parameters(self):
        """Calculate both mean returns and volatility."""
        print("\n" + "="*80)
        print("COMPLETE STOCK PARAMETER ANALYSIS".center(80))
        print("="*80)
        
        # Calculate mean returns
        print("\n[1/2] Calculating Mean Returns...")
        self.mean_analyzer = MeanReturnAnalyzer(self.tickers, self.years)
        self.mean_analyzer.fetch_data()
        self.mean_analyzer.calculate_returns()
        
        # Calculate volatility
        print("\n[2/2] Calculating Volatility...")
        self.vol_analyzer = VolatilityAnalyzer(self.tickers, self.years)
        # Use the same data to avoid re-downloading
        self.vol_analyzer.price_data = self.mean_analyzer.price_data
        self.vol_analyzer.calculate_volatility()
        
        # Combine parameters
        self.parameters = {}
        for ticker in self.tickers:
            self.parameters[ticker] = {
                'mean_return': self.mean_analyzer.statistics[ticker]['cagr'],
                'volatility': self.vol_analyzer.statistics[ticker]['annualized_volatility'],
                'max_drawdown': self.vol_analyzer.statistics[ticker]['max_drawdown'],
                'sharpe_ratio': self._calculate_sharpe(ticker),
                'total_return': self.mean_analyzer.statistics[ticker]['total_return']
            }
        
        print("\n✓ All parameters calculated successfully!")
        
    def _calculate_sharpe(self, ticker: str, risk_free_rate: float = 0.04) -> float:
        """Calculate Sharpe ratio."""
        mean_return = self.mean_analyzer.statistics[ticker]['cagr']
        volatility = self.vol_analyzer.statistics[ticker]['annualized_volatility']
        
        if volatility == 0:
            return 0
        
        return (mean_return - risk_free_rate) / volatility
    
    def print_monte_carlo_parameters(self):
        """Print parameters formatted for Monte Carlo simulation."""
        if self.parameters is None:
            self.calculate_all_parameters()
        
        print("\n" + "="*80)
        print("MONTE CARLO SIMULATION PARAMETERS".center(80))
        print("="*80)
        
        print("\n📋 Copy these parameters into your Monte Carlo simulator:\n")
        print("STOCK_PARAMS = {")
        for ticker in self.tickers:
            params = self.parameters[ticker]
            print(f"    '{ticker}': {{")
            print(f"        'mean_return': {params['mean_return']:.4f},  # {params['mean_return']*100:.2f}%")
            print(f"        'volatility': {params['volatility']:.4f}    # {params['volatility']*100:.2f}%")
            print(f"    }},")
        print("}")
        
        print("\n" + "="*80)
        print("\n📊 Detailed Summary:\n")
        
        # Create summary table
        summary_data = []
        for ticker in self.tickers:
            params = self.parameters[ticker]
            summary_data.append({
                'Ticker': ticker,
                'Mean Return (%)': f"{params['mean_return']*100:.2f}",
                'Volatility (%)': f"{params['volatility']*100:.2f}",
                'Sharpe Ratio': f"{params['sharpe_ratio']:.2f}",
                'Max Drawdown (%)': f"{params['max_drawdown']*100:.2f}",
                'Total Return (%)': f"{params['total_return']*100:.2f}"
            })
        
        df = pd.DataFrame(summary_data)
        print(df.to_string(index=False))
        print("\n" + "="*80)
        
        # Risk classification
        print("\n💡 Risk Classification:")
        for ticker in self.tickers:
            vol = self.parameters[ticker]['volatility'] * 100
            if vol < 15:
                risk = "Low Risk 🟢"
            elif vol < 25:
                risk = "Moderate Risk 🟡"
            elif vol < 40:
                risk = "High Risk 🟠"
            else:
                risk = "Very High Risk 🔴"
            print(f"  {ticker}: {risk} (Volatility: {vol:.1f}%)")
        
        print("\n" + "="*80)
    
    def export_to_csv(self, filename: str = "stock_parameters.csv"):
        """Export parameters to CSV file."""
        if self.parameters is None:
            self.calculate_all_parameters()
        
        data = []
        for ticker in self.tickers:
            params = self.parameters[ticker]
            data.append({
                'Ticker': ticker,
                'Mean_Return': params['mean_return'],
                'Volatility': params['volatility'],
                'Sharpe_Ratio': params['sharpe_ratio'],
                'Max_Drawdown': params['max_drawdown'],
                'Total_Return': params['total_return']
            })
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        print(f"\n✓ Parameters exported to '{filename}'")
    
    def create_visualizations(self):
        """Generate all visualizations."""
        if self.mean_analyzer is None or self.vol_analyzer is None:
            self.calculate_all_parameters()
        
        print("\n📊 Generating visualizations...")
        
        # Mean returns visualization
        print("  Creating mean returns analysis...")
        fig1 = self.mean_analyzer.visualize()
        plt.savefig('mean_returns_analysis.png', dpi=150, bbox_inches='tight')
        plt.close(fig1)
        
        # Volatility visualization
        print("  Creating volatility analysis...")
        fig2 = self.vol_analyzer.visualize()
        plt.savefig('volatility_analysis.png', dpi=150, bbox_inches='tight')
        plt.close(fig2)
        
        print("\n✓ Visualizations saved:")
        print("  - mean_returns_analysis.png")
        print("  - volatility_analysis.png")


def main():
    """Run the combined analysis."""
    print("\n" + "🚀 STOCK PARAMETER CALCULATOR FOR MONTE CARLO SIMULATION" + "\n")
    
    # Example usage with tech stocks
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'TSLA', 'B']
    years = 5
    
    print(f"Analyzing: {', '.join(tickers)}")
    print(f"Period: {years} years of historical data\n")
    
    calculator = StockParameterCalculator(tickers=tickers, years=years)
    
    # Calculate all parameters
    calculator.calculate_all_parameters()
    
    # Print Monte Carlo parameters
    calculator.print_monte_carlo_parameters()
    
    # Export to CSV
    calculator.export_to_csv()
    
    # Create visualizations
    calculator.create_visualizations()
    
    print("\n" + "="*80)
    print("✅ ANALYSIS COMPLETE!".center(80))
    print("="*80)
    print("\nYou now have:")
    print("  1. Monte Carlo parameters printed above")
    print("  2. stock_parameters.csv - CSV export of all parameters")
    print("  3. mean_returns_analysis.png - Mean returns visualizations")
    print("  4. volatility_analysis.png - Volatility visualizations")
    print("\nUse these parameters in your Monte Carlo simulator!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
