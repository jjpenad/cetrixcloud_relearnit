# Microsoft Dynamics 365 API Client

A Python client library for interacting with Microsoft Dynamics 365 API using OAuth 2.0 client credentials flow.

## Features

- 🔐 OAuth 2.0 authentication with automatic token refresh
- 📊 Full CRUD operations for Dynamics 365 entities
- 🔍 Advanced querying with OData filters, select, and orderby
- 📋 Batch operations support
- 🏢 Organization and user information retrieval
- 📚 Entity metadata access
- 🧪 Comprehensive test suite

## Prerequisites

Before using this client, you need:

1. **Azure AD Application Registration** with the following permissions:
   - Dynamics CRM API permissions
   - Appropriate roles assigned to the application

2. **Dynamics 365 Environment** with API access enabled

3. **Python 3.7+** with the required dependencies

## Installation

1. **Clone or download the files** to your project directory

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Create configuration file**:
   ```bash
   cp config_example.json config.json
   ```

4. **Update `config.json`** with your actual credentials:
   ```json
   {
       "tenant_id": "your-tenant-id-here",
       "client_id": "your-client-id-here",
       "client_secret": "your-client-secret-here",
       "token_url": "https://login.microsoftonline.com/your-tenant-id/oauth2/token",
       "resource_url": "https://your-org.crm.dynamics.com",
       "api_base_url": "https://your-org.crm.dynamics.com/api/data/v9.2"
   }
   ```

## Configuration

### Getting Your Credentials

1. **Tenant ID**: Found in Azure Portal → Azure Active Directory → Overview
2. **Client ID**: Found in Azure Portal → App Registrations → Your App → Overview
3. **Client Secret**: Found in Azure Portal → App Registrations → Your App → Certificates & secrets
4. **Resource URL**: Your Dynamics 365 organization URL
5. **API Base URL**: Your Dynamics 365 organization URL + `/api/data/v9.2`

### URL Formats

- **Token URL**: 
  - v1.0: `https://login.microsoftonline.com/{tenant-id}/oauth2/token`
  - v2.0: `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/token` (recommended)
- **Resource URL**: `https://{your-org}.crm.dynamics.com`
- **API Base URL**: `https://{your-org}.crm.dynamics.com/api/data/v9.2`

## Testing Your Setup

Run the test script to verify your credentials:

```bash
python test_dynamics365.py
```

This will test:
- ✅ Authentication and connection
- ✅ Organization information retrieval
- ✅ Basic entity operations (accounts, contacts)
- ✅ Metadata operations

## Usage Examples

### Basic Setup

```python
from dynamics365_client import Dynamics365Client

# Initialize client
client = Dynamics365Client(
    tenant_id="your-tenant-id",
    client_id="your-client-id",
    client_secret="your-client-secret",
    token_url="https://login.microsoftonline.com/your-tenant-id/oauth2/token",
    resource_url="https://your-org.crm.dynamics.com",
    api_base_url="https://your-org.crm.dynamics.com/api/data/v9.2"
)
```

### Authentication Test

```python
# Test connection
if client.test_connection():
    print("✅ Connection successful!")
else:
    print("❌ Connection failed!")
```

### User Information

```python
# Get current user info
user_info = client.who_am_i()
print(f"User ID: {user_info['UserId']}")
print(f"Organization ID: {user_info['OrganizationId']}")
```

### Organization Information

```python
# Get organization details
org_info = client.get_organization_info()
print(f"Organization: {org_info['value'][0]['name']}")
```

### Entity Operations

#### Retrieve Entities

```python
# Get all accounts
accounts = client.get_entities('accounts')

# Get accounts with specific fields
accounts = client.get_entities(
    'accounts',
    select=['name', 'accountid', 'telephone1'],
    top=10
)

# Get accounts with filter
accounts = client.get_entities(
    'accounts',
    filter="name eq 'Contoso Ltd'",
    select=['name', 'accountid']
)
```

#### Get Specific Entity

```python
# Get account by ID
account = client.get_entity('accounts', 'account-id-here')
print(f"Account: {account['name']}")
```

#### Create Entity

```python
# Create new account
new_account = {
    'name': 'New Company Ltd',
    'telephone1': '+1-555-0123',
    'address1_city': 'New York'
}

result = client.create_entity('accounts', new_account)
print(f"Created account ID: {result['accountid']}")
```

#### Update Entity

```python
# Update account
update_data = {
    'telephone1': '+1-555-9999'
}

client.update_entity('accounts', 'account-id-here', update_data)
```

#### Delete Entity

```python
# Delete account
client.delete_entity('accounts', 'account-id-here')
```

### Metadata Operations

```python
# Get all entity metadata
all_metadata = client.get_entities_metadata()

# Get specific entity metadata
account_metadata = client.get_entity_metadata('account')
print(f"Account primary key: {account_metadata['PrimaryIdAttribute']}")
```

### Batch Operations

```python
# Create batch request
batch_requests = [
    {
        "method": "GET",
        "url": "accounts?$select=name&$top=5"
    },
    {
        "method": "GET", 
        "url": "contacts?$select=fullname&$top=5"
    }
]

batch_result = client.execute_batch(batch_requests)
```

## Common Entity Types

- `accounts` - Companies and organizations
- `contacts` - People and contacts
- `leads` - Sales leads
- `opportunities` - Sales opportunities
- `cases` - Customer service cases
- `products` - Products and services
- `quotes` - Sales quotes
- `orders` - Sales orders
- `invoices` - Sales invoices

## Error Handling

The client includes comprehensive error handling:

```python
try:
    accounts = client.get_entities('accounts')
except Exception as e:
    print(f"Error: {e}")
    # Check logs for detailed error information
```

## Logging

The client uses Python's logging module. To enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Troubleshooting

### Common Issues

1. **Authentication Failed (400 Bad Request)**
   - Verify tenant ID, client ID, and client secret
   - Check if the application has proper permissions
   - Ensure the client secret hasn't expired
   - **Important**: If using v2.0 token endpoint (`/oauth2/v2.0/token`), the client automatically uses the correct parameters
   - If using v1.0 endpoint (`/oauth2/token`), make sure your Azure AD app is configured for v1.0

2. **403 Forbidden**
   - Check if the application has the required roles
   - Verify the resource URL is correct

3. **404 Not Found**
   - Verify the API base URL is correct
   - Check if the entity name is correct

4. **Token Expired**
   - The client automatically refreshes tokens, but check if the client secret is still valid

### Getting Help

1. Run the test script first: `python test_dynamics365.py`
2. Check the logs for detailed error messages
3. Verify your Azure AD application configuration
4. Ensure your Dynamics 365 environment is accessible

## Security Notes

- ⚠️ Never commit your `config.json` file to version control
- 🔒 Store credentials securely (consider using environment variables)
- 🔄 Rotate client secrets regularly
- 📋 Use least-privilege principle for application permissions

## License

This project is provided as-is for educational and development purposes.

## Contributing

Feel free to submit issues and enhancement requests! 