import requests
from django.conf import settings
from django.core.cache import cache
from rest_framework.exceptions import APIException
import hashlib
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class PartoCRSException(APIException):
    status_code = 503
    default_detail = 'PartoCRS service temporarily unavailable.'

class PartoCRSClient:
    def __init__(self):
        self.base_url = settings.PARTOCRS_API_URL
        self.api_key = settings.PARTOCRS_API_KEY
        self.timeout = settings.PARTOCRS_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make HTTP request with error handling"""
        try:
            response = self.session.request(
                method,
                f"{self.base_url}{endpoint}",
                timeout=self.timeout,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise PartoCRSException(detail=str(e))
    
    def _get_cache_key(self, prefix: str, params: Dict) -> str:
        """Generate cache key from parameters"""
        params_str = json.dumps(params, sort_keys=True)
        params_hash = hashlib.md5(params_str.encode()).hexdigest()
        return f"partocrs:{prefix}:{params_hash}"
    
    def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        children: int = 0,
        infants: int = 0,
        cabin_class: str = 'ECONOMY'
    ) -> Dict:
        """Search for flights with caching"""
        
        params = {
            'origin': origin,
            'destination': destination,
            'departureDate': departure_date.strftime('%Y-%m-%d'),
            'adults': adults,
            'children': children,
            'infants': infants,
            'cabinClass': cabin_class
        }
        
        if return_date:
            params['returnDate'] = return_date.strftime('%Y-%m-%d')
        
        # Check cache first
        cache_key = self._get_cache_key('flight_search', params)
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        # Make API request
        result = self._make_request('POST', '/flights/search', json=params)
        
        # Cache for 5 minutes
        cache.set(cache_key, result, 300)
        
        return result
    
    def get_flight_details(self, flight_id: str) -> Dict:
        """Get detailed flight information"""
        cache_key = f"partocrs:flight:{flight_id}"
        cached_result = cache.get(cache_key)
        
        if cached_result:
            return cached_result
        
        result = self._make_request('GET', f'/flights/{flight_id}')
        cache.set(cache_key, result, 600)  # Cache for 10 minutes
        
        return result
    
    def check_availability(self, flight_id: str, params: Dict) -> Dict:
        """Check real-time availability and pricing"""
        return self._make_request('POST', f'/flights/{flight_id}/availability', json=params)
    
    def create_booking(self, booking_data: Dict) -> Dict:
        """Create a new booking"""
        return self._make_request('POST', '/bookings', json=booking_data)
    
    def confirm_booking(self, booking_id: str, payment_data: Dict) -> Dict:
        """Confirm booking with payment"""
        return self._make_request('POST', f'/bookings/{booking_id}/confirm', json=payment_data)
    
    def cancel_booking(self, booking_id: str) -> Dict:
        """Cancel a booking"""
        return self._make_request('POST', f'/bookings/{booking_id}/cancel')