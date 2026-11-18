import sys
sys.path.insert(0, '.')
import odoo
from odoo import api
from odoo.modules.registry import Registry

odoo.tools.config.parse_config(['-c', 'odoo.conf', '-d', 'DATABASE'])
registry = Registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, odoo.SUPERUSER_ID, {})
    
    # 1. Get member and matching book
    member = env['library.member'].search([], limit=1)
    book = env['library.book'].search([('library_unit', '=', member.library_tier or 'junior'), ('book_price', '>', 0)], limit=1)
    
    print(f"Testing with Book: '{book.name}' - Price: Rs. {book.book_price:,.2f}")
    
    # 2. Create borrow record
    borrow = env['library.borrow'].create({
        'member_id': member.id,
        'book_id': book.id,
        'is_damaged': False,
    })
    
    print(f"Initial State -> Damaged: {borrow.is_damaged}, Damage Fine: Rs. {borrow.damage_fine_amount:,.2f}, Total Fine: Rs. {borrow.total_fine_amount:,.2f}")
    
    # 3. Simulate clicking damaged checkbox
    borrow.is_damaged = True
    borrow._onchange_is_damaged()
    borrow._compute_damage_fine_amount()
    borrow._compute_total_fine_amount()
    borrow._compute_fine_reason()
    print(f"When Damaged Clicked -> Damaged: {borrow.is_damaged}, Damage Fine: Rs. {borrow.damage_fine_amount:,.2f}, Total Fine: Rs. {borrow.total_fine_amount:,.2f}, Reason: '{borrow.fine_reason}'")
    assert borrow.damage_fine_amount == book.book_price, "Damage fine should equal book price!"
    assert borrow.total_fine_amount == book.book_price, "Total fine should equal book price!"
    
    # 4. Simulate unchecking damaged checkbox
    borrow.is_damaged = False
    borrow._onchange_is_damaged()
    borrow._compute_damage_fine_amount()
    borrow._compute_total_fine_amount()
    borrow._compute_fine_reason()
    print(f"When Damaged Unchecked -> Damaged: {borrow.is_damaged}, Damage Fine: Rs. {borrow.damage_fine_amount:,.2f}, Total Fine: Rs. {borrow.total_fine_amount:,.2f}, Reason: '{borrow.fine_reason}'")
    assert borrow.damage_fine_amount == 0.0, "Damage fine should be 0 when unchecked!"
    assert borrow.total_fine_amount == 0.0, "Total fine should be 0 when unchecked!"
    
    # Rollback test
    cr.rollback()
    print("\n✅ All tests passed successfully!")
