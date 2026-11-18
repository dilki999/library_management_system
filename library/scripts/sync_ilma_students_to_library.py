import sys
sys.path.insert(0, r'C:\Odoo\odoo-19')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID
from datetime import date, timedelta

odoo.tools.config.parse_config(['-c', r'C:\Odoo\odoo-19\odoo.conf'])
registry = Registry('ilma_dev')

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    school = env['library.school'].search([('code', '=', 'ILMA')], limit=1)
    if not school:
        school = env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1)
    print(f"Using school: {school.name} (id={school.id})")
    
    students = env['ilma.student'].search([])
    print(f"Found {len(students)} students in ilma.student")
    
    created_count = 0
    updated_count = 0
    
    lib_grade = env['library.grade'].search([('code', '=', 'G9')], limit=1)
    if not lib_grade:
        lib_grade = env['library.grade'].search([('name', 'ilike', 'Grade 9')], limit=1)
    lib_dept = lib_grade.section_id if lib_grade else False
    if not lib_dept:
        lib_dept = env['library.department'].search([('code', '=', 'USEC')], limit=1)
        
    for s in students:
        std_number = s.student_number or f"STU-{s.id:04d}"
        
        # Determine section (A, B, C, D)
        cls_name = (s.class_id.name or 'C').upper()
        sec = 'A'
        for char in ['A', 'B', 'C', 'D']:
            if char in cls_name:
                sec = char
                break
                
        # Check if already exists in library.member
        existing = env['library.member'].search([
            '|', ('student_id_number', '=', std_number),
            ('name', '=ilike', s.name)
        ], limit=1)
        
        vals = {
            'name': s.name,
            'student_id_number': std_number,
            'member_number': std_number,
            'member_category': 'student',
            'institution_type': 'school',
            'school_id': school.id,
            'school_name': school.name,
            'grade_id': lib_grade.id if lib_grade else False,
            'grade': lib_grade.name if lib_grade else 'Grade 9',
            'department_id': lib_dept.id if lib_dept else False,
            'class_section': sec,
            'state': 'active',
            'max_borrow_limit': 3,
            'joined_date': date.today(),
            'expiry_date': date.today() + timedelta(days=365),
            'email': s.comm_email or s.parent_email or False,
            'phone': s.comm_mobile or s.parent_phone or False,
        }
        
        if existing:
            existing.sudo().write(vals)
            updated_count += 1
            print(f"Updated member: {s.name} ({std_number})")
        else:
            new_m = env['library.member'].sudo().create(vals)
            created_count += 1
            print(f"Created member: {s.name} ({std_number})")
            
    cr.commit()
    print(f"\nDone! Created: {created_count}, Updated: {updated_count}")
