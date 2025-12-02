import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import time

class Dynamics365Client:
    """
    Microsoft Dynamics 365 API Client
    
    This class provides methods to interact with the Microsoft Dynamics 365 API
    using OAuth 2.0 client credentials flow.
    """
    
    def __init__(self, tenant_id: str, client_id: str, client_secret: str, 
                 token_url: str, resource_url: str, api_base_url: str):
        """
        Initialize the Dynamics 365 client.
        
        Args:
            tenant_id: Azure AD tenant ID
            client_id: Azure AD application client ID
            client_secret: Azure AD application client secret
            token_url: OAuth token endpoint URL
            resource_url: Dynamics 365 resource URL
            api_base_url: Dynamics 365 API base URL
        """
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_url = token_url
        self.resource_url = resource_url
        self.api_base_url = api_base_url.rstrip('/')
        
        # Token management
        self.access_token = None
        self.token_expires_at = None
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Session for HTTP requests
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json'
        })
    
    def _get_access_token(self) -> str:
        """
        Get an access token using client credentials flow.
        
        Returns:
            Access token string
        """
        # Check if we have a valid token
        if (self.access_token and self.token_expires_at and 
            datetime.now() < self.token_expires_at - timedelta(minutes=5)):
            return self.access_token
        
        self.logger.info("Getting new access token...")
        
        # Determine if this is v2.0 endpoint
        is_v2_endpoint = '/v2.0/' in self.token_url
        
        if is_v2_endpoint:
            # v2.0 endpoint requires different parameters
            token_data = {
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'scope': f'{self.resource_url}/.default'
            }
        else:
            # v1.0 endpoint
            token_data = {
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'resource': self.resource_url
            }
        
        try:
            # For token requests, we need to send form data, not JSON
            response = self.session.post(self.token_url, data=token_data, headers={
                'Content-Type': 'application/x-www-form-urlencoded'
            })
            response.raise_for_status()
            
            token_response = response.json()
            self.access_token = token_response['access_token']
            
            # Calculate expiration time
            expires_in = token_response.get('expires_in', 3600)  # Default to 1 hour
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
            
            # Authorization header is now set per request in _make_request
            
            self.logger.info("Successfully obtained access token")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to get access token: {e}")
            if hasattr(e, 'response') and e.response is not None:
                self.logger.error(f"Response status: {e.response.status_code}")
                self.logger.error(f"Response body: {e.response.text}")
            raise Exception(f"Authentication failed: {e}")
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, 
                     params: Optional[Dict] = None) -> Dict:
        """
        Make an authenticated request to the Dynamics 365 API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint (relative to base URL)
            data: Request body data
            params: Query parameters
            
        Returns:
            API response as dictionary
        """
        # Ensure we have a valid token
        self._get_access_token()
        
        url = f"{self.api_base_url}/{endpoint.lstrip('/')}"
        
        try:
            # Set headers for API requests (not token requests)
            api_headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.access_token}'
            }
            
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, headers=api_headers)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data, params=params, headers=api_headers)
            elif method.upper() == 'PUT':
                response = self.session.put(url, json=data, params=params, headers=api_headers)
            elif method.upper() == 'PATCH':
                response = self.session.patch(url, json=data, params=params, headers=api_headers)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, headers=api_headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            # Handle empty responses
            if response.status_code == 204:  # No Content
                return {}
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                self.logger.error(f"Response status: {e.response.status_code}")
                self.logger.error(f"Response body: {e.response.text}")
            raise
    
    # Entity operations
    def get_entities(self, entity_name: str, select: Optional[List[str]] = None, 
                    filter: Optional[str] = None, top: Optional[int] = None,
                    orderby: Optional[str] = None) -> Dict:
        """
        Retrieve entities from Dynamics 365.
        
        Args:
            entity_name: Name of the entity (e.g., 'accounts', 'contacts')
            select: List of fields to select
            filter: OData filter expression
            top: Maximum number of records to return
            orderby: OData orderby expression
            
        Returns:
            API response containing entities
        """
        params = {}
        
        if select:
            params['$select'] = ','.join(select)
        if filter:
            params['$filter'] = filter
        if top:
            params['$top'] = top
        if orderby:
            params['$orderby'] = orderby
        
        return self._make_request('GET', f'{entity_name}', params=params)
    
    def get_entity(self, entity_name: str, entity_id: str, 
                   select: Optional[List[str]] = None) -> Dict:
        """
        Retrieve a specific entity by ID.
        
        Args:
            entity_name: Name of the entity
            entity_id: Entity ID (GUID)
            select: List of fields to select
            
        Returns:
            Entity data
        """
        params = {}
        if select:
            params['$select'] = ','.join(select)
        
        return self._make_request('GET', f'{entity_name}({entity_id})', params=params)
    
    def create_entity(self, entity_name: str, data: Dict) -> Dict:
        """
        Create a new entity.
        
        Args:
            entity_name: Name of the entity
            data: Entity data
            
        Returns:
            Created entity data
        """
        return self._make_request('POST', entity_name, data=data)
    
    def update_entity(self, entity_name: str, entity_id: str, data: Dict) -> None:
        """
        Update an existing entity.
        
        Args:
            entity_name: Name of the entity
            entity_id: Entity ID (GUID)
            data: Updated entity data
        """
        self._make_request('PATCH', f'{entity_name}({entity_id})', data=data)
    
    def delete_entity(self, entity_name: str, entity_id: str) -> None:
        """
        Delete an entity.
        
        Args:
            entity_name: Name of the entity
            entity_id: Entity ID (GUID)
        """
        self._make_request('DELETE', f'{entity_name}({entity_id})')
    
    # WhoAmI operation
    def who_am_i(self) -> Dict:
        """
        Get information about the current user.
        
        Returns:
            User information
        """
        return self._make_request('GET', 'WhoAmI')
    
    # Organization data
    def get_organization_info(self) -> Dict:
        """
        Get organization information.
        
        Returns:
            Organization information
        """
        return self._make_request('GET', 'organizations')
    
    # Batch operations
    def execute_batch(self, requests_list: List[Dict]) -> Dict:
        """
        Execute a batch of requests.
        
        Args:
            requests_list: List of request objects
            
        Returns:
            Batch response
        """
        batch_data = {
            "requests": requests_list
        }
        
        return self._make_request('POST', '$batch', data=batch_data)
    
    # Utility methods
    def test_connection(self) -> bool:
        """
        Test the connection to Dynamics 365.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            self.who_am_i()
            self.logger.info("Connection test successful")
            return True
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False
    
    def get_entity_metadata(self, entity_name: str) -> Dict:
        """
        Get metadata for a specific entity.
        
        Args:
            entity_name: Name of the entity
            
        Returns:
            Entity metadata
        """
        return self._make_request('GET', f'EntityDefinitions(LogicalName=\'{entity_name}\')')
    
    def get_entities_metadata(self) -> Dict:
        """
        Get metadata for all entities.
        
        Returns:
            All entities metadata
        """
        return self._make_request('GET', 'EntityDefinitions') 