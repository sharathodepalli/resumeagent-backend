"""
Error Handling and Recovery Module - Phase 4 Production Enhancement
"""
import logging
import time
from typing import Dict, Any, Optional, List, Callable
from functools import wraps
from enum import Enum


class ErrorSeverity(str, Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RecoveryStrategy(str, Enum):
    """Recovery strategy types"""
    RETRY = "retry"
    FALLBACK = "fallback"
    SKIP = "skip"
    FAIL = "fail"


class ErrorHandler:
    """Enhanced error handling with recovery strategies"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.error_counts = {}
        self.max_retries = 3
        self.retry_delay = 1.0
        
    def with_retry(self, max_retries: int = 3, delay: float = 1.0, 
                   exceptions: tuple = (Exception,)):
        """Decorator for retry logic"""
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        if attempt < max_retries:
                            self.logger.warning(
                                f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                                f"Retrying in {delay}s..."
                            )
                            time.sleep(delay)
                        else:
                            self.logger.error(
                                f"All {max_retries + 1} attempts failed for {func.__name__}: {e}"
                            )
                
                raise last_exception
            return wrapper
        return decorator
    
    def with_fallback(self, fallback_func: Callable, exceptions: tuple = (Exception,)):
        """Decorator for fallback logic"""
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    self.logger.warning(
                        f"Primary function {func.__name__} failed: {e}. "
                        f"Using fallback..."
                    )
                    return fallback_func(*args, **kwargs)
            return wrapper
        return decorator
    
    def handle_agent_error(self, agent_name: str, error: Exception, 
                          input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle agent-specific errors with appropriate recovery"""
        error_key = f"{agent_name}_{type(error).__name__}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        severity = self._assess_error_severity(error, self.error_counts[error_key])
        strategy = self._determine_recovery_strategy(agent_name, severity)
        
        self.logger.error(
            f"Agent {agent_name} error: {error} (Count: {self.error_counts[error_key]}, "
            f"Severity: {severity}, Strategy: {strategy})"
        )
        
        return {
            "status": "error",
            "error": str(error),
            "error_type": type(error).__name__,
            "severity": severity,
            "recovery_strategy": strategy,
            "retry_count": self.error_counts[error_key],
            "agent": agent_name
        }
    
    def _assess_error_severity(self, error: Exception, count: int) -> ErrorSeverity:
        """Assess error severity based on type and frequency"""
        if isinstance(error, (ConnectionError, TimeoutError)):
            return ErrorSeverity.MEDIUM if count < 3 else ErrorSeverity.HIGH
        elif isinstance(error, (ValueError, KeyError)):
            return ErrorSeverity.LOW if count < 5 else ErrorSeverity.MEDIUM
        elif isinstance(error, MemoryError):
            return ErrorSeverity.CRITICAL
        else:
            return ErrorSeverity.LOW if count < 3 else ErrorSeverity.MEDIUM
    
    def _determine_recovery_strategy(self, agent_name: str, 
                                   severity: ErrorSeverity) -> RecoveryStrategy:
        """Determine appropriate recovery strategy"""
        if severity == ErrorSeverity.CRITICAL:
            return RecoveryStrategy.FAIL
        elif severity == ErrorSeverity.HIGH:
            return RecoveryStrategy.FALLBACK
        elif severity == ErrorSeverity.MEDIUM:
            return RecoveryStrategy.RETRY
        else:
            return RecoveryStrategy.RETRY


class PerformanceMonitor:
    """Performance monitoring and optimization"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.metrics = {}
        self.thresholds = {
            "response_time": 30.0,  # seconds
            "memory_usage": 500.0,  # MB
            "success_rate": 0.95    # 95%
        }
    
    def record_metric(self, metric_name: str, value: float, context: str = ""):
        """Record a performance metric"""
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        
        self.metrics[metric_name].append({
            "value": value,
            "timestamp": time.time(),
            "context": context
        })
        
        # Keep only last 100 measurements
        if len(self.metrics[metric_name]) > 100:
            self.metrics[metric_name] = self.metrics[metric_name][-100:]
    
    def check_performance_health(self) -> Dict[str, Any]:
        """Check overall performance health"""
        health_report = {
            "status": "healthy",
            "issues": [],
            "recommendations": []
        }
        
        for metric_name, threshold in self.thresholds.items():
            if metric_name in self.metrics and self.metrics[metric_name]:
                recent_values = [m["value"] for m in self.metrics[metric_name][-10:]]
                avg_value = sum(recent_values) / len(recent_values)
                
                if metric_name == "success_rate":
                    if avg_value < threshold:
                        health_report["status"] = "degraded"
                        health_report["issues"].append(
                            f"Low success rate: {avg_value:.2%} (threshold: {threshold:.2%})"
                        )
                        health_report["recommendations"].append(
                            "Review error logs and consider fallback strategies"
                        )
                else:
                    if avg_value > threshold:
                        health_report["status"] = "degraded"
                        health_report["issues"].append(
                            f"High {metric_name}: {avg_value:.2f} (threshold: {threshold:.2f})"
                        )
                        health_report["recommendations"].append(
                            f"Optimize {metric_name} or consider scaling"
                        )
        
        return health_report
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary for all metrics"""
        summary = {}
        
        for metric_name, measurements in self.metrics.items():
            if measurements:
                values = [m["value"] for m in measurements]
                summary[metric_name] = {
                    "count": len(values),
                    "average": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                    "latest": values[-1] if values else 0
                }
        
        return summary


class CircuitBreaker:
    """Circuit breaker pattern for fault tolerance"""
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        self.logger = logging.getLogger(__name__)
    
    def call(self, func: Callable, *args, **kwargs):
        """Execute function with circuit breaker protection"""
        if self.state == "OPEN":
            if time.time() - self.last_failure_time < self.recovery_timeout:
                raise Exception("Circuit breaker is OPEN")
            else:
                self.state = "HALF_OPEN"
                self.logger.info("Circuit breaker moving to HALF_OPEN state")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
    
    def _on_success(self):
        """Handle successful execution"""
        self.failure_count = 0
        if self.state == "HALF_OPEN":
            self.state = "CLOSED"
            self.logger.info("Circuit breaker CLOSED after successful recovery")
    
    def _on_failure(self):
        """Handle failed execution"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            self.logger.warning(
                f"Circuit breaker OPEN after {self.failure_count} failures"
            )


class CacheManager:
    """Simple caching for performance optimization"""
    
    def __init__(self, max_size: int = 100, ttl: int = 3600):
        self.max_size = max_size
        self.ttl = ttl  # Time to live in seconds
        self.cache = {}
        self.access_times = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            # Check if expired
            if time.time() - self.access_times[key] > self.ttl:
                del self.cache[key]
                del self.access_times[key]
                return None
            
            # Update access time
            self.access_times[key] = time.time()
            return self.cache[key]
        
        return None
    
    def set(self, key: str, value: Any):
        """Set value in cache"""
        # Remove oldest entries if cache is full
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.access_times.keys(), 
                           key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        self.cache[key] = value
        self.access_times[key] = time.time()
    
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        self.access_times.clear()


# Global instances
error_handler = ErrorHandler()
performance_monitor = PerformanceMonitor()
cache_manager = CacheManager()
