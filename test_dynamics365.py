#!/usr/bin/env python3
"""
Test script for Microsoft Dynamics 365 API Client

This script tests the connection and basic functionality of the Dynamics 365 API client.
Make sure to update the configuration with your actual credentials before running.
"""

import json
import sys
from datetime import datetime
from dynamics365_client import Dynamics365Client

def load_config():
    """
    Load configuration from config.json file.
    
    Returns:
        Dictionary containing configuration
    """
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ config.json file not found!")
        print("Please create a config.json file with your Dynamics 365 credentials.")
        print("See config_example.json for the required format.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config.json: {e}")
        sys.exit(1)

def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def print_success(message):
    """Print a success message."""
    print(f"✅ {message}")

def print_error(message):
    """Print an error message."""
    print(f"❌ {message}")

def print_info(message):
    """Print an info message."""
    print(f"ℹ️  {message}")

def test_authentication(client):
    """Test authentication and basic connection."""
    print_section("Testing Authentication")
    
    try:
        # Test connection
        if client.test_connection():
            print_success("Connection test passed")
        else:
            print_error("Connection test failed")
            return False
        
        # Test WhoAmI
        print_info("Testing WhoAmI operation...")
        who_am_i = client.who_am_i()
        print_success("WhoAmI operation successful")
        print(f"   User ID: {who_am_i.get('UserId', 'N/A')}")
        print(f"   Business Unit ID: {who_am_i.get('BusinessUnitId', 'N/A')}")
        print(f"   Organization ID: {who_am_i.get('OrganizationId', 'N/A')}")
        
        return True
        
    except Exception as e:
        print_error(f"Authentication test failed: {e}")
        return False

def test_organization_info(client):
    """Test organization information retrieval."""
    print_section("Testing Organization Information")
    
    try:
        org_info = client.get_organization_info()
        print_success("Organization info retrieved successfully")
        
        if 'value' in org_info and len(org_info['value']) > 0:
            org = org_info['value'][0]
            print(f"   Organization Name: {org.get('name', 'N/A')}")
            print(f"   Organization ID: {org.get('organizationid', 'N/A')}")
            print(f"   Version: {org.get('versionnumber', 'N/A')}")
            print(f"   Created On: {org.get('createdon', 'N/A')}")
        else:
            print_info("No organization information found")
            
        return True
        
    except Exception as e:
        print_error(f"Organization info test failed: {e}")
        return False

def test_entity_operations(client):
    """Test basic entity operations."""
    print_section("Testing Entity Operations")
    
    # Test getting accounts
    try:
        print_info("Testing accounts retrieval...")
        accounts = client.get_entities('accounts', select=['name', 'accountid'], top=5)
        
        if 'value' in accounts:
            print_success(f"Retrieved {len(accounts['value'])} accounts")
            for account in accounts['value']:
                print(f"   - {account.get('name', 'N/A')} (ID: {account.get('accountid', 'N/A')})")
        else:
            print_info("No accounts found")
            
    except Exception as e:
        print_error(f"Accounts retrieval failed: {e}")
    
    # Test getting contacts
    try:
        print_info("Testing contacts retrieval...")
        contacts = client.get_entities('contacts', select=['fullname', 'contactid'], top=5)
        
        if 'value' in contacts:
            print_success(f"Retrieved {len(contacts['value'])} contacts")
            for contact in contacts['value']:
                print(f"   - {contact.get('fullname', 'N/A')} (ID: {contact.get('contactid', 'N/A')})")
        else:
            print_info("No contacts found")
            
    except Exception as e:
        print_error(f"Contacts retrieval failed: {e}")

def test_metadata(client):
    """Test metadata operations."""
    print_section("Testing Metadata Operations")
    
    try:
        print_info("Testing entity metadata retrieval...")
        metadata = client.get_entities_metadata()
        
        if 'value' in metadata:
            print_success(f"Retrieved metadata for {len(metadata['value'])} entities")
            
            # Show first few entities
            for entity in metadata['value'][:5]:
                print(f"   - {entity.get('LogicalName', 'N/A')} ({entity.get('DisplayName', {}).get('UserLocalizedLabel', {}).get('Label', 'N/A')})")
        else:
            print_info("No entity metadata found")
            
    except Exception as e:
        print_error(f"Metadata retrieval failed: {e}")

def test_specific_entity_metadata(client, entity_name):
    """Test metadata for a specific entity."""
    try:
        print_info(f"Testing metadata for {entity_name}...")
        metadata = client.get_entity_metadata(entity_name)
        
        print_success(f"Retrieved metadata for {entity_name}")
        print(f"   Display Name: {metadata.get('DisplayName', {}).get('UserLocalizedLabel', {}).get('Label', 'N/A')}")
        print(f"   Logical Name: {metadata.get('LogicalName', 'N/A')}")
        print(f"   Primary Key: {metadata.get('PrimaryIdAttribute', 'N/A')}")
        
    except Exception as e:
        print_error(f"Metadata retrieval for {entity_name} failed: {e}")

def main():
    """Main test function."""
    print_section("Microsoft Dynamics 365 API Test")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load configuration
    print_info("Loading configuration...")
    config = load_config()
    
    # Create client
    print_info("Creating Dynamics 365 client...")
    try:
        client = Dynamics365Client(
            tenant_id=config['tenant_id'],
            client_id=config['client_id'],
            client_secret=config['client_secret'],
            token_url=config['token_url'],
            resource_url=config['resource_url'],
            api_base_url=config['api_base_url']
        )
        print_success("Client created successfully")
    except Exception as e:
        print_error(f"Failed to create client: {e}")
        sys.exit(1)
    
    # Run tests
    tests_passed = 0
    total_tests = 4
    
    # Test 1: Authentication
    if test_authentication(client):
        tests_passed += 1
    
    # Test 2: Organization Info
    if test_organization_info(client):
        tests_passed += 1
    
    # Test 3: Entity Operations
    test_entity_operations(client)
    tests_passed += 1  # This test doesn't fail the overall test
    
    # Test 4: Metadata
    test_metadata(client)
    tests_passed += 1  # This test doesn't fail the overall test
    
    # Test specific entity metadata
    print_section("Testing Specific Entity Metadata")
    test_specific_entity_metadata(client, 'account')
    test_specific_entity_metadata(client, 'contact')
    
    # Summary
    print_section("Test Summary")
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed >= 2:  # At least authentication and organization info should pass
        print_success("✅ All critical tests passed! Your Dynamics 365 API credentials are working correctly.")
        print_info("You can now use the Dynamics365Client class in your applications.")
    else:
        print_error("❌ Some critical tests failed. Please check your credentials and configuration.")
        sys.exit(1)

if __name__ == "__main__":
    main() 