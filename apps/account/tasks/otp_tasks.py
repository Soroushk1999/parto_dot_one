from celery import shared_task
from celery.utils.log import get_task_logger
from typing import Dict, Optional
import random
import string
from django.utils import timezone

from utility.redis import RedisService


logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def generate_and_store_otp(self, phone_number: str, 
                          otp_length: int = 6,
                          ttl: int = 300) -> Dict:
    """
    Generate and store OTP in Redis.
    
    Args:
        phone_number: User's phone number
        otp_length: Length of OTP (default: 6)
        ttl: OTP expiration in seconds (default: 300 = 5 minutes)
    
    Returns:
        Dict with status and OTP
    """
    try:
        redis = RedisService()
        
        # Generate OTP
        otp = ''.join(random.choices(string.digits, k=otp_length))
        
        # Keys
        otp_key = f"otp:{phone_number}"
        attempts_key = f"otp:attempts:{phone_number}"
        
        # Store OTP with TTL
        stored = redis.set(otp_key, otp, ttl=ttl)
        
        # Reset attempts counter with same TTL
        redis.set(attempts_key, "0", ttl=ttl)
        
        if stored:
            logger.info(f"OTP generated for {phone_number}")
            return {
                'success': True,
                'phone_number': phone_number,
                'otp': otp,  # In production, send via SMS instead of returning
                'expires_in': ttl
            }
        else:
            raise Exception("Failed to store OTP in Redis")
            
    except Exception as exc:
        logger.error(f"Failed to generate OTP for {phone_number}: {exc}")
        self.retry(exc=exc)


@shared_task(bind=True, max_retries=2, default_retry_delay=2)
def verify_otp(self, phone_number: str, otp: str, 
               max_attempts: int = 3) -> Dict:
    """
    Verify OTP from Redis.
    
    Args:
        phone_number: User's phone number
        otp: OTP to verify
        max_attempts: Maximum verification attempts (default: 3)
    
    Returns:
        Dict with verification result
    """
    try:
        redis = RedisService()
        
        # Keys
        otp_key = f"otp:{phone_number}"
        attempts_key = f"otp:attempts:{phone_number}"
        
        # Check and increment attempts
        current_attempts = redis.incr(attempts_key)
        
        # Check if max attempts exceeded
        if current_attempts > max_attempts:
            redis.delete(otp_key, attempts_key)
            logger.warning(f"Max OTP attempts exceeded for {phone_number}")
            
            return {
                'success': False,
                'error': 'max_attempts_exceeded',
                'message': 'Maximum verification attempts exceeded. Please request a new OTP.'
            }
        
        # Get stored OTP
        stored_otp = redis.get(otp_key)
        
        # Check if OTP exists
        if not stored_otp:
            logger.info(f"OTP not found or expired for {phone_number}")
            return {
                'success': False,
                'error': 'otp_expired',
                'message': 'OTP expired or not found. Please request a new OTP.'
            }
        
        # Verify OTP
        if stored_otp == otp:
            # Success - delete OTP and attempts
            redis.delete(otp_key, attempts_key)
            logger.info(f"OTP verified successfully for {phone_number}")
            
            return {
                'success': True,
                'phone_number': phone_number,
                'message': 'OTP verified successfully'
            }
        else:
            # Invalid OTP
            remaining_attempts = max_attempts - current_attempts
            logger.info(f"Invalid OTP for {phone_number}. Attempts remaining: {remaining_attempts}")
            
            return {
                'success': False,
                'error': 'invalid_otp',
                'message': f'Invalid OTP. {remaining_attempts} attempts remaining.',
                'attempts_remaining': remaining_attempts
            }
            
    except Exception as exc:
        logger.error(f"Failed to verify OTP for {phone_number}: {exc}")
        self.retry(exc=exc)


@shared_task
def resend_otp(phone_number: str, cooldown: int = 60) -> Dict:
    """
    Resend OTP with cooldown check.
    
    Args:
        phone_number: User's phone number
        cooldown: Minimum seconds between OTP requests (default: 60)
    
    Returns:
        Dict with operation result
    """
    try:
        redis = RedisService()
        
        # Check cooldown
        cooldown_key = f"otp:cooldown:{phone_number}"
        
        if redis.get(cooldown_key):
            return {
                'success': False,
                'error': 'cooldown_active',
                'message': f'Please wait before requesting a new OTP.'
            }
        
        # Set cooldown
        redis.set(cooldown_key, "1", ttl=cooldown)
        
        # Generate new OTP
        result = generate_and_store_otp.apply_async(args=[phone_number])
        
        return {
            'success': True,
            'message': 'New OTP has been sent',
            'task_id': result.id
        }
        
    except Exception as exc:
        logger.error(f"Failed to resend OTP for {phone_number}: {exc}")
        return {
            'success': False,
            'error': 'system_error',
            'message': 'Failed to resend OTP. Please try again.'
        }


@shared_task
def cleanup_expired_otps() -> Dict:
    """
    Periodic task to clean up expired OTP-related keys.
    This is optional as Redis handles TTL, but good for monitoring.
    """
    try:
        redis = RedisService()
        cleaned = 0
        
        # This is just for logging/monitoring
        # Redis automatically removes expired keys
        
        logger.info(f"OTP cleanup task completed")
        
        return {
            'success': True,
            'message': 'Cleanup completed'
        }
        
    except Exception as exc:
        logger.error(f"Failed to cleanup OTPs: {exc}")
        return {
            'success': False,
            'error': str(exc)
        }