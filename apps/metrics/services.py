# metrics/services.py
import inspect
from .registry import resolve_callable


def calculate_metric(metric, y_true, y_pred):
    """
    Works for:
      - plain functions: metric_fn(y_true, y_pred)
      - Keras Metric subclasses: instantiate, update_state, result()
    """
    target = resolve_callable(metric.realization)
    params = metric.params or {}

    if inspect.isclass(target):
        instance = target(**params)  # e.g. tf.keras.metrics.AUC(**params)
        instance.update_state(y_true, y_pred)
        result = instance.result()
        return result.numpy() if hasattr(result, "numpy") else result

    # plain callable/function
    return target(y_true, y_pred, **params)

def realize_metric(metric):
    """
    Returns the class of the given metric.
    """
    if metric.realization is None:
        return None
    target = resolve_callable(metric.realization)
    if target is None:
        return metric.realize()
    return target