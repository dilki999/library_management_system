import sys
sys.path.insert(0, r'C:\Odoo\odoo-19')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID
from datetime import date, timedelta

odoo.tools.config.parse_config(['-c', r'C:\Odoo\odoo-19\odoo.conf'])
registry = Registry('ilma_dev')

TEACHERS_DATA = [
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Fareeda Wahab',
        'staff_number': 'EMP-1001',
        'staff_type': 'academic',
        'designation': 'principal',
        'subject': 'science',
        'email': 'principal@ilma.edu.lk',
        'phone': '+94 11 251 3770',
        'dept_code': 'USEC',
    },
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Razeena Mohideen',
        'staff_number': 'EMP-1002',
        'staff_type': 'academic',
        'designation': 'deputy_principal',
        'subject': 'english_literature',
        'email': 'razeena.m@ilma.edu.lk',
        'phone': '+94 77 123 4501',
        'dept_code': 'USEC',
    },
    {
        'title': 'ms',
        'display_title': 'Ms.',
        'x_title': 'ms',
        'name': 'Fathima Zahra',
        'staff_number': 'EMP-1003',
        'staff_type': 'academic',
        'designation': 'senior_teacher',
        'subject': 'biology',
        'email': 'zahra.f@ilma.edu.lk',
        'phone': '+94 77 123 4502',
        'dept_code': 'USEC',
    },
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Ayesha Razik',
        'staff_number': 'EMP-1004',
        'staff_type': 'academic',
        'designation': 'teacher',
        'subject': 'mathematics',
        'email': 'ayesha.r@ilma.edu.lk',
        'phone': '+94 77 123 4503',
        'dept_code': 'USEC',
    },
    {
        'title': 'ms',
        'display_title': 'Ms.',
        'x_title': 'ms',
        'name': 'Zainab Imtiaz',
        'staff_number': 'EMP-1005',
        'staff_type': 'academic',
        'designation': 'teacher',
        'subject': 'english_language',
        'email': 'zainab.i@ilma.edu.lk',
        'phone': '+94 77 123 4504',
        'dept_code': 'MID',
    },
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Shazna Nazeer',
        'staff_number': 'EMP-1006',
        'staff_type': 'academic',
        'designation': 'it_instructor',
        'subject': 'ict',
        'email': 'shazna.n@ilma.edu.lk',
        'phone': '+94 77 123 4505',
        'dept_code': 'USEC',
    },
    {
        'title': 'ms',
        'display_title': 'Ms.',
        'x_title': 'ms',
        'name': 'Maryam Careem',
        'staff_number': 'EMP-1007',
        'staff_type': 'academic',
        'designation': 'teacher',
        'subject': 'commerce',
        'email': 'maryam.c@ilma.edu.lk',
        'phone': '+94 77 123 4506',
        'dept_code': 'SSEC',
    },
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Dilrukshi Perera',
        'staff_number': 'EMP-1008',
        'staff_type': 'academic',
        'designation': 'teacher',
        'subject': 'sinhala_language',
        'email': 'dilrukshi.p@ilma.edu.lk',
        'phone': '+94 77 123 4507',
        'dept_code': 'MID',
    },
    {
        'title': 'ms',
        'display_title': 'Ms.',
        'x_title': 'ms',
        'name': 'Hafsa Kamil',
        'staff_number': 'EMP-1009',
        'staff_type': 'academic',
        'designation': 'primary_teacher',
        'subject': 'mathematics',
        'email': 'hafsa.k@ilma.edu.lk',
        'phone': '+94 77 123 4508',
        'dept_code': 'UPRIM',
    },
    {
        'title': 'mrs',
        'display_title': 'Mrs.',
        'x_title': 'ms',
        'name': 'Nuskiya Sheriff',
        'staff_number': 'STF-001',
        'staff_type': 'non_academic',
        'designation': 'librarian',
        'subject': False,
        'email': 'librarian@ilma.edu.lk',
        'phone': '+94 77 123 4509',
        'dept_code': 'USEC',
    },
]

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    school = env['library.school'].search([('code', '=', 'ILMA')], limit=1)
    if not school:
        school = env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1)
        
    print(f"School: {school.name} (id={school.id})")
    
    for idx, t in enumerate(TEACHERS_DATA, 1):
        full_name = f"{t['display_title']} {t['name']}"
        staff_num = t['staff_number']
        
        # 1. Create or get hr.employee
        emp = env['hr.employee'].search([
            '|', ('name', '=ilike', full_name),
            ('name', '=ilike', t['name'])
        ], limit=1)
        
        emp_vals = {
            'name': full_name,
            'work_email': t['email'],
            'work_phone': t['phone'],
            'x_staff_number': staff_num,
            'x_title': t['x_title'],
            'x_staff_type': t['staff_type'],
        }
        
        if emp:
            emp.sudo().write(emp_vals)
            print(f"Updated Employee: {full_name}")
        else:
            emp = env['hr.employee'].sudo().create(emp_vals)
            print(f"Created Employee: {full_name}")
            
        # 2. Staff Code in library.staff.code
        code_rec = env['library.staff.code'].search([('name', '=', staff_num)], limit=1)
        if not code_rec:
            code_rec = env['library.staff.code'].create({
                'name': staff_num,
                'description': f"{full_name}"
            })
            
        # 3. Resolve library department
        lib_dept = env['library.department'].search([('code', '=', t['dept_code'])], limit=1)
        
        # 4. Create or update library.member for School Teachers
        tid = f"TID-{idx:03d}"
        lib_member = env['library.member'].search([
            '|', ('employee_code', '=', staff_num),
            ('name', '=ilike', full_name)
        ], limit=1)
        
        member_vals = {
            'name': full_name,
            'member_category': 'teacher',
            'institution_type': 'school',
            'school_id': school.id,
            'school_name': school.name,
            'department_id': lib_dept.id if lib_dept else False,
            'educator_title': t['title'],
            'educator_designation': t['designation'],
            'teaching_subject': t['subject'],
            'employee_code': staff_num,
            'staff_code_id': code_rec.id,
            'student_id_number': tid,
            'member_number': tid,
            'max_borrow_limit': 10,
            'is_educator': True,
            'state': 'active',
            'joined_date': date.today(),
            'expiry_date': date.today() + timedelta(days=365 * 2),
            'email': t['email'],
            'phone': t['phone'],
        }
        
        if lib_member:
            lib_member.sudo().write(member_vals)
            print(f"Updated Library Member Teacher: {full_name} ({tid})")
        else:
            new_m = env['library.member'].sudo().create(member_vals)
            print(f"Created Library Member Teacher: {full_name} ({tid})")
            
    cr.commit()
    print("\nAll teachers and staff seeded in Employees and synced to Library successfully!")
