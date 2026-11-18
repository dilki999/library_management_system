# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'c:\Users\MKT\OneDrive\Desktop\Odoo\branch')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID
from datetime import date, timedelta

odoo.tools.config.parse_config(['-c', r'c:\Users\MKT\OneDrive\Desktop\Odoo\branch\odoo.conf'])
registry = Registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # 1. Ensure current institution is University if desired or check default university
    itype = env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')
    print(f"Current institution_type in settings: {itype}")

    # Universities
    nsbm = env['library.school'].search([('name', 'ilike', 'NSBM')], limit=1)
    sliit = env['library.school'].search([('name', 'ilike', 'SLIIT')], limit=1)
    cinec = env['library.school'].search([('name', 'ilike', 'CINEC')], limit=1)
    iit = env['library.school'].search([('name', 'ilike', 'IIT')], limit=1)

    primary_uni = nsbm or sliit or cinec
    print(f"Primary University for demo: {primary_uni.name if primary_uni else 'None'}")

    # Faculties
    fac_comp = env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'FCT'), ('name', 'ilike', 'Computing')], limit=1)
    fac_bus = env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', 'in', ['BUS', 'FBM']), ('name', 'ilike', 'Business')], limit=1)
    fac_eng = env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'FOE'), ('name', 'ilike', 'Engineering')], limit=1)
    fac_sci = env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'SCI'), ('name', 'ilike', 'Science')], limit=1)

    # Degree Programs
    deg_se = env['library.degree.program'].search([('name', 'ilike', 'Software')], limit=1)
    deg_cs = env['library.degree.program'].search([('name', 'ilike', 'Computer Science')], limit=1) or deg_se
    deg_it = env['library.degree.program'].search([('name', 'ilike', 'Information Technology')], limit=1) or deg_se
    deg_bus = env['library.degree.program'].search([('name', 'ilike', 'Business')], limit=1)
    deg_eng = env['library.degree.program'].search([('name', 'ilike', 'Civil')], limit=1) or env['library.degree.program'].search([('name', 'ilike', 'Engineering')], limit=1)

    demo_undergrads = [
        # Computing Undergrads
        {'name': 'Kavindu Sandeepa Jayawardena', 'id_num': 'NSBM-UG-24-1001', 'uni': nsbm or primary_uni, 'fac': fac_comp, 'deg': deg_se, 'batch': '24.1', 'year': 'y2s1'},
        {'name': 'Dinithi Oshadi Perera', 'id_num': 'NSBM-UG-24-1002', 'uni': nsbm or primary_uni, 'fac': fac_comp, 'deg': deg_cs, 'batch': '24.1', 'year': 'y2s1'},
        {'name': 'Thisara Gimhana Wickramasinghe', 'id_num': 'NSBM-UG-23-2050', 'uni': nsbm or primary_uni, 'fac': fac_comp, 'deg': deg_it, 'batch': '23.2', 'year': 'y3s1'},
        {'name': 'Chamodi Bhagya Senanayake', 'id_num': 'SLIIT-IT-23-1102', 'uni': sliit or primary_uni, 'fac': fac_comp, 'deg': deg_se, 'batch': '23.1', 'year': 'y3s2'},
        {'name': 'Shehan Malinda Fernando', 'id_num': 'SLIIT-IT-24-3012', 'uni': sliit or primary_uni, 'fac': fac_comp, 'deg': deg_cs, 'batch': '24.2', 'year': 'y1s2'},
        {'name': 'Nadeesha Kaushalya Ranasinghe', 'id_num': 'NSBM-UG-25-0105', 'uni': nsbm or primary_uni, 'fac': fac_comp, 'deg': deg_se, 'batch': '25.1', 'year': 'y1s1'},

        # Business & Management Undergrads
        {'name': 'Janith Rashmika Gunaratne', 'id_num': 'NSBM-BM-24-2101', 'uni': nsbm or primary_uni, 'fac': fac_bus, 'deg': deg_bus, 'batch': '24.1', 'year': 'y2s1'},
        {'name': 'Hansika Dilrukshi Samarasinghe', 'id_num': 'NSBM-BM-23-1450', 'uni': nsbm or primary_uni, 'fac': fac_bus, 'deg': deg_bus, 'batch': '23.1', 'year': 'y3s2'},
        {'name': 'Oshada Nimesh Karunaratne', 'id_num': 'SLIIT-BM-24-5011', 'uni': sliit or primary_uni, 'fac': fac_bus, 'deg': deg_bus, 'batch': '24.2', 'year': 'y1s2'},
        {'name': 'Poornima Tharushi Weerakkody', 'id_num': 'CINEC-BM-25-1020', 'uni': cinec or primary_uni, 'fac': fac_bus, 'deg': deg_bus, 'batch': '25.1', 'year': 'y1s1'},

        # Engineering Undergrads
        {'name': 'Ravindu Lakshan Abeykoon', 'id_num': 'NSBM-EN-23-3011', 'uni': nsbm or primary_uni, 'fac': fac_eng, 'deg': deg_eng, 'batch': '23.2', 'year': 'y3s1'},
        {'name': 'Anuki Nimasha Dissanayake', 'id_num': 'SLIIT-EN-24-4055', 'uni': sliit or primary_uni, 'fac': fac_eng, 'deg': deg_eng, 'batch': '24.1', 'year': 'y2s1'},
        {'name': 'Sachintha Maduranga Bandara', 'id_num': 'CINEC-EN-24-1188', 'uni': cinec or primary_uni, 'fac': fac_eng, 'deg': deg_eng, 'batch': '24.2', 'year': 'y1s2'},

        # Applied Sciences Undergrads
        {'name': 'Minoli Shashikala Perera', 'id_num': 'NSBM-SC-24-7021', 'uni': nsbm or primary_uni, 'fac': fac_sci, 'deg': deg_cs, 'batch': '24.1', 'year': 'y2s1'},
        {'name': 'Kasun Dananjaya Jayasuriya', 'id_num': 'IIT-SC-25-0044', 'uni': iit or primary_uni, 'fac': fac_sci, 'deg': deg_se, 'batch': '25.1', 'year': 'y1s1'},
    ]

    Member = env['library.member']
    created_count = 0
    members_created = []

    for item in demo_undergrads:
        existing = Member.search([('student_id_number', '=', item['id_num'])], limit=1)
        if not existing:
            vals = {
                'name': item['name'],
                'student_id_number': item['id_num'],
                'member_number': f"CARD-{item['id_num']}",
                'institution_type': 'university',
                'member_category': 'student',
                'school_id': item['uni'].id if item['uni'] else False,
                'department_id': item['fac'].id if item['fac'] else False,
                'degree_program_id': item['deg'].id if item['deg'] else False,
                'batch': item['batch'],
                'academic_year': item['year'],
                'state': 'active',
                'max_borrow_limit': 3,
            }
            m = Member.create(vals)
            members_created.append(m)
            created_count += 1
        else:
            members_created.append(existing)

    print(f"Created {created_count} new university undergraduates.")

    # Create some active borrowings and history for university members
    Borrow = env['library.borrow']
    Book = env['library.book']
    uni_books = Book.search([('library_unit', 'in', ['central', 'faculty', 'departmental', 'research'])], limit=10)
    if not uni_books:
        uni_books = Book.search([], limit=10)

    today = date.today()
    borrows_created = 0
    for i, mem in enumerate(members_created[:8]):
        b = uni_books[i % len(uni_books)]
        # Check existing active borrow
        exist_borrow = Borrow.search([('member_id', '=', mem.id), ('book_id', '=', b.id), ('state', '=', 'issued')], limit=1)
        if not exist_borrow and b.available_qty > 0:
            Borrow.create({
                'member_id': mem.id,
                'book_id': b.id,
                'borrow_date': today - timedelta(days=5),
                'return_due_date': today + timedelta(days=9),
                'state': 'issued',
                'borrow_school_library_unit': b.library_unit or 'central',
            })
            borrows_created += 1

    print(f"Created {borrows_created} active borrowings for university undergrads.")
    cr.commit()
    print("Database transaction committed successfully!")
