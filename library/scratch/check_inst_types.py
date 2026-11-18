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
    Member = env['library.member']
    print("Member institution types:", {t: Member.search_count([('institution_type', '=', t)]) for t in ['school', 'university', 'public']})
    print("Borrow institution types:", {t: Borrow.search_count([('borrow_institution_type', '=', t)]) for t in ['school', 'university', 'public']})
