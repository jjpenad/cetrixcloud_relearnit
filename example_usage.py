#!/usr/bin/env python3
"""
Example usage of the Microsoft Dynamics 365 API Client

This script demonstrates basic operations with the Dynamics 365 API.
Make sure to update config.json with your credentials before running.
"""

import json
from dynamics365_client import Dynamics365Client

def main():
    """Main example function."""
    print("🚀 Microsoft Dynamics 365 API Client Example")
    print("=" * 50)
    
    # Load configuration
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("❌ config.json not found! Please create it with your credentials.")
        return
    
    # Initialize client
    print("📡 Initializing Dynamics 365 client...")
    client = Dynamics365Client(
        tenant_id=config['tenant_id'],
        client_id=config['client_id'],
        client_secret=config['client_secret'],
        token_url=config['token_url'],
        resource_url=config['resource_url'],
        api_base_url=config['api_base_url']
    )
    
    # Test connection
    print("\n🔐 Testing connection...")
    if client.test_connection():
        print("✅ Connection successful!")
    else:
        print("❌ Connection failed!")
        return
    
    # Get user information
    print("\n👤 Getting user information...")
    try:
        user_info = client.who_am_i()
        print(f"   User ID: {user_info.get('UserId', 'N/A')}")
        print(f"   Business Unit ID: {user_info.get('BusinessUnitId', 'N/A')}")
        print(f"   Organization ID: {user_info.get('OrganizationId', 'N/A')}")
    except Exception as e:
        print(f"❌ Failed to get user info: {e}")
    
    # Get organization information
    print("\n🏢 Getting organization information...")
    try:
        org_info = client.get_organization_info()
        if 'value' in org_info and len(org_info['value']) > 0:
            org = org_info['value'][0]
            print(f"   Organization: {org.get('name', 'N/A')}")
            print(f"   Version: {org.get('versionnumber', 'N/A')}")
        else:
            print("   No organization information found")
    except Exception as e:
        print(f"❌ Failed to get organization info: {e}")
    
    # Get accounts
    print("\n📊 Getting accounts...")
    try:
        accounts = client.get_entities('accounts', select=['name', 'accountid'], top=3)
        if 'value' in accounts and len(accounts['value']) > 0:
            print(f"   Found {len(accounts['value'])} accounts:")
            for account in accounts['value']:
                print(f"   - {account.get('name', 'N/A')}")
        else:
            print("   No accounts found")
    except Exception as e:
        print(f"❌ Failed to get accounts: {e}")
    
    # Get contacts
    print("\n👥 Getting contacts...")
    try:
        contacts = client.get_entities('contacts', select=['fullname', 'contactid'], top=3)
        if 'value' in contacts and len(contacts['value']) > 0:
            print(f"   Found {len(contacts['value'])} contacts:")
            for contact in contacts['value']:
                print(f"   - {contact.get('fullname', 'N/A')}")
        else:
            print("   No contacts found")
    except Exception as e:
        print(f"❌ Failed to get contacts: {e}")
    
    # Example: Create a test account (commented out for safety)
    """
    print("\n➕ Creating test account...")
    try:
        test_account = {
            'name': 'Test Company from API',
            'telephone1': '+1-555-0123',
            'address1_city': 'Test City'
        }
        result = client.create_entity('accounts', test_account)
        print(f"   Created account with ID: {result.get('accountid', 'N/A')}")
    except Exception as e:
        print(f"❌ Failed to create account: {e}")
    """
    
    print("\n✅ Example completed successfully!")
    print("\n💡 Tip: Uncomment the account creation section to test creating entities.")

if __name__ == "__main__":
    main() 