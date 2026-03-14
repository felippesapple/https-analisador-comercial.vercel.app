"""
Analytics Service
Provides data analysis capabilities for metrics and allocations
"""

from typing import List, Dict, Any, Optional, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from ..models.metrics import Metric, MetricsSummary


class AnalyticsService:
    """Service for data analytics and reporting"""

    @staticmethod
    def calculate_performance_metrics(actual_values: List[float],
                                      target_values: List[float]) -> Dict[str, Any]:
        """
        Calculate performance metrics comparing actual vs target

        Args:
            actual_values: List of actual values
            target_values: List of target values

        Returns:
            Dictionary with performance metrics
        """
        df = pd.DataFrame({
            'actual': actual_values,
            'target': target_values
        })

        df['variance'] = df['actual'] - df['target']
        df['variance_pct'] = (df['variance'] / df['target'] * 100).replace([np.inf, -np.inf], 0)
        df['achievement_rate'] = (df['actual'] / df['target'] * 100).replace([np.inf, -np.inf], 0)

        metrics = {
            'total_actual': df['actual'].sum(),
            'total_target': df['target'].sum(),
            'total_variance': df['variance'].sum(),
            'overall_achievement_rate': (df['actual'].sum() / df['target'].sum() * 100) if df['target'].sum() > 0 else 0,
            'average_achievement_rate': df['achievement_rate'].mean(),
            'median_achievement_rate': df['achievement_rate'].median(),
            'std_achievement_rate': df['achievement_rate'].std(),
            'entities_above_target': len(df[df['actual'] >= df['target']]),
            'entities_below_target': len(df[df['actual'] < df['target']]),
            'best_performer': {
                'index': int(df['achievement_rate'].idxmax()) if not df.empty else None,
                'achievement_rate': float(df['achievement_rate'].max()) if not df.empty else 0
            },
            'worst_performer': {
                'index': int(df['achievement_rate'].idxmin()) if not df.empty else None,
                'achievement_rate': float(df['achievement_rate'].min()) if not df.empty else 0
            }
        }

        return metrics

    @staticmethod
    def analyze_time_series(metrics: List[Dict[str, Any]],
                           value_column: str = 'value') -> Dict[str, Any]:
        """
        Analyze time series data for trends

        Args:
            metrics: List of metric dictionaries with timestamps
            value_column: Column name for values

        Returns:
            Time series analysis results
        """
        df = pd.DataFrame(metrics)

        if 'period_start' in df.columns:
            df['period_start'] = pd.to_datetime(df['period_start'])
            df = df.sort_values('period_start')

        values = df[value_column].values

        trend = 'stable'
        if len(values) > 1:
            slope = np.polyfit(range(len(values)), values, 1)[0]
            if slope > 0.05 * np.mean(values):
                trend = 'increasing'
            elif slope < -0.05 * np.mean(values):
                trend = 'decreasing'

        analysis = {
            'total_periods': len(df),
            'total_value': float(df[value_column].sum()),
            'average_value': float(df[value_column].mean()),
            'median_value': float(df[value_column].median()),
            'min_value': float(df[value_column].min()),
            'max_value': float(df[value_column].max()),
            'std_deviation': float(df[value_column].std()),
            'trend': trend,
            'growth_rate': float((values[-1] - values[0]) / values[0] * 100) if len(values) > 1 and values[0] != 0 else 0,
            'volatility': float(df[value_column].std() / df[value_column].mean() * 100) if df[value_column].mean() != 0 else 0
        }

        return analysis

    @staticmethod
    def calculate_distribution_metrics(values: List[float]) -> Dict[str, Any]:
        """
        Calculate distribution metrics for a dataset

        Args:
            values: List of numeric values

        Returns:
            Distribution metrics
        """
        arr = np.array(values)

        quartiles = np.percentile(arr, [25, 50, 75])

        distribution = {
            'mean': float(np.mean(arr)),
            'median': float(np.median(arr)),
            'mode': float(pd.Series(values).mode()[0]) if len(pd.Series(values).mode()) > 0 else None,
            'std_deviation': float(np.std(arr)),
            'variance': float(np.var(arr)),
            'min': float(np.min(arr)),
            'max': float(np.max(arr)),
            'range': float(np.max(arr) - np.min(arr)),
            'q1': float(quartiles[0]),
            'q2': float(quartiles[1]),
            'q3': float(quartiles[2]),
            'iqr': float(quartiles[2] - quartiles[0]),
            'skewness': float(pd.Series(values).skew()),
            'kurtosis': float(pd.Series(values).kurtosis()),
            'count': len(values),
            'sum': float(np.sum(arr))
        }

        return distribution

    @staticmethod
    def generate_allocation_report(allocations: List[Dict[str, Any]],
                                   actual_results: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Generate comprehensive report on allocations

        Args:
            allocations: List of allocation dictionaries
            actual_results: Optional actual performance results

        Returns:
            Comprehensive allocation report
        """
        df_alloc = pd.DataFrame(allocations)

        report = {
            'allocation_summary': {
                'total_entities': len(df_alloc),
                'total_allocated': float(df_alloc['allocated_value'].sum()),
                'average_allocation': float(df_alloc['allocated_value'].mean()),
                'allocation_distribution': AnalyticsService.calculate_distribution_metrics(
                    df_alloc['allocated_value'].tolist()
                )
            },
            'entity_breakdown': df_alloc[['entity_name', 'allocated_value', 'weight']].to_dict('records')
        }

        if actual_results:
            df_actual = pd.DataFrame(actual_results)
            df_merged = df_alloc.merge(
                df_actual,
                left_on='entity_id',
                right_on='entity_id',
                how='left',
                suffixes=('_allocated', '_actual')
            )

            performance = AnalyticsService.calculate_performance_metrics(
                df_merged['value'].fillna(0).tolist(),
                df_merged['allocated_value'].tolist()
            )

            report['performance_analysis'] = performance

        return report

    @staticmethod
    def identify_outliers(values: List[float], method: str = 'iqr') -> Dict[str, Any]:
        """
        Identify outliers in a dataset

        Args:
            values: List of numeric values
            method: Method to use ('iqr' or 'zscore')

        Returns:
            Outlier analysis results
        """
        arr = np.array(values)

        if method == 'iqr':
            q1, q3 = np.percentile(arr, [25, 75])
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            outliers = arr[(arr < lower_bound) | (arr > upper_bound)]
            outlier_indices = np.where((arr < lower_bound) | (arr > upper_bound))[0]

        else:  # zscore
            z_scores = np.abs((arr - np.mean(arr)) / np.std(arr))
            outliers = arr[z_scores > 3]
            outlier_indices = np.where(z_scores > 3)[0]

        result = {
            'method': method,
            'outliers_count': len(outliers),
            'outliers': outliers.tolist(),
            'outlier_indices': outlier_indices.tolist(),
            'outlier_percentage': len(outliers) / len(values) * 100 if len(values) > 0 else 0
        }

        if method == 'iqr':
            result['lower_bound'] = lower_bound
            result['upper_bound'] = upper_bound

        return result

    @staticmethod
    def correlation_analysis(data: Dict[str, List[float]]) -> Dict[str, Any]:
        """
        Perform correlation analysis on multiple variables

        Args:
            data: Dictionary of variable names to value lists

        Returns:
            Correlation analysis results
        """
        df = pd.DataFrame(data)
        correlation_matrix = df.corr()

        correlations = []
        columns = correlation_matrix.columns
        for i in range(len(columns)):
            for j in range(i + 1, len(columns)):
                correlations.append({
                    'variable_1': columns[i],
                    'variable_2': columns[j],
                    'correlation': float(correlation_matrix.iloc[i, j])
                })

        result = {
            'correlation_matrix': correlation_matrix.to_dict(),
            'correlations': sorted(correlations, key=lambda x: abs(x['correlation']), reverse=True),
            'strongest_correlation': max(correlations, key=lambda x: abs(x['correlation'])) if correlations else None,
            'weakest_correlation': min(correlations, key=lambda x: abs(x['correlation'])) if correlations else None
        }

        return result

    @staticmethod
    def forecast_simple(historical_values: List[float], periods: int = 3) -> Dict[str, Any]:
        """
        Simple forecasting using linear regression

        Args:
            historical_values: List of historical values
            periods: Number of periods to forecast

        Returns:
            Forecast results
        """
        if len(historical_values) < 2:
            raise ValueError("Need at least 2 historical values for forecasting")

        x = np.arange(len(historical_values))
        y = np.array(historical_values)

        coefficients = np.polyfit(x, y, 1)
        slope, intercept = coefficients

        future_x = np.arange(len(historical_values), len(historical_values) + periods)
        forecasted_values = slope * future_x + intercept

        forecast = {
            'historical_values': historical_values,
            'forecasted_values': forecasted_values.tolist(),
            'trend_slope': float(slope),
            'trend_intercept': float(intercept),
            'forecast_periods': periods,
            'confidence': 'simple_linear_model'
        }

        return forecast
