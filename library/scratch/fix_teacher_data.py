import sys
sys.path.insert(0, r'c:\Users\MKT\OneDrive\Desktop\Odoo\branch')
import odoo
from odoo import api, SUPERUSER_ID

def run():
    odoo.tools.config.parse_config(['-c', r'c:\Users\MKT\OneDrive\Desktop\Odoo\branch\odoo.conf', '-d', 'DATABASE'])
    from odoo.modules.registry import Registry
    registry = Registry('DATABASE')
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # 1. Populate default staff codes
        StaffCode = env['library.staff.code']
        sample_codes = [
            ('EMP-1001', 'Teaching Staff - Science & Maths'),
            ('EMP-1002', 'Teaching Staff - Languages'),
            ('EMP-1003', 'Teaching Staff - Humanities & Arts'),
            ('EMP-1004', 'Teaching Staff - ICT & Commerce'),
            ('EMP-1005', 'Primary School Staff'),
            ('EMP-1006', 'Secondary School Staff'),
            ('STF-001', 'Library Administration'),
            ('STF-002', 'School Administration'),
            ('STF-003', 'Laboratory & Support Staff'),
        ]
        for code, desc in sample_codes:
            if not StaffCode.search([('name', '=', code)]):
                StaffCode.create({'name': code, 'description': desc})
                print(f"Created staff code: {code}")

        # 2. Fix existing teacher members with student ID format
        teachers = env['library.member'].search([('member_category', 'in', ('teacher', 'staff'))])
        for idx, t in enumerate(teachers, 1):
            if not t.student_id_number or not t.student_id_number.startswith('TID-'):
                new_tid = f"TID-{idx:03d}"
                t.write({
                    'student_id_number': new_tid,
                    'member_number': new_tid,
                    'max_borrow_limit': 10,
                })
                print(f"Updated teacher {t.name} to {new_tid}")

        cr.commit()
        print("Data update complete.")

if __name__ == '__main__':
    run()
