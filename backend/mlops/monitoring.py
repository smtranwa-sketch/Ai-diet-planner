"""
MLOps Monitoring and Logging System
Tracks AI service performance, inputs/outputs, and provides observability
"""

import logging
import json
import time
from datetime import datetime
from typing import Any, Dict, Optional
from functools import wraps
from enum import Enum

_LOGGER = logging.getLogger(__name__)


class MetricType(Enum):
    """Types of metrics we track."""
    LATENCY = "latency"
    REQUEST_COUNT = "request_count"
    ERROR_RATE = "error_rate"
    USER_SATISFACTION = "user_satisfaction"
    CACHE_HIT = "cache_hit"


class AILogger:
    """
    Centralized logging for AI operations.
    Logs all inputs, outputs, and performance metrics.
    """
    
    def __init__(self, log_file: str = "ai_operations.log"):
        self.log_file = log_file
        self._setup_logger()
    
    def _setup_logger(self):
        """Configure structured logging."""
        self.logger = logging.getLogger("ai_operations")
        self.logger.setLevel(logging.INFO)
        
        # File handler for persistent logs
        handler = logging.FileHandler(self.log_file)
        handler.setFormatter(
            logging.Formatter(
                '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": %(message)s}'
            )
        )
        self.logger.addHandler(handler)
    
    def log_ai_request(
        self,
        service_version: str,
        operation: str,
        user_id: Optional[str],
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        latency_ms: float,
        success: bool,
        error: Optional[str] = None
    ):
        """Log a complete AI operation with all context."""
        
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "service_version": service_version,
            "operation": operation,
            "user_id": user_id,
            "input": self._sanitize_input(input_data),
            "output_summary": self._summarize_output(output_data),
            "latency_ms": round(latency_ms, 2),
            "success": success,
            "error": error
        }
        
        self.logger.info(json.dumps(log_entry))
    
    def _sanitize_input(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove sensitive information from logs."""
        sanitized = data.copy()
        
        # Remove PII
        sensitive_fields = ["email", "password", "token", "api_key"]
        for field in sensitive_fields:
            if field in sanitized:
                sanitized[field] = "[REDACTED]"
        
        return sanitized
    
    def _summarize_output(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of output to avoid huge logs."""
        summary = {}
        
        for key, value in data.items():
            if isinstance(value, list):
                summary[key] = f"[List with {len(value)} items]"
            elif isinstance(value, dict):
                summary[key] = f"[Dict with {len(value)} keys]"
            elif isinstance(value, str) and len(value) > 200:
                summary[key] = value[:200] + "..."
            else:
                summary[key] = value
        
        return summary


class MetricsCollector:
    """
    Collects and aggregates performance metrics.
    In production, this would send to Prometheus, DataDog, etc.
    """
    
    def __init__(self):
        self.metrics = {
            "requests_total": 0,
            "errors_total": 0,
            "latency_sum": 0.0,
            "latency_count": 0,
            "by_version": {},
            "by_operation": {}
        }
    
    def record_request(
        self,
        version: str,
        operation: str,
        latency_ms: float,
        success: bool
    ):
        """Record a single request's metrics."""
        
        self.metrics["requests_total"] += 1
        self.metrics["latency_sum"] += latency_ms
        self.metrics["latency_count"] += 1
        
        if not success:
            self.metrics["errors_total"] += 1
        
        # Track by version
        if version not in self.metrics["by_version"]:
            self.metrics["by_version"][version] = {
                "requests": 0,
                "errors": 0,
                "latency_sum": 0.0
            }
        
        self.metrics["by_version"][version]["requests"] += 1
        self.metrics["by_version"][version]["latency_sum"] += latency_ms
        if not success:
            self.metrics["by_version"][version]["errors"] += 1
        
        # Track by operation
        if operation not in self.metrics["by_operation"]:
            self.metrics["by_operation"][operation] = {
                "requests": 0,
                "errors": 0,
                "latency_sum": 0.0
            }
        
        self.metrics["by_operation"][operation]["requests"] += 1
        self.metrics["by_operation"][operation]["latency_sum"] += latency_ms
        if not success:
            self.metrics["by_operation"][operation]["errors"] += 1
    
    def get_summary(self) -> Dict[str, Any]:
        """Get aggregated metrics summary."""
        
        avg_latency = (
            self.metrics["latency_sum"] / self.metrics["latency_count"]
            if self.metrics["latency_count"] > 0
            else 0
        )
        
        error_rate = (
            (self.metrics["errors_total"] / self.metrics["requests_total"] * 100)
            if self.metrics["requests_total"] > 0
            else 0
        )
        
        return {
            "total_requests": self.metrics["requests_total"],
            "total_errors": self.metrics["errors_total"],
            "error_rate_percent": round(error_rate, 2),
            "average_latency_ms": round(avg_latency, 2),
            "by_version": self._summarize_by_category(self.metrics["by_version"]),
            "by_operation": self._summarize_by_category(self.metrics["by_operation"])
        }
    
    def _summarize_by_category(self, data: Dict) -> Dict:
        """Summarize metrics for a category."""
        summary = {}
        
        for key, metrics in data.items():
            avg_latency = (
                metrics["latency_sum"] / metrics["requests"]
                if metrics["requests"] > 0
                else 0
            )
            
            error_rate = (
                (metrics["errors"] / metrics["requests"] * 100)
                if metrics["requests"] > 0
                else 0
            )
            
            summary[key] = {
                "requests": metrics["requests"],
                "avg_latency_ms": round(avg_latency, 2),
                "error_rate_percent": round(error_rate, 2)
            }
        
        return summary
    
    def reset(self):
        """Reset all metrics (useful for testing or periodic resets)."""
        self.__init__()


# Global instances
_ai_logger = AILogger()
_metrics_collector = MetricsCollector()


def get_ai_logger() -> AILogger:
    """Get the global AI logger instance."""
    return _ai_logger


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    return _metrics_collector


def monitor_ai_operation(operation_name: str):
    """
    Decorator to automatically monitor AI operations.
    Logs inputs, outputs, timing, and errors.
    
    Usage:
        @monitor_ai_operation("generate_diet_plan")
        async def generate_diet_plan(user, foods):
            ...
    """
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            error_msg = None
            output = {}
            
            try:
                # Execute the function
                output = await func(*args, **kwargs)
                return output
            
            except Exception as e:
                success = False
                error_msg = str(e)
                _LOGGER.error(f"AI operation {operation_name} failed: {e}")
                raise
            
            finally:
                # Calculate latency
                latency_ms = (time.time() - start_time) * 1000
                
                # Extract context
                service_version = getattr(args[0], 'version', 'unknown') if args else 'unknown'
                user_id = None
                
                # Try to extract user_id from args
                for arg in args:
                    if hasattr(arg, 'id'):
                        user_id = str(arg.id)
                        break
                
                # Log the operation
                _ai_logger.log_ai_request(
                    service_version=service_version,
                    operation=operation_name,
                    user_id=user_id,
                    input_data={"args_count": len(args), "kwargs_keys": list(kwargs.keys())},
                    output_data=output if isinstance(output, dict) else {},
                    latency_ms=latency_ms,
                    success=success,
                    error=error_msg
                )
                
                # Record metrics
                _metrics_collector.record_request(
                    version=service_version,
                    operation=operation_name,
                    latency_ms=latency_ms,
                    success=success
                )
        
        return wrapper
    return decorator


class PerformanceMonitor:
    """
    Context manager for monitoring specific code blocks.
    
    Usage:
        async with PerformanceMonitor("database_query"):
            result = await collection.find_one(...)
    """
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        latency_ms = (time.time() - self.start_time) * 1000
        
        _LOGGER.info(
            f"Performance: {self.operation_name} took {latency_ms:.2f}ms"
        )
        
        return False  # Don't suppress exceptions


class FeedbackCollector:
    """
    Collects user feedback on AI recommendations.
    Essential for retraining and improving models.
    """
    
    def __init__(self):
        self.feedback_storage = []  # In production: database or message queue
    
    def record_feedback(
        self,
        user_id: str,
        operation: str,
        service_version: str,
        rating: int,
        feedback_text: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Record user feedback on AI output.
        
        Args:
            user_id: User who provided feedback
            operation: Which AI operation (diet_plan, substitution, etc.)
            service_version: Which AI version produced the result
            rating: 1-5 star rating
            feedback_text: Optional text feedback
            metadata: Additional context (what was recommended, etc.)
        """
        
        feedback_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "operation": operation,
            "service_version": service_version,
            "rating": rating,
            "feedback_text": feedback_text,
            "metadata": metadata or {}
        }
        
        self.feedback_storage.append(feedback_entry)
        
        _LOGGER.info(f"Feedback received: {operation} - Rating: {rating}/5")
    
    def get_average_rating(self, operation: Optional[str] = None) -> float:
        """Get average rating, optionally filtered by operation."""
        
        if not self.feedback_storage:
            return 0.0
        
        if operation:
            ratings = [
                f["rating"] for f in self.feedback_storage
                if f["operation"] == operation
            ]
        else:
            ratings = [f["rating"] for f in self.feedback_storage]
        
        return sum(ratings) / len(ratings) if ratings else 0.0
    
    def export_for_analysis(self) -> list:
        """Export feedback data for analysis/retraining."""
        return self.feedback_storage.copy()


# Global feedback collector
_feedback_collector = FeedbackCollector()


def get_feedback_collector() -> FeedbackCollector:
    """Get the global feedback collector instance."""
    return _feedback_collector
