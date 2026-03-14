import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(log_dir="logs"):
    """Set up the logging configuration with file and console handlers."""
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    log_file = os.path.join(log_dir, 'trading_bot.log')
    
    logger = logging.getLogger('trading_bot')
    logger.setLevel(logging.DEBUG)
    
    # Check if handlers are already configured to avoid duplicate logs in some execution frameworks
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # File Handler (DEBUG level) catches everything including requests/responses
        file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=2)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Console Handler (INFO level) for clean CLI output
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
    return logger

logger = setup_logging()
