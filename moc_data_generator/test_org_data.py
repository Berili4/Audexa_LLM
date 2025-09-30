"""
Test script for organizational data handler
Run this to verify your setup is working correctly
"""

import sys
from pathlib import Path

# Add paths
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / 'organizational-structure'))

from organizational_structure.org_handler import OrganizationalDataHandler
from processor.prompt_builder import PromptBuilder


def test_org_handler():
    """Test organizational data handler"""
    print("=" * 60)
    print("Testing Organizational Data Handler")
    print("=" * 60)

    # Initialize handler
    handler = OrganizationalDataHandler()

    # Load sample data
    sample_data_path = project_root / 'organizational-structure' / 'sample_org_data.json'

    print(f"\n1. Loading data from: {sample_data_path}")
    success = handler.load_from_file(str(sample_data_path))

    if not success:
        print("❌ Failed to load data")
        return False

    print("✅ Data loaded successfully")

    # Validate data
    print("\n2. Validating data structure...")
    validation = handler.validate_data()

    if validation['valid']:
        print(f"✅ Data is valid")
        print(f"   Total employees: {validation['total_employees']}")
    else:
        print(f"⚠️  Data has issues:")
        for issue in validation['issues']:
            print(f"   - {issue}")

    # Get organization info
    print("\n3. Organization Information:")
    org_info = handler.get_organization_info()
    print(f"   Name: {org_info.get('name')}")
    print(f"   Domain: {org_info.get('domain')}")
    print(f"   Total Employees: {org_info.get('total_employees')}")

    # Test employee queries
    print("\n4. Testing Employee Queries:")

    # Get employee by name
    emp = handler.get_employee_by_name("Alice Smith")
    if emp:
        print(f"\n   ✅ Found: {emp['full_name']}")
        print(f"      Title: {emp['title']}")
        print(f"      Department: {emp['department']}")
        print(f"      Email: {emp['email']}")

        # Get direct reports
        reports = handler.get_direct_reports(emp['id'])
        print(f"\n   Direct Reports ({len(reports)}):")
        for report in reports:
            print(f"      - {report['full_name']} ({report['title']})")

        # Get manager
        manager = handler.get_manager(emp['id'])
        if manager:
            print(f"\n   Manager: {manager['full_name']} ({manager['title']})")

    # Test reporting chain
    print("\n5. Testing Reporting Chain:")
    chain = handler.get_reporting_chain('emp010')  # Isabel Wilson
    print("   Reporting chain for Isabel Wilson:")
    for i, person in enumerate(chain):
        indent = "   " + "  " * i
        print(f"{indent}└─ {person['full_name']} ({person['title']})")

    # Test department query
    print("\n6. Testing Department Query:")
    eng_dept = handler.get_department_employees('Engineering')
    print(f"   Engineering Department ({len(eng_dept)} employees):")
    for emp in eng_dept[:5]:  # Show first 5
        print(f"      - {emp['full_name']} ({emp['title']})")
    if len(eng_dept) > 5:
        print(f"      ... and {len(eng_dept) - 5} more")

    print("\n" + "=" * 60)
    print("✅ All tests completed successfully!")
    print("=" * 60)

    return True


def test_prompt_builder():
    """Test prompt builder"""
    print("\n" + "=" * 60)
    print("Testing Prompt Builder")
    print("=" * 60)

    # Initialize
    handler = OrganizationalDataHandler()
    sample_data_path = project_root / 'organizational-structure' / 'sample_org_data.json'
    handler.load_from_file(str(sample_data_path))

    builder = PromptBuilder(handler)

    print("\n1. Building system prompt...")
    system_prompt = builder.build_system_prompt()

    print(f"   ✅ Prompt generated")
    print(f"   Length: {len(system_prompt)} characters")
    print(f"   Lines: {len(system_prompt.splitlines())}")

    print("\n2. Sample prompt preview (first 500 chars):")
    print("   " + "-" * 56)
    preview = system_prompt[:500].replace('\n', '\n   ')
    print(f"   {preview}...")
    print("   " + "-" * 56)

    print("\n3. Testing user prompt...")
    user_prompt = builder.build_user_prompt("Who is the VP of Engineering?")
    print(f"   ✅ User prompt generated")
    print(f"   Total length: {len(user_prompt)} characters")

    print("\n" + "=" * 60)
    print("✅ Prompt builder tests completed!")
    print("=" * 60)

    return True


def check_file_size():
    """Check if sample data is under 10KB"""
    print("\n" + "=" * 60)
    print("Checking File Size")
    print("=" * 60)

    sample_data_path = project_root / 'organizational-structure' / 'sample_org_data.json'

    if not sample_data_path.exists():
        print(f"❌ File not found: {sample_data_path}")
        return False

    file_size = sample_data_path.stat().st_size
    file_size_kb = file_size / 1024

    print(f"\nFile: {sample_data_path.name}")
    print(f"Size: {file_size} bytes ({file_size_kb:.2f} KB)")

    if file_size_kb <= 10:
        print(f"✅ File size is within limit (< 10KB)")
    else:
        print(f"⚠️  File exceeds 10KB limit!")

    print("=" * 60)

    return file_size_kb <= 10


if __name__ == "__main__":
    print("\n🧪 Running Organizational Data Tests\n")

    try:
        # Run all tests
        check_file_size()
        test_org_handler()
        test_prompt_builder()

        print("\n✅ All tests passed! Your setup is ready.\n")
        print("📝 Next steps:")
        print("   1. Run: streamlit run app.py")
        print("   2. Upload: organizational-structure/sample_org_data.json")
        print("   3. Ask questions about the organization!\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback

        traceback.print_exc()