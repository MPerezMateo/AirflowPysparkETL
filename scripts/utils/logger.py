import logging
import functools
import os
import socket

def getTaskLogger(name=None, level=logging.INFO):
    # 'airflow.task' is the magic string Airflow uses to capture logs
    logger = logging.getLogger("airflow.task")
    
    # Airflow usually sets the level, but we can ensure it's at least INFO
    logger.setLevel(level)
    
    # We remove the FileHandler logic entirely to avoid PermissionError
    # Airflow already has its own handlers configured to show logs in the UI
    return logger

# Wrapper for the decorator
def spark_log_event(log="mainLogs.log"):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # We don't need the filename anymore, Airflow handles the destination
            logger = getTaskLogger()
            
            worker_name = socket.gethostname()
            pid = os.getpid()
            
            logger.info(f"--- STARTING: {func.__name__} | Worker: {worker_name} | PID: {pid} ---")
            
            # Inject logger into the function as you had before
            kwargs['logger'] = logger
            
            try:
                result = func(*args, **kwargs)
                logger.info(f"--- FINISHED: {func.__name__} ---")
                return result
            except Exception as e:
                # Still log the error to the same Airflow logger
                logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
                raise
        return wrapper
    return decorator