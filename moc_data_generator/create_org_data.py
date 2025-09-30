"""
Helper script to create custom organizational data
Use this to generate your own org structure JSON file
"""

import json
from pathlib import Path


class OrgDataBuilder:
    """Helper class to build organizational data"""

    def __init__(self, company_name, domain):
        self.data = {
            "organization": {
                "name": company_name,
                "domain": domain,
                "total_employees": 0
            },
            "employees": []
        }
        self.employee_count = 0

    def add_employee(self,
                     username,
                     email,
                     full_name,
                     title,
                     department,
                     manager_id=None,
                     location="Remote",
                     direct_reports=None):
        """Add an employee to the organization"""

        self.employee_count += 1
        emp_id = f"emp{self.employee_count:03d}"

        employee = {
            "id": emp_id,
            "username": username,
            "email": email,
            "full_name": full_name,
            "title": title,
            "department": department,
            "manager_id": manager_id,
            "direct_reports": direct_reports or [],
            "location": location
        }

        self.employees.append(employee)
        self.data["organization"]["total_employees"] = len(self.data["employees"])

        return emp_id

    def save(self, filename):
        """Save to JSON file"""
        output_path = Path(__file__).parent.parent / 'organizational-structure' / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

        file_size = output_path.stat().st_size
        file_size_kb = file_size / 1024

        print(f"✅ Saved to: {output_path}")
        print(f"📊 Total employees: {self.data['organization']['total_employees']}")
        print(f"📏 File size: {file_size_kb:.2f} KB")

        if file_size_kb > 10:
            print(f"⚠️  Warning: File exceeds 10KB limit!")

        return output_path


def create_sample_org():
    """Create a sample organization structure"""

    builder = OrgDataBuilder("TechCorp Inc.", "techcorp.com")

    print("Creating sample organization...\n")

    # CEO
    ceo_id = builder.add_employee(
        username="jdoe",
        email="john.doe@techcorp.com",
        full_name="John Doe",
        title="Chief Executive Officer",
        department="Executive",
        manager_id=None,
        location="San Francisco, CA"
    )

    # VPs
    vp_eng_id = builder.add_employee(
        username="asmith",
        email="alice.smith@techcorp.com",
        full_name="Alice Smith",
        title="VP of Engineering",
        department="Engineering",
        manager_id=ceo_id,
        location="San Francisco, CA"
    )

    vp_sales_id = builder.add_employee(
        username="bjohnson",
        email="bob.johnson@techcorp.com",
        full_name="Bob Johnson",
        title="VP of Sales",
        department="Sales",
        manager_id=ceo_id,
        location="New York, NY"
    )

    vp_ops_id = builder.add_employee(
        username="cwilliams",
        email="carol.williams@techcorp.com",
        full_name="Carol Williams",
        title="VP of Operations",
        department="Operations",
        manager_id=ceo_id,
        location="Austin, TX"
    )

    # Update CEO's direct reports
    builder.data["employees"][0]["direct_reports"] = [vp_eng_id, vp_sales_id, vp_ops_id]

    # Engineering Managers
    eng_mgr1_id = builder.add_employee(
        username="dbrown",
        email="david.brown@techcorp.com",
        full_name="David Brown",
        title="Engineering Manager",
        department="Engineering",
        manager_id=vp_eng_id,
        location="San Francisco, CA"
    )

    qa_mgr_id = builder.add_employee(
        username="emiller",
        email="emma.miller@techcorp.com",
        full_name="Emma Miller",
        title="QA Manager",
        department="Engineering",
        manager_id=vp_eng_id,
        location="Seattle, WA"
    )

    # Update VP Eng reports
    for emp in builder.data["employees"]:
        if emp["id"] == vp_eng_id:
            emp["direct_reports"] = [eng_mgr1_id, qa_mgr_id]

    # Engineers
    eng1_id = builder.add_employee(
        username="iwilson",
        email="isabel.wilson@techcorp.com",
        full_name="Isabel Wilson",
        title="Senior Software Engineer",
        department="Engineering",
        manager_id=eng_mgr1_id,
        location="San Francisco, CA"
    )

    eng2_id = builder.add_employee(
        username="janderson",
        email="james.anderson@techcorp.com",
        full_name="James Anderson",
        title="Software Engineer",
        department="Engineering",
        manager_id=eng_mgr1_id,
        location="Remote"
    )

    eng3_id = builder.add_employee(
        username="kthomas",
        email="kate.thomas@techcorp.com",
        full_name="Kate Thomas",
        title="Software Engineer",
        department="Engineering",
        manager_id=eng_mgr1_id,
        location="San Francisco, CA"
    )

    # Update Eng Manager reports
    for emp in builder.data["employees"]:
        if emp["id"] == eng_mgr1_id:
            emp["direct_reports"] = [eng1_id, eng2_id, eng3_id]

    # QA Engineer
    qa1_id = builder.add_employee(
        username="ltaylor",
        email="luke.taylor@techcorp.com",
        full_name="Luke Taylor",
        title="QA Engineer",
        department="Engineering",
        manager_id=qa_mgr_id,
        location="Seattle, WA"
    )

    # Update QA Manager reports
    for emp in builder.data["employees"]:
        if emp["id"] == qa_mgr_id:
            emp["direct_reports"] = [qa1_id]

    # Sales Managers
    sales_mgr1_id = builder.add_employee(
        username="fgarcia",
        email="frank.garcia@techcorp.com",
        full_name="Frank Garcia",
        title="Sales Manager - East",
        department="Sales",
        manager_id=vp_sales_id,
        location="New York, NY"
    )

    sales_mgr2_id = builder.add_employee(
        username="gmartinez",
        email="grace.martinez@techcorp.com",
        full_name="Grace Martinez",
        title="Sales Manager - West",
        department="Sales",
        manager_id=vp_sales_id,
        location="Los Angeles, CA"
    )

    # Update VP Sales reports
    for emp in builder.data["employees"]:
        if emp["id"] == vp_sales_id:
            emp["direct_reports"] = [sales_mgr1_id, sales_mgr2_id]

    # Sales Reps
    sales1_id = builder.add_employee(
        username="mmoore",
        email="maria.moore@techcorp.com",
        full_name="Maria Moore",
        title="Account Executive",
        department="Sales",
        manager_id=sales_mgr1_id,
        location="New York, NY"
    )

    sales2_id = builder.add_employee(
        username="njackson",
        email="nathan.jackson@techcorp.com",
        full_name="Nathan Jackson",
        title="Account Executive",
        department="Sales",
        manager_id=sales_mgr1_id,
        location="Boston, MA"
    )

    sales3_id = builder.add_employee(
        username="omartin",
        email="olivia.martin@techcorp.com",
        full_name="Olivia Martin",
        title="Account Executive",
        department="Sales",
        manager_id=sales_mgr2_id,
        location="San Diego, CA"
    )

    # Update Sales Manager reports
    for emp in builder.data["employees"]:
        if emp["id"] == sales_mgr1_id:
            emp["direct_reports"] = [sales1_id, sales2_id]
        elif emp["id"] == sales_mgr2_id:
            emp["direct_reports"] = [sales3_id]

    # HR Manager
    hr_mgr_id = builder.add_employee(
        username="hlee",
        email="henry.lee@techcorp.com",
        full_name="Henry Lee",
        title="HR Manager",
        department="Operations",
        manager_id=vp_ops_id,
        location="Austin, TX"
    )

    # Update VP Ops reports
    for emp in builder.data["employees"]:
        if emp["id"] == vp_ops_id:
            emp["direct_reports"] = [hr_mgr_id]

    # HR Specialist
    hr1_id = builder.add_employee(
        username="pwhite",
        email="peter.white@techcorp.com",
        full_name="Peter White",
        title="HR Specialist",
        department="Operations",
        manager_id=hr_mgr_id,
        location="Austin, TX"
    )

    # Update HR Manager reports
    for emp in builder.data["employees"]:
        if emp["id"] == hr_mgr_id:
            emp["direct_reports"] = [hr1_id]

    # Save the file
    builder.save("sample_org_data.json")


if __name__ == "__main__":
    print("=" * 60)
    print("Organizational Data Builder")
    print("=" * 60)
    print()

    create_sample_org()

    print()
    print("=" * 60)
    print("✅ Done! You can now upload this file in the Streamlit app.")
    print("=" * 60)