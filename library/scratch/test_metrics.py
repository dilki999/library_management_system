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
    Member = env['library.member']
    today = fields.Date.today()
    
    Borrow._cron_update_overdue_and_fines()
    
    active_borrows = Borrow.search([
        ('actual_return_date', '=', False),
        ('state', 'in', ['draft', 'issued', 'expired'])
    ])
    overdue_borrows = Borrow.search([
        ('actual_return_date', '=', False),
        '|',
        ('state', '=', 'expired'),
        '&',
        ('return_due_date', '<', today),
        ('state', 'in', ['draft', 'issued'])
    ])
    
    print(f"Active Loans Count: {len(active_borrows)}")
    print(f"Overdue Loans Count: {len(overdue_borrows)}")
    
    # 6 sections
    eyfs = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code == 'EYFS') or (b.member_grade in ['Playgroup', 'Nursery', 'LKG', 'UKG', 'Kindergarten']) or (b.borrow_grade in ['Playgroup', 'Nursery', 'LKG', 'UKG', 'Kindergarten'])))
    lprim = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['LPRIM', 'PRIM']) or (b.member_grade in ['Grade 1', 'Grade 2']) or (b.borrow_grade in ['Grade 1', 'Grade 2'])))
    uprim = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code == 'UPRIM') or (b.member_grade in ['Grade 3', 'Grade 4', 'Grade 5']) or (b.borrow_grade in ['Grade 3', 'Grade 4', 'Grade 5'])))
    mid = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code == 'MID') or (b.member_grade in ['Grade 6', 'Grade 7', 'Grade 8']) or (b.borrow_grade in ['Grade 6', 'Grade 7', 'Grade 8'])))
    usec = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code == 'USEC') or (b.member_grade in ['Grade 9', 'Grade 10']) or (b.borrow_grade in ['Grade 9', 'Grade 10'])))
    ssec = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['SSEC', 'SEN']) or (b.member_grade in ['Grade 11', 'Grade 12', 'Grade 13']) or (b.borrow_grade in ['Grade 11', 'Grade 12', 'Grade 13'])))
    
    print(f"Sections Loans -> EYFS: {eyfs}, Lower Prim: {lprim}, Upper Prim: {uprim}, Middle: {mid}, Upper Sec: {usec}, Senior Sec: {ssec}")
