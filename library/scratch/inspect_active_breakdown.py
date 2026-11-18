import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import odoo
import odoo.modules.registry
from odoo import api, SUPERUSER_ID, fields

odoo.tools.config.parse_config(['-c', 'odoo.conf', '-d', 'DATABASE'])
registry = odoo.modules.registry.Registry('DATABASE')
with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    Borrow = env['library.borrow']
    today = fields.Date.today()
    
    active = Borrow.search([('actual_return_date', '=', False), ('state', 'in', ['draft', 'issued', 'expired'])])
    print(f"Total Active Borrows: {len(active)}")
    
    unit_counts = {}
    book_unit_counts = {}
    dept_counts = {}
    
    for b in active:
        unit_counts[b.borrow_school_library_unit] = unit_counts.get(b.borrow_school_library_unit, 0) + 1
        book_unit_counts[b.book_library_unit] = book_unit_counts.get(b.book_library_unit, 0) + 1
        dept_code = b.member_department_id.code if b.member_department_id else 'None'
        dept_counts[dept_code] = dept_counts.get(dept_code, 0) + 1
        
    print("Borrow School Library Unit counts:", unit_counts)
    print("Book Library Unit counts:", book_unit_counts)
    print("Dept code counts:", dept_counts)
