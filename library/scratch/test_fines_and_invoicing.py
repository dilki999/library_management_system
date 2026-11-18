import odoo
from odoo import api, fields
from datetime import timedelta

odoo.tools.config.parse_config(['-c', 'odoo.conf', '-d', 'DATABASE'])
registry = odoo.registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, odoo.SUPERUSER_ID, {})

    print("=== 1. VERIFYING FINES MENUS & ACTIONS ===")
    junior_menu = env.ref('library.menu_fines_junior_library', raise_if_not_found=False)
    senior_menu = env.ref('library.menu_fines_senior_library', raise_if_not_found=False)
    print(f"Junior Library Fines Menu: {junior_menu.name if junior_menu else 'NOT FOUND'}")
    print(f"Senior Library Fines Menu: {senior_menu.name if senior_menu else 'NOT FOUND'}")

    act_junior = env.ref('library.action_library_fines_junior', raise_if_not_found=False)
    act_senior = env.ref('library.action_library_fines_senior', raise_if_not_found=False)
    print(f"Junior Action: {act_junior.name if act_junior else 'NOT FOUND'}, Domain: {act_junior.domain if act_junior else ''}")
    print(f"Senior Action: {act_senior.name if act_senior else 'NOT FOUND'}, Domain: {act_senior.domain if act_senior else ''}")

    print("\n=== 2. TESTING FINE AUTO-CALCULATION & SETTLEMENT INVOICE ===")
    # Find a junior student and a senior student
    junior_student = env['library.member'].search([('library_tier', '=', 'junior'), ('email', '!=', False)], limit=1)
    if not junior_student:
        junior_student = env['library.member'].search([('library_tier', '=', 'junior')], limit=1)
        if junior_student:
            junior_student.write({'email': 'junior.student@example.com'})
    
    junior_book = env['library.book'].search([('library_unit', '=', 'junior')], limit=1)
    
    print(f"Junior Student: {junior_student.name} (Tier: {junior_student.library_tier}, Grade: {junior_student.grade}, Class: {junior_student.student_class})")
    print(f"Junior Book: {junior_book.name} (Unit: {junior_book.library_unit})")

    # Create an overdue loan for Junior Student
    borrow = env['library.borrow'].create({
        'member_id': junior_student.id,
        'book_id': junior_book.id,
        'borrow_date': fields.Date.today() - timedelta(days=20),
        'return_due_date': fields.Date.today() - timedelta(days=5),
        'daily_due_rate': 15.0,
        'state': 'issued',
    })
    borrow._compute_days_overdue()
    borrow._compute_late_fee_amount()
    borrow._compute_fine_state()

    print(f"Loan Created: {borrow.name}")
    print(f"Days Overdue (Auto-computed): {borrow.days_overdue} days")
    print(f"Late Fee Amount (Auto-computed): Rs. {borrow.late_fee_amount}")
    print(f"Fine Status: {borrow.fine_state}")

    # Now simulate Settle Fine (action_pay_fine)
    borrow.action_pay_fine()
    print(f"After Settlement -> Fine Status: {borrow.fine_state}, Paid Date: {borrow.fine_paid_date}")
    
    inv = borrow.invoice_id
    if inv:
        print(f"Invoice Created: {inv.name}")
        print(f"Invoice Ref: {inv.ref}")
        print(f"Invoice Line: {inv.invoice_line_ids[0].name}")
        print(f"Invoice Narration:\n{inv.narration}")
    else:
        print("ERROR: Invoice was not created!")

    # Check if mail was created
    mail = env['mail.mail'].search([('res_id', '=', borrow.id), ('model', '=', 'library.borrow')], order='id desc', limit=1)
    if mail:
        print(f"\nMail Generated: Subject: {mail.subject}")
        print(f"Recipient: {mail.email_to}")
        print(f"Attachment Count: {len(mail.attachment_ids)}")
        print("Verification SUCCESSFUL!")
    else:
        print("WARNING: Mail record not found.")

    # Rollback scratch test data
    cr.rollback()
    print("\nTest completed & database rolled back cleanly.")
