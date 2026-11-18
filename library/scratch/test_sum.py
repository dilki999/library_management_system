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
    
    active_borrows = Borrow.search([
        ('actual_return_date', '=', False),
        ('state', 'in', ['draft', 'issued', 'expired'])
    ])
    
    elib_active = active_borrows.filtered(lambda b: b.borrow_school_library_unit == 'elibrary' or (b.book_id and b.book_id.collection_type == 'electronic'))
    rem_active = active_borrows - elib_active
    
    jr_active = rem_active.filtered(lambda b: (b.borrow_school_library_unit == 'junior') or (not b.borrow_school_library_unit and ((b.member_department_id and b.member_department_id.code in ['EYFS', 'LPRIM', 'UPRIM', 'PRIM']) or (b.member_grade in ['Playgroup', 'Nursery', 'LKG', 'UKG', 'Kindergarten', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5']))))
    sr_active = rem_active - jr_active
    
    print(f"Total Active: {len(active_borrows)}")
    print(f"Junior Active: {len(jr_active)}")
    print(f"Senior Active: {len(sr_active)}")
    print(f"E-Library Active: {len(elib_active)}")
    print(f"Sum check: {len(jr_active) + len(sr_active) + len(elib_active)} == {len(active_borrows)}")
