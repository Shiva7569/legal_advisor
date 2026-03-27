#!/usr/bin/env python
"""Test script to verify field extraction works with user details."""

from models.drafter import generate_contract_from_requirements

# Test 1: NDA with details
print("=" * 80)
print("TEST 1: NDA Contract Generation")
print("=" * 80)
requirements = "I need an NDA between Acme Corporation and Tech Innovations LLC. The agreement is effective January 15, 2025 for 3 years covering product merger discussion"
result = generate_contract_from_requirements(requirements)
print(f"Contract Type: {result['contract_type']}")
print(f"\nExtracted Fields:")
for key, value in result['fields'].items():
    print(f"  {key}: {value}")
print(f"\nGenerated Contract (first 1200 chars):")
print(result['content'][:1200])

# Test 2: Employment contract with details
print("\n" + "=" * 80)
print("TEST 2: Employment Contract Generation")
print("=" * 80)
requirements2 = "Hire John Smith as Senior Software Engineer at TechCorp starting March 1, 2025 with annual salary of $150,000 and benefits including health insurance, 401k, and 10 days PTO"
result2 = generate_contract_from_requirements(requirements2)
print(f"Contract Type: {result2['contract_type']}")
print(f"\nExtracted Fields:")
for key, value in result2['fields'].items():
    print(f"  {key}: {value}")
print(f"\nGenerated Contract (first 1200 chars):")
print(result2['content'][:1200])

# Test 3: Service contract
print("\n" + "=" * 80)
print("TEST 3: Service Contract Generation")
print("=" * 80)
requirements3 = "Service agreement between CloudSoft Solutions as provider and Global Corp as client. Scope includes cloud infrastructure management. Fee is $5000 per month. Project timeline is 12 months starting February 1, 2025 with monthly payments"
result3 = generate_contract_from_requirements(requirements3)
print(f"Contract Type: {result3['contract_type']}")
print(f"\nExtracted Fields:")
for key, value in result3['fields'].items():
    print(f"  {key}: {value}")
print(f"\nGenerated Contract (first 1200 chars):")
print(result3['content'][:1200])
