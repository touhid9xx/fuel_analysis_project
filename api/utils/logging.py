# api/utils/logging.py
import logging
import sys
from datetime import datetime
from pathlib import Path
import codecs

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from config import Config

class APILogger:
    """Custom logger for API with Windows encoding support"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(APILogger, cls).__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    
    def _setup_logger(self):
        """Setup logger configuration"""
        self.logger = logging.getLogger('OilPriceAPI')
        self.logger.setLevel(logging.DEBUG)
        
        # Create logs directory
        Config.LOG_DIR.mkdir(parents=True, exist_ok=True)
        
        # File handler with UTF-8 encoding
        log_file = Config.LOG_DIR / f'api_{datetime.now().strftime("%Y%m%d")}.log'
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler with ASCII-only for Windows compatibility
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_logger(self):
        """Get logger instance"""
        return self.logger

# Create a global logger instance
logger = APILogger().get_logger()

# Helper function to strip emojis for console output
def clean_message(msg):
    """Remove emojis for Windows console compatibility"""
    # This is a simple approach - remove common emoji ranges
    import re
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F700-\U0001F77F"  # alchemical symbols
        "\U0001F780-\U0001F7FF"  # Geometric Shapes Extended
        "\U0001F800-\U0001F8FF"  # Supplemental Arrows-C
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        "\U0001FA00-\U0001FA6F"  # Chess Symbols
        "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
        "\U00002702-\U000027B0"  # Dingbats
        "\U000024C2-\U0001F251"  # Enclosed characters
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub('', msg)

# Override info method to clean messages
original_info = logger.info
def safe_info(msg, *args, **kwargs):
    """Log info with emojis removed for console"""
    try:
        original_info(clean_message(msg), *args, **kwargs)
    except UnicodeEncodeError:
        # Fallback: encode with errors='replace'
        print(msg.encode('ascii', errors='replace').decode('ascii'))

logger.info = safe_info