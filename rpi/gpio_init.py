"""
Smart Parking System - Centralized GPIO Initialization
Ensures GPIO.setmode() is called only once and handles errors properly.
"""
import logging

log = logging.getLogger(__name__)

GPIO_AVAILABLE = False
GPIO_MODE_SET = False
GPIO_ERROR = None

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except (ImportError, RuntimeError) as e:
    log.warning("RPi.GPIO not available: %s", e)


def init_gpio():
    """Initialize GPIO mode globally (call once at startup)."""
    global GPIO_MODE_SET, GPIO_ERROR, GPIO_AVAILABLE
    
    if not GPIO_AVAILABLE:
        log.warning("GPIO not available – running in simulation mode")
        return False
    
    if GPIO_MODE_SET:
        return True
    
    try:
        # Get current mode, only set if not already set
        current_mode = GPIO.getmode()
        if current_mode is None:
            GPIO.setmode(GPIO.BCM)
            log.info("✓ GPIO mode set to BCM")
        elif current_mode != GPIO.BCM:
            log.warning("GPIO already in %s mode (expected BCM)", current_mode)
        
        GPIO.setwarnings(False)
        GPIO_MODE_SET = True
        return True
    
    except Exception as e:
        GPIO_ERROR = str(e)
        log.error("GPIO initialization failed: %s", e)
        GPIO_AVAILABLE = False
        return False


def cleanup_gpio():
    """Clean up GPIO (call at shutdown)."""
    global GPIO_MODE_SET
    if GPIO_AVAILABLE and GPIO_MODE_SET:
        try:
            GPIO.cleanup()
            GPIO_MODE_SET = False
            log.info("✓ GPIO cleaned up")
        except Exception as e:
            log.error("GPIO cleanup error: %s", e)


def is_gpio_ready():
    """Check if GPIO is ready to use."""
    return GPIO_AVAILABLE and GPIO_MODE_SET
