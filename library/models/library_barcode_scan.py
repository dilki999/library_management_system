# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import re

class LibraryBarcodeScan(models.TransientModel):
    _name = 'library.barcode.scan'
    _description = 'Library Quick Barcode Circulation Terminal'
    _inherit = ['barcodes.barcode_events_mixin']
    _rec_name = 'name'

    name = fields.Char(string='Terminal', default='Library Circulation Terminal')

    mode = fields.Selection([
        ('auto', 'Smart Auto-Detect'),
        ('return', 'Quick Return (1-Scan)'),
        ('issue', 'Quick Issue (Student + Book)'),
        ('renew', 'Quick Renew'),
    ], string='Circulation Mode', default='auto', required=True)

    barcode_input = fields.Char(string='Barcode or ISBN or Student ID', help='Scan or type barcode here and press Enter')

    # Selected / Scanned Student Details
    member_id = fields.Many2one('library.member', string='Scanned Student')
    member_name = fields.Char(related='member_id.name', string='Student Name', readonly=True)
    member_number = fields.Char(related='member_id.member_number', string='Student Card Number', readonly=True)
    student_id_number = fields.Char(related='member_id.student_id_number', string='Student ID', readonly=True)
    member_grade = fields.Selection(related='member_id.grade', string='Grade', readonly=True)
    member_class_section = fields.Selection(related='member_id.class_section', string='Class Section', readonly=True)
    member_state = fields.Selection(related='member_id.state', string='Student Status', readonly=True)
    member_blocked_reason = fields.Char(related='member_id.block_reason_display', string='Blocked Reason', readonly=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    member_active_loans = fields.Integer(related='member_id.active_borrow_count', string='Active Loans', readonly=True)
    member_unpaid_fines = fields.Monetary(related='member_id.unpaid_fines_total', currency_field='currency_id', string='Unpaid Fines (Rs.)', readonly=True)
    member_image = fields.Image(related='member_id.avatar_image', string='Photo', readonly=True)

    # Last Scanned Book Details
    book_id = fields.Many2one('library.book', string='Last Scanned Book')
    book_title = fields.Char(related='book_id.name', string='Book Title', readonly=True)
    book_author = fields.Char(related='book_id.author_display', string='Author', readonly=True)
    book_isbn = fields.Char(related='book_id.isbn', string='ISBN', readonly=True)
    book_available_qty = fields.Integer(related='book_id.available_qty', string='Available Stock', readonly=True)
    book_total_qty = fields.Integer(related='book_id.total_qty', string='Total Copies', readonly=True)
    book_category = fields.Char(related='book_id.category_id.name', string='Category', readonly=True)
    book_price = fields.Monetary(related='book_id.book_price', currency_field='currency_id', string='Book Price (Rs.)', readonly=True)
    book_language = fields.Selection(related='book_id.language', string='Language', readonly=True)
    book_cover = fields.Image(related='book_id.cover_image', string='Book Cover', readonly=True)

    # Feedback message
    message_type = fields.Selection([
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('danger', 'Action Blocked'),
    ], string='Message Type', default='info')
    status_message = fields.Char(
        string='Scanner Status',
        default='Ready to scan. Scan student card (e.g. LIB-0001, GRA-10-A-001) or Book barcode (ISBN).'
    )

    # Session Transaction History
    scan_line_ids = fields.One2many('library.barcode.scan.line', 'scan_id', string='Scan History')
    session_items_count = fields.Integer(string='Processed Today', compute='_compute_session_stats')

    @api.depends('scan_line_ids')
    def _compute_session_stats(self):
        for rec in self:
            rec.session_items_count = len(rec.scan_line_ids)

    @api.onchange('member_id')
    def _onchange_member_id(self):
        if self.member_id:
            if self.member_id.state == 'blocked':
                self.message_type = 'danger'
                self.status_message = f"BLOCKED STUDENT: {self.member_id.name} - Reason: {self.member_id.block_reason_display or 'Restricted'}"
            else:
                self.message_type = 'info'
                self.status_message = f"Student Selected: {self.member_id.name} ({self.member_id.grade or ''} - Class {self.member_id.class_section or ''}). Ready to issue."

    @api.onchange('book_id')
    def _onchange_book_id(self):
        if self.book_id:
            self._process_book_scan(self.book_id)

    @api.onchange('barcode_input')
    def _onchange_barcode_input(self):
        if self.barcode_input:
            raw_code = self.barcode_input.strip()
            self.barcode_input = False
            self._process_code(raw_code)

    def on_barcode_scanned(self, barcode):
        """Standard Odoo Barcode event listener (called by barcodes.barcode_events_mixin)."""
        if barcode:
            raw_code = barcode.strip()
            self.barcode_input = False
            self._process_code(raw_code)

    def action_process_scan(self):
        if self.barcode_input:
            raw_code = self.barcode_input.strip()
            self.barcode_input = False
            self._process_code(raw_code)

    def _process_code(self, raw_code):
        if not raw_code:
            return

        Member = self.env['library.member']
        Book = self.env['library.book']

        # 1. Check if barcode matches a Student / Member
        matched_member = Member.search([
            '|', '|',
            ('member_number', '=ilike', raw_code),
            ('student_id_number', '=ilike', raw_code),
            ('name', '=ilike', raw_code)
        ], limit=1)

        if matched_member:
            self.member_id = matched_member
            if matched_member.state == 'blocked':
                self.message_type = 'danger'
                self.status_message = f"BLOCKED STUDENT: {matched_member.name} ({matched_member.student_id_number or matched_member.member_number}) - Reason: {matched_member.block_reason_display or 'Restricted'}"
            else:
                self.message_type = 'info'
                self.status_message = f"Student Identified: {matched_member.name} ({matched_member.grade or ''} - Class {matched_member.class_section or ''}). Ready to issue book."
            return

        # 2. Check if barcode matches a Book
        matched_book = Book.search([
            '|',
            ('isbn', '=ilike', raw_code),
            ('name', '=ilike', raw_code)
        ], limit=1)

        if not matched_book:
            clean_code = raw_code.replace('-', '').replace(' ', '')
            all_books = Book.search([('isbn', '!=', False)])
            for b in all_books:
                if b.isbn and b.isbn.replace('-', '').replace(' ', '') == clean_code:
                    matched_book = b
                    break

        if not matched_book:
            if raw_code.isdigit():
                matched_book = Book.browse(int(raw_code)).exists()

        if matched_book:
            # Auto-enrich metadata if book is missing cover or authors
            if not matched_book.cover_image or not matched_book.author_ids:
                try:
                    matched_book.action_fetch_metadata()
                except Exception:
                    pass
            self.book_id = matched_book
            self._process_book_scan(matched_book)
            return

        # 3. Check if barcode is an ISBN (10 or 13 digits) and auto-fetch metadata from online registry!
        clean_isbn = re.sub(r'[^0-9X]', '', str(raw_code).upper())
        if len(clean_isbn) in (10, 13) or raw_code.startswith(('978', '979')):
            try:
                new_book = Book.create({
                    'name': f"Book {raw_code}",
                    'isbn': raw_code,
                    'item_type': 'book',
                    'collection_type': 'physical',
                    'total_qty': 1,
                    'available_qty': 1,
                })
                try:
                    new_book.action_fetch_metadata()
                except Exception:
                    pass
                self.book_id = new_book
                self.message_type = 'success'
                self.status_message = f"🎉 New Book Auto-Registered: '{new_book.name}' by {new_book.author_display or 'Author'} with Cover Image & Metadata! Ready to circulate."
                self._process_book_scan(new_book)
                return
            except Exception as e:
                self.message_type = 'warning'
                self.status_message = f"Scanned ISBN '{raw_code}' not found locally, and online registry search failed ({str(e)})."
                return

        # 4. Not recognized
        self.message_type = 'warning'
        self.status_message = f"Unrecognized Barcode: '{raw_code}'. No matching Student Card or Book ISBN found."

    def _process_book_scan(self, book):
        Borrow = self.env['library.borrow']
        active_loans = Borrow.search([
            ('book_id', '=', book.id),
            ('state', 'in', ['issued', 'expired'])
        ], order='borrow_date asc')

        current_mode = self.mode

        # Smart Auto Mode Logic
        if current_mode == 'auto':
            if active_loans and not self.member_id:
                # No student loaded, but book has active loan -> auto return the oldest active loan
                self._execute_return(active_loans[0])
                return
            elif self.member_id:
                # Student is loaded -> check if this student currently has this book (return it) or wants to borrow it (issue it)
                student_loan = active_loans.filtered(lambda l: l.member_id.id == self.member_id.id)
                if student_loan:
                    self._execute_return(student_loan[0])
                else:
                    self._execute_issue(book, self.member_id)
                return
            else:
                # No student loaded and no active loan -> prompt to select student
                if book.available_qty > 0:
                    self.message_type = 'info'
                    self.status_message = f"Book Ready: '{book.name}' ({book.available_qty} copies available). Please scan Student Card to issue."
                else:
                    self.message_type = 'warning'
                    self.status_message = f"Book '{book.name}' is Out of Stock (0 available)."
                return

        # Explicit Quick Return Mode
        elif current_mode == 'return':
            if not active_loans:
                self.message_type = 'warning'
                self.status_message = f"Book '{book.name}' (ISBN: {book.isbn}) has no active issued loans to return."
                return
            
            # If student is selected, match that student's loan; otherwise return first loan
            target_loan = active_loans[0]
            if self.member_id:
                student_loan = active_loans.filtered(lambda l: l.member_id.id == self.member_id.id)
                if student_loan:
                    target_loan = student_loan[0]

            self._execute_return(target_loan)

        # Explicit Quick Issue Mode
        elif current_mode == 'issue':
            if not self.member_id:
                self.message_type = 'warning'
                self.status_message = f"Please scan or select Student Card first before issuing '{book.name}'."
                return
            self._execute_issue(book, self.member_id)

        # Explicit Quick Renew Mode
        elif current_mode == 'renew':
            if not active_loans:
                self.message_type = 'warning'
                self.status_message = f"Book '{book.name}' has no active loan to renew."
                return
            target_loan = active_loans[0]
            if self.member_id:
                student_loan = active_loans.filtered(lambda l: l.member_id.id == self.member_id.id)
                if student_loan:
                    target_loan = student_loan[0]
            self._execute_renew(target_loan)

    def _execute_return(self, borrow_rec):
        try:
            book = borrow_rec.book_id
            member = borrow_rec.member_id
            
            # Perform return
            borrow_rec.action_return_book()
            
            fine_val = getattr(borrow_rec, 'late_fee_amount', 0.0) or getattr(borrow_rec, 'fine_amount', 0.0) or 0.0
            fine_text = f" | Fine: Rs. {fine_val:.2f}" if fine_val > 0 else " | No Fine"
            msg = f"RETURNED: '{book.name}' from {member.name} ({member.student_id_number or member.member_number}){fine_text}. Stock restored ({book.available_qty} in stock)."
            
            self.message_type = 'success'
            self.status_message = msg

            # Log line
            if self.id and not isinstance(self.id, models.NewId):
                self.env['library.barcode.scan.line'].create({
                    'scan_id': self.id,
                    'action_type': 'return',
                    'book_id': book.id,
                    'member_id': member.id,
                    'fine_amount': fine_val,
                    'status': 'success',
                    'notes': f"Returned. Stock updated to {book.available_qty}.",
                })
        except Exception as e:
            self.message_type = 'danger'
            self.status_message = f"Error returning book: {str(e)}"

    def _execute_issue(self, book, member):
        try:
            # 1. Validation: Blocked member
            if member.state == 'blocked':
                reason_str = member.block_reason_display or 'Account restricted'
                self.message_type = 'danger'
                self.status_message = f"CANNOT ISSUE: Student {member.name} is BLOCKED! Reason: {reason_str}"
                if self.id and not isinstance(self.id, models.NewId):
                    self.env['library.barcode.scan.line'].create({
                        'scan_id': self.id,
                        'action_type': 'issue',
                        'book_id': book.id,
                        'member_id': member.id,
                        'status': 'failed',
                        'notes': f"Failed: Member is blocked ({reason_str}).",
                    })
                return

            # 2. Validation: Borrow Limit
            limit = member.max_borrow_limit or 3
            if member.active_borrow_count >= limit:
                self.message_type = 'danger'
                self.status_message = f"LIMIT REACHED: {member.name} already has {member.active_borrow_count}/{limit} active borrowed books (Max limit is 3 books)."
                if self.id and not isinstance(self.id, models.NewId):
                    self.env['library.barcode.scan.line'].create({
                        'scan_id': self.id,
                        'action_type': 'issue',
                        'book_id': book.id,
                        'member_id': member.id,
                        'status': 'failed',
                        'notes': f"Failed: Borrow limit reached ({member.active_borrow_count}/{limit}).",
                    })
                return

            # 3. Validation: Out of stock
            if book.available_qty <= 0:
                self.message_type = 'danger'
                self.status_message = f"OUT OF STOCK: '{book.name}' has 0 available copies in library stock."
                if self.id and not isinstance(self.id, models.NewId):
                    self.env['library.barcode.scan.line'].create({
                        'scan_id': self.id,
                        'action_type': 'issue',
                        'book_id': book.id,
                        'member_id': member.id,
                        'status': 'failed',
                        'notes': "Failed: Book out of stock.",
                    })
                return

            # 4. Perform Issue
            issue_duration = 14
            if hasattr(self.env['res.config.settings'], 'get_values'):
                try:
                    ICP = self.env['ir.config_parameter'].sudo()
                    issue_duration = int(ICP.get_param('library.loan_duration_days', default=14))
                except Exception:
                    issue_duration = 14

            borrow = self.env['library.borrow'].create({
                'member_id': member.id,
                'book_id': book.id,
                'borrow_date': fields.Date.today(),
                'return_due_date': fields.Date.today() + timedelta(days=issue_duration),
                'state': 'draft',
            })
            borrow.action_confirm_borrow()

            msg = f"ISSUED: '{book.name}' to {member.name} (Due Date: {borrow.return_due_date}). Remaining stock: {book.available_qty}."
            self.message_type = 'success'
            self.status_message = msg

            # Log line
            if self.id and not isinstance(self.id, models.NewId):
                self.env['library.barcode.scan.line'].create({
                    'scan_id': self.id,
                    'action_type': 'issue',
                    'book_id': book.id,
                    'member_id': member.id,
                    'status': 'success',
                    'notes': f"Issued successfully. Due on {borrow.return_due_date}.",
                })
        except Exception as e:
            self.message_type = 'danger'
            self.status_message = f"Error issuing book: {str(e)}"

    def _execute_renew(self, borrow_rec):
        try:
            new_due = (borrow_rec.return_due_date or fields.Date.today()) + timedelta(days=10)
            borrow_rec.write({'return_due_date': new_due})
            book = borrow_rec.book_id
            member = borrow_rec.member_id
            msg = f"RENEWED: '{book.name}' for {member.name}. New Due Date: {new_due}."
            self.message_type = 'success'
            self.status_message = msg

            if self.id and not isinstance(self.id, models.NewId):
                self.env['library.barcode.scan.line'].create({
                    'scan_id': self.id,
                    'action_type': 'renew',
                    'book_id': book.id,
                    'member_id': member.id,
                    'status': 'success',
                    'notes': f"Renewed. Extended due date to {new_due}.",
                })
        except Exception as e:
            self.message_type = 'danger'
            self.status_message = f"Error renewing loan: {str(e)}"

    def action_clear_student(self):
        self.member_id = False
        self.message_type = 'info'
        self.status_message = 'Student cleared. Ready for next scan.'

    def action_clear_book(self):
        self.book_id = False
        self.message_type = 'info'
        self.status_message = 'Book cleared. Ready for next scan.'

    def action_clear_session(self):
        self.scan_line_ids.unlink()
        self.member_id = False
        self.book_id = False
        self.message_type = 'info'
        self.status_message = 'Session reset. Ready to scan.'


class LibraryBarcodeScanLine(models.TransientModel):
    _name = 'library.barcode.scan.line'
    _description = 'Library Barcode Scan Transaction Line'
    _order = 'create_date desc'

    scan_id = fields.Many2one('library.barcode.scan', string='Scan Session', ondelete='cascade')
    timestamp = fields.Datetime(string='Time', default=fields.Datetime.now)
    action_type = fields.Selection([
        ('issue', 'Issue Book'),
        ('return', 'Return Book'),
        ('renew', 'Renew Book'),
    ], string='Action', required=True)
    book_id = fields.Many2one('library.book', string='Book', required=True)
    book_title = fields.Char(related='book_id.name', string='Book Title', readonly=True)
    member_id = fields.Many2one('library.member', string='Student', required=True)
    member_name = fields.Char(related='member_id.name', string='Student Name', readonly=True)
    fine_amount = fields.Float(string='Fine (Rs.)', default=0.0)
    status = fields.Selection([
        ('success', 'Completed'),
        ('failed', 'Failed / Rejected'),
    ], string='Status', default='success')
    notes = fields.Char(string='Details')
