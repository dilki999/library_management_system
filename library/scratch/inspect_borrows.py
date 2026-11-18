import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import odoo
import odoo.modules.registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', 'odoo.conf', '-d', 'DATABASE'])
registry = odoo.modules.registry.Registry('DATABASE')
with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    Borrow = env['library.borrow']
    borrows = Borrow.search([])
    print(f"Total borrows in DB: {len(borrows)}")
    state_counts = {}
    for b in borrows:
        state_counts[b.state] = state_counts.get(b.state, 0) + 1
    print("State counts:", state_counts)
    
    for b in borrows[:15]:
        print(f"ID: {b.id}, State: {b.state}, Book: {b.book_id.name if b.book_id else 'None'}, Member: {b.member_id.name if b.member_id else 'None'}, Dept: {b.member_department_id.name if b.member_department_id else 'None'} ({b.member_department_id.code if b.member_department_id else ''}), Grade: {b.member_grade}, BorrowDate: {b.borrow_date}, ReturnDue: {b.return_due_date}, ReturnDate: {b.actual_return_date}, FineState: {b.fine_state}, Fine: {b.total_fine_amount}")
