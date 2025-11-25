import time
import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging
import hashlib
import json

logger = logging.getLogger(__name__)

class HotelAPIClient:
    """PartoCRS Hotel API Client"""
    
    def __init__(self):
        self.base_url = settings.PARTOCRS_API_URL
        self.api_key = settings.PARTOCRS_API_KEY
        self.timeout = settings.PARTOCRS_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make HTTP request with retry logic"""
        max_retries = 3
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = self.session.request(
                    method,
                    f"{self.base_url}{endpoint}",
                    timeout=self.timeout,
                    **kwargs
                )
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 429:  # Rate limited
                    time.sleep(retry_delay * (attempt + 1))
                    continue
                else:
                    response.raise_for_status()
                    
            except requests.exceptions.Timeout:
                logger.error(f"Timeout on attempt {attempt + 1} for {endpoint}")
                if attempt == max_retries - 1:
                    raise
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {str(e)}")
                raise
        
        raise Exception(f"Max retries exceeded for {endpoint}")
    
    def _get_cache_key(self, prefix: str, params: Dict) -> str:
        """Generate cache key from parameters"""
        params_str = json.dumps(params, sort_keys=True)
        params_hash = hashlib.md5(params_str.encode()).hexdigest()
        return f"hotel:{prefix}:{params_hash}"
    
    def search_hotels(
        self,
        destination_id: str,
        check_in: datetime,
        check_out: datetime,
        rooms: List[Dict[str, int]],
        nationality: str = 'IR',
        currency: str = 'IRR'
    ) -> Dict:
        """
        Search for hotels
        
        Args:
            destination_id: City or region ID
            check_in: Check-in date
            check_out: Check-out date
            rooms: List of room requirements [{"adults": 2, "children": 0}]
            nationality: Guest nationality
            currency: Preferred currency
        """
        
        params = {
            'destinationId': destination_id,
            'checkIn': check_in.strftime('%Y-%m-%d'),
            'checkOut': check_out.strftime('%Y-%m-%d'),
            'rooms': rooms,
            'nationality': nationality,
            'currency': currency
        }
        
        # Check cache
        cache_key = self._get_cache_key('search', params)
        cached_result = cache.get(cache_key)
        if cached_result:
            logger.info(f"Hotel search cache hit for {destination_id}")
            return cached_result
        
        # API call
        logger.info(f"Searching hotels for {destination_id} from {check_in} to {check_out}")
        result = self._make_request('POST', '/hotels/search', json=params)
        
        # Process and cache results
        processed_result = self._process_search_results(result)
        cache.set(cache_key, processed_result, 300)  # Cache for 5 minutes
        
        return processed_result
    
    def get_hotel_details(self, hotel_id: str, language: str = 'en') -> Dict:
        """Get detailed hotel information"""
        
        cache_key = f"hotel:details:{hotel_id}:{language}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        result = self._make_request(
            'GET',
            f'/hotels/{hotel_id}',
            params={'language': language}
        )
        
        # Cache for 1 hour
        cache.set(cache_key, result, 3600)
        return result
    
    def get_room_availability(
        self,
        hotel_id: str,
        check_in: datetime,
        check_out: datetime,
        rooms: List[Dict[str, int]]
    ) -> Dict:
        """Get real-time room availability and rates"""
        
        params = {
            'hotelId': hotel_id,
            'checkIn': check_in.strftime('%Y-%m-%d'),
            'checkOut': check_out.strftime('%Y-%m-%d'),
            'rooms': rooms
        }
        
        # Shorter cache for availability (1 minute)
        cache_key = self._get_cache_key('availability', params)
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        result = self._make_request('POST', f'/hotels/{hotel_id}/availability', json=params)
        cache.set(cache_key, result, 60)
        
        return result
    
    def create_booking(self, booking_data: Dict) -> Dict:
        """Create hotel booking"""
        
        logger.info(f"Creating hotel booking for hotel {booking_data.get('hotelId')}")
        
        required_fields = ['hotelId', 'roomTypeId', 'checkIn', 'checkOut', 'guests', 'holder']
        for field in required_fields:
            if field not in booking_data:
                raise ValueError(f"Missing required field: {field}")
        
        result = self._make_request('POST', '/hotels/bookings', json=booking_data)
        
        logger.info(f"Booking created with reference: {result.get('bookingReference')}")
        return result
    
    def confirm_booking(self, booking_reference: str, payment_data: Dict) -> Dict:
        """Confirm hotel booking with payment"""
        
        result = self._make_request(
            'POST',
            f'/hotels/bookings/{booking_reference}/confirm',
            json=payment_data
        )
        
        return result
    
    def cancel_booking(self, booking_reference: str, reason: str = '') -> Dict:
        """Cancel hotel booking"""
        
        result = self._make_request(
            'POST',
            f'/hotels/bookings/{booking_reference}/cancel',
            json={'reason': reason}
        )
        
        return result
    
    def get_booking_details(self, booking_reference: str) -> Dict:
        """Get booking details"""
        
        result = self._make_request(
            'GET',
            f'/hotels/bookings/{booking_reference}'
        )
        
        return result
    
    def _process_search_results(self, raw_results: Dict) -> Dict:
        """Process and format search results"""
        
        processed_hotels = []
        
        for hotel in raw_results.get('hotels', []):
            processed_hotel = {
                'id': hotel['id'],
                'name': hotel['name'],
                'stars': hotel.get('starRating'),
                'location': {
                    'address': hotel.get('address'),
                    'latitude': hotel.get('latitude'),
                    'longitude': hotel.get('longitude'),
                },
                'images': hotel.get('images', []),
                'amenities': hotel.get('amenities', []),
                'rooms': [],
                'minPrice': None,
                'currency': hotel.get('currency', 'IRR'),
            }
            
            # Process room types
            for room in hotel.get('rooms', []):
                processed_room = {
                    'id': room['id'],
                    'name': room['name'],
                    'maxOccupancy': room.get('maxOccupancy'),
                    'price': room.get('totalPrice'),
                    'originalPrice': room.get('originalPrice'),
                    'breakfast': room.get('breakfast', False),
                    'cancellation': room.get('cancellationPolicy'),
                    'available': room.get('availableRooms', 0),
                }
                processed_hotel['rooms'].append(processed_room)
                
                # Track minimum price
                if processed_hotel['minPrice'] is None or room['totalPrice'] < processed_hotel['minPrice']:
                    processed_hotel['minPrice'] = room['totalPrice']
            
            processed_hotels.append(processed_hotel)
        
        return {
            'hotels': processed_hotels,
            'total': len(processed_hotels),
            'searchId': raw_results.get('searchId'),
            'currency': raw_results.get('currency', 'IRR'),
        }
    