"""
Organizational Data Handler
Handles loading, parsing, and querying organizational structure data
"""

import json
from typing import Dict, List, Optional


class OrganizationalDataHandler:
    """Manages organizational data and provides query methods"""

    def __init__(self):
        self.org_data: Optional[Dict] = None
        self.employees_dict: Dict[str, Dict] = {}

    def load_from_file(self, file_path: str) -> bool:
        """Load organizational data from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.org_data = json.load(f)
            self._index_employees()
            return True
        except Exception as e:
            print(f"Error loading file: {e}")
            return False

    def load_from_json(self, json_data: str) -> bool:
        """Load organizational data from JSON string"""
        try:
            self.org_data = json.loads(json_data)
            self._index_employees()
            return True
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            return False

    def _index_employees(self):
        """Create quick lookup dictionary by employee ID"""
        if self.org_data and 'employees' in self.org_data:
            self.employees_dict = {
                emp['id']: emp
                for emp in self.org_data['employees']
            }

    def get_organization_info(self) -> Dict:
        """Get basic organization information"""
        if not self.org_data:
            return {}
        return self.org_data.get('organization', {})

    def get_employee_by_id(self, emp_id: str) -> Optional[Dict]:
        """Get employee by ID"""
        return self.employees_dict.get(emp_id)

    def get_employee_by_name(self, name: str) -> Optional[Dict]:
        """Get employee by full name (case-insensitive)"""
        name_lower = name.lower()
        for emp in self.org_data.get('employees', []):
            if emp['full_name'].lower() == name_lower:
                return emp
        return None

    def get_manager(self, emp_id: str) -> Optional[Dict]:
        """Get an employee's manager"""
        emp = self.get_employee_by_id(emp_id)
        if emp and emp.get('manager_id'):
            return self.get_employee_by_id(emp['manager_id'])
        return None

    def get_direct_reports(self, emp_id: str) -> List[Dict]:
        """Get list of direct reports for an employee"""
        emp = self.get_employee_by_id(emp_id)
        if not emp:
            return []

        report_ids = emp.get('direct_reports', [])
        return [
            self.get_employee_by_id(rid)
            for rid in report_ids
            if self.get_employee_by_id(rid)
        ]

    def get_reporting_chain(self, emp_id: str) -> List[Dict]:
        """Get full reporting chain from employee to CEO"""
        chain = []
        current_emp = self.get_employee_by_id(emp_id)

        while current_emp:
            chain.append(current_emp)
            manager_id = current_emp.get('manager_id')
            if not manager_id:
                break
            current_emp = self.get_employee_by_id(manager_id)

        return chain

    def get_department_employees(self, department: str) -> List[Dict]:
        """Get all employees in a department"""
        if not self.org_data:
            return []

        return [
            emp for emp in self.org_data.get('employees', [])
            if emp.get('department', '').lower() == department.lower()
        ]

    def validate_data(self) -> Dict[str, any]:
        """Validate organizational data structure"""
        if not self.org_data:
            return {'valid': False, 'error': 'No data loaded'}

        issues = []

        # Check required fields
        if 'organization' not in self.org_data:
            issues.append('Missing organization information')

        if 'employees' not in self.org_data:
            issues.append('Missing employees list')
            return {'valid': False, 'issues': issues}

        # Validate employee records
        for emp in self.org_data['employees']:
            required_fields = ['id', 'email', 'full_name', 'title', 'department']
            for field in required_fields:
                if field not in emp:
                    issues.append(f"Employee {emp.get('id', 'unknown')} missing {field}")

        # Check manager references
        for emp in self.org_data['employees']:
            if emp.get('manager_id') and emp['manager_id'] not in self.employees_dict:
                issues.append(f"Employee {emp['id']} has invalid manager_id")

        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'total_employees': len(self.org_data['employees'])
        }

    def get_org_data_json(self) -> str:
        """Get organizational data as formatted JSON string"""
        if not self.org_data:
            return "{}"
        return json.dumps(self.org_data, indent=2)