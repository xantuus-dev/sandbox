"""Metrics collection and reporting."""

from typing import Any, Dict
from collections import defaultdict
from datetime import datetime


class MetricsCollector:
    """Collector for platform metrics."""

    def __init__(self) -> None:
        """Initialize metrics collector."""
        self._metrics: Dict[str, list] = defaultdict(list)

    def record(
        self,
        metric_name: str,
        value: float,
        labels: Dict[str, str] = None,
    ) -> None:
        """Record a metric.

        Args:
            metric_name: Name of the metric
            value: Metric value
            labels: Optional labels
        """
        self._metrics[metric_name].append({
            "value": value,
            "timestamp": datetime.now().isoformat(),
            "labels": labels or {},
        })

    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary.

        Returns:
            Summary of all metrics
        """
        summary = {}
        for metric_name, values in self._metrics.items():
            if values:
                numeric_values = [v["value"] for v in values]
                summary[metric_name] = {
                    "count": len(values),
                    "mean": sum(numeric_values) / len(numeric_values),
                    "min": min(numeric_values),
                    "max": max(numeric_values),
                    "latest": values[-1],
                }
        return summary

    def clear(self) -> None:
        """Clear all metrics."""
        self._metrics.clear()


# Global metrics collector
_metrics_collector = MetricsCollector()


def record_metric(
    metric_name: str,
    value: float,
    labels: Dict[str, str] = None,
) -> None:
    """Record a metric.

    Args:
        metric_name: Name of the metric
        value: Metric value
        labels: Optional labels
    """
    _metrics_collector.record(metric_name, value, labels)


def get_metrics_summary() -> Dict[str, Any]:
    """Get metrics summary.

    Returns:
        Summary of all metrics
    """
    return _metrics_collector.get_summary()
