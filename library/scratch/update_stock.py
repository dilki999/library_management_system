import sys
sys.path.insert(0, '.')
import odoo
from odoo import api
from odoo.modules.registry import Registry

odoo.tools.config.parse_config(['-c', 'odoo.conf', '-d', 'DATABASE'])
registry = Registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, odoo.SUPERUSER_ID, {})
    books = env['library.book'].search([])
    for book in books:
        book.total_qty = 5
        book._compute_quantities()
        book._compute_state()
    cr.commit()
    print(f"Successfully updated {len(books)} books with Total Copies = 5!")
