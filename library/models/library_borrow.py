import base64
import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta

_logger = logging.getLogger(__name__)

class LibraryBorrow(models.Model):
    _name = 'library.borrow'
    _description = 'Book Issue & Borrow Record'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'barcodes.barcode_events_mixin']
    _order = 'borrow_date desc, id desc'

    name = fields.Char(string='Issue Reference', required=True, copy=False, default=lambda self: 'REG/NEW')

    @api.model
    def default_get(self, fields_list):
        res = super(LibraryBorrow, self).default_get(fields_list)
        book_id = res.get('book_id') or self.env.context.get('default_book_id')
        if book_id:
            book = self.env['library.book'].browse(book_id)
            if book.exists():
                res['book_id'] = book.id
                if 'scan_isbn' in fields_list or 'scan_isbn' not in res:
                    res['scan_isbn'] = book.barcode or book.isbn or False
                if 'borrow_item_type' in fields_list or not res.get('borrow_item_type'):
                    res['borrow_item_type'] = book.item_type
                if 'borrow_category_id' in fields_list or not res.get('borrow_category_id'):
                    if book.category_id:
                        res['borrow_category_id'] = book.category_id.id
                if book.collection_type == 'electronic':
                    if 'borrow_school_library_unit' in fields_list or not res.get('borrow_school_library_unit'):
                        res['borrow_school_library_unit'] = 'elibrary'
                    if 'library_unit_filter' in fields_list or not res.get('library_unit_filter'):
                        res['library_unit_filter'] = 'elibrary'
                elif book.library_unit in ['junior', 'senior']:
                    if 'borrow_school_library_unit' in fields_list or not res.get('borrow_school_library_unit'):
                        res['borrow_school_library_unit'] = book.library_unit
                    if 'library_unit_filter' in fields_list or not res.get('library_unit_filter'):
                        res['library_unit_filter'] = book.library_unit
                    if book.library_unit == 'junior' and ('library_unit_school_junior' in fields_list or not res.get('library_unit_school_junior')):
                        res['library_unit_school_junior'] = 'junior'
                    elif book.library_unit == 'senior' and ('library_unit_school_senior' in fields_list or not res.get('library_unit_school_senior')):
                        res['library_unit_school_senior'] = 'senior'
        return res

    scan_isbn = fields.Char(string='ISBN', compute='_compute_scan_isbn', store=True, readonly=False, tracking=True)
    BORROW_ITEM_TYPE_SELECTION = [
        ('all', 'All Materials'),
        ('text_book', 'Text Books'),
        ('reference_book', 'Reference Books'),
        ('encyclopedia', 'Encyclopedia'),
        ('novel', 'Novels'),
        ('past_paper', 'Past Papers'),
        ('research_paper', 'Research Papers'),
        ('newspaper', 'News Papers'),
        ('journal', 'Journals'),
        ('fiction', 'Fiction'),
        ('past_paper_marking', 'Past Papers and Marking Schemes'),
        ('teacher_guide', 'Teacher Guides'),
        ('marking_scheme', 'Marking Schemes'),
        ('lesson_plan', 'Lesson Plans'),
        ('magazine', 'Magazines and Periodicals'),
        ('gazette', 'Gazettes'),
        ('ebook', 'E-Books'),
        ('audiobook', 'Audio Books'),
        ('online_database', 'Online Databases'),
        ('ejournal', 'E-Journals'),
        ('educational_video', 'Documents and Educational Videos'),
        ('digital_past_paper', 'Digital Past Papers and Answer Sheets'),
        ('emagazine', 'E-Magazines'),
        ('enewspaper', 'E-Newspapers'),
        ('digital_map', 'Digital Maps'),
        ('book', 'Book (General)'),
        ('cd', 'CD'),
        ('dvd', 'DVD'),
    ]

    borrow_category_id = fields.Many2one(
        'library.category',
        string='Item Category',
        tracking=True,
    )
    borrow_item_type = fields.Selection(BORROW_ITEM_TYPE_SELECTION, string='Material Type', default='all', tracking=True)

    LIBRARY_UNIT_FILTER_SELECTION = [
        ('all', 'All Units & Branches'),
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
        ('elibrary', 'E-Library'),
        ('central', 'Central Library'),
        ('faculty', 'Faculty Branch'),
        ('departmental', 'Departmental Unit'),
        ('research', 'Research Archives'),
    ]
    library_unit_filter = fields.Selection(
        LIBRARY_UNIT_FILTER_SELECTION,
        string='Library',
        default='junior',
        tracking=True,
    )
    library_unit_school_junior = fields.Selection([
        ('junior', 'Junior Library'),
        ('elibrary', 'E-Library'),
    ], string='Library', default='junior')

    library_unit_school_senior = fields.Selection([
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
        ('elibrary', 'E-Library'),
    ], string='Library', default='senior')

    library_unit_university = fields.Selection([
        ('central', 'Central Library'),
        ('faculty', 'Faculty Branch'),
        ('departmental', 'Departmental Unit'),
        ('research', 'Research Archives'),
        ('elibrary', 'E-Library (Digital)'),
    ], string='Library', default='central')

    borrow_school_library_unit = fields.Selection([
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
        ('central', 'Central Campus Library'),
        ('faculty', 'Faculty Branch Library'),
        ('departmental', 'Departmental Unit'),
        ('research', 'Research Archives'),
        ('elibrary', 'E-Library'),
    ], string='Library', default='junior', tracking=True)

    borrow_section_library_unit = fields.Selection([
        ('junior', 'Junior'),
        ('senior', 'Senior'),
    ], compute='_compute_borrow_section_library_unit', string='Section Filter Unit')

    @api.depends('borrow_school_library_unit')
    def _compute_borrow_section_library_unit(self):
        for rec in self:
            # All 6 school sections (Junior & Senior) are available across School Library
            rec.borrow_section_library_unit = False

    is_junior_only_section = fields.Boolean(
        compute='_compute_is_junior_only_section',
        string='Is Junior Only Section',
    )
    book_id = fields.Many2one(
        'library.book',
        string='Book',
        required=True,
        default=lambda self: self.env.context.get('default_book_id') or False,
        tracking=True,
    )
    book_library_unit = fields.Selection(related='book_id.library_unit', string='Book Unit', readonly=True, store=True)
    book_item_type = fields.Selection(related='book_id.item_type', string='Material Type', readonly=True, store=True)
    book_isbn = fields.Char(string='ISBN', related='book_id.isbn', readonly=False, store=True)
    book_author_display = fields.Char(string='Author(s)', related='book_id.author_display', readonly=False, store=True)
    book_author_ids = fields.Many2many('library.author', string='Authors', related='book_id.author_ids', readonly=False)
    book_publisher_id = fields.Many2one('library.publisher', string='Publisher', related='book_id.publisher_id', readonly=False, store=True)
    book_category_id = fields.Many2one('library.category', string='Category', related='book_id.category_id', readonly=False, store=True)
    book_cover_image = fields.Binary(string='Book Cover', related='book_id.cover_image', readonly=False)
    book_pages = fields.Integer(string='Pages', related='book_id.pages', readonly=False)
    book_description = fields.Html(string='Book Description', related='book_id.description', readonly=False)
    book_publication_date = fields.Date(string='Publication Date', related='book_id.publication_date', readonly=False)
    book_available_qty = fields.Integer(string='Available in Stock', related='book_id.available_qty', readonly=True)
    book_total_qty = fields.Integer(string='Total Copies', related='book_id.total_qty', readonly=False)
    book_price = fields.Monetary(
        string='Book Price (Rs.)',
        related='book_id.book_price',
        currency_field='currency_id',
        readonly=True,
        store=True,
        help="Official retail price of the book in inventory. Incurred as penalty if damaged."
    )
    book_language = fields.Selection(
        related='book_id.language',
        string='Language',
        readonly=True,
        store=True
    )

    GRADE_SELECTION = [
        ('Nursery', 'Nursery'),
        ('Pre-Grade', 'Pre-Grade'),
        ('Year 1', 'Year 1'),
        ('Year 2', 'Year 2'),
        ('Year 3', 'Year 3'),
        ('Year 4', 'Year 4'),
        ('Year 5', 'Year 5'),
        ('Year 6', 'Year 6'),
        ('Year 7', 'Year 7'),
        ('Year 8', 'Year 8'),
        ('Year 9', 'Year 9'),
        ('Year 10', 'Year 10'),
        ('Year 11', 'Year 11'),
        ('Year 12', 'Year 12'),
        ('Year 13', 'Year 13'),
        ('Playgroup', 'Playgroup'),
        ('Kindergarten', 'Kindergarten'),
        ('Grade 1', 'Grade - 1'),
        ('Grade 2', 'Grade - 2'),
        ('Grade 3', 'Grade - 3'),
        ('Grade 4', 'Grade - 4'),
        ('Grade 5', 'Grade - 5'),
        ('Grade 6', 'Grade - 6'),
        ('Grade 7', 'Grade - 7'),
        ('Grade 8', 'Grade - 8'),
        ('Grade 9', 'Grade - 9'),
        ('Grade 10', 'Grade - 10'),
        ('Grade 11', 'Grade - 11'),
        ('Grade 12', 'Grade - 12'),
        ('Grade 13', 'Grade - 13'),
        ('Other', 'Other Grades'),
    ]

    SECTION_SELECTION = [
        ('A', 'Class A'),
        ('B', 'Class B'),
        ('C', 'Class C'),
        ('D', 'Class D'),
    ]

    SCHOOL_SELECTION = [
        ("ILMA International Girls' School", "ILMA International Girls' School"),
        ("ILMA International Girls'School", "ILMA International Girls' School"),
        ("ILMA", "ILMA"),
        ("Central College", "Central College"),
        ("Other", "Other Institute"),
    ]

    MEMBER_STATE_SELECTION = [
        ('draft', 'Draft Registration'),
        ('active', 'Active Member'),
        ('expired', 'Membership Expired'),
        ('blocked', 'Account Blocked'),
    ]

    borrow_grade_id = fields.Many2one(
        'library.grade',
        string='Grade',
        tracking=True,
    )
    borrow_grade = fields.Selection(
        GRADE_SELECTION,
        string='Grade',
        tracking=True,
    )
    borrow_class_section = fields.Selection(
        SECTION_SELECTION,
        string='Class Section',
        tracking=True,
    )

    def _default_institution_type(self):
        return self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')

    borrow_institution_type = fields.Selection([
        ('school', 'School Library'),
        ('university', 'University Library'),
        ('public', 'Public Library'),
    ], string='Library Type', default=_default_institution_type, tracking=True)

    def _default_school_id(self):
        self.env.cr.execute("SELECT 1 FROM information_schema.tables WHERE table_name = 'library_school'")
        if not self.env.cr.fetchone():
            return False
        school = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1)
        if school:
            return school.id
        default_school_id = self.env['ir.config_parameter'].sudo().get_param('library.default_school_id')
        if default_school_id and default_school_id.isdigit():
            return int(default_school_id)
        return False

    borrow_school_id = fields.Many2one(
        'library.school',
        string='School Name',
        default=_default_school_id,
        tracking=True,
    )
    borrow_school_logo = fields.Image(string='Institution Logo', related='borrow_school_id.image', readonly=True)

    borrow_department_id = fields.Many2one(
        'library.department',
        string='School Section',
        tracking=True,
    )
    borrow_department_id_domain = fields.Char(
        compute='_compute_borrow_department_id_domain',
        readonly=True,
        store=False,
    )

    @api.depends('borrow_institution_type', 'borrow_school_library_unit')
    def _compute_borrow_department_id_domain(self):
        for rec in self:
            if rec.borrow_institution_type == 'school':
                if rec.borrow_school_library_unit == 'senior':
                    rec.borrow_department_id_domain = "[('institution_type', '=', 'school'), ('library_unit', '=', 'senior')]"
                else:
                    rec.borrow_department_id_domain = "[('institution_type', '=', 'school')]"
            elif rec.borrow_institution_type == 'university':
                rec.borrow_department_id_domain = "[('institution_type', '=', 'university')]"
            elif rec.borrow_institution_type == 'public':
                rec.borrow_department_id_domain = "[('institution_type', '=', 'public')]"
            else:
                rec.borrow_department_id_domain = "[]"
    borrow_batch = fields.Selection([
        ('21.1', 'Batch 21.1'),
        ('21.2', 'Batch 21.2'),
        ('22.1', 'Batch 22.1'),
        ('22.2', 'Batch 22.2'),
        ('23.1', 'Batch 23.1'),
        ('23.2', 'Batch 23.2'),
        ('24.1', 'Batch 24.1'),
        ('24.2', 'Batch 24.2'),
        ('25.1', 'Batch 25.1'),
        ('25.2', 'Batch 25.2'),
        ('26.1', 'Batch 26.1'),
        ('26.2', 'Batch 26.2'),
    ], string='Batch / Intake', tracking=True)

    BORROW_MEMBER_CATEGORY_SELECTION = [
        ('student', 'Student'),
        ('teacher', 'School Teacher / Staff'),
    ]
    borrow_member_category = fields.Selection(
        BORROW_MEMBER_CATEGORY_SELECTION,
        string='Borrower Category',
        default='student',
        tracking=True,
    )

    member_id = fields.Many2one(
        'library.member',
        string='Student / Member Name',
        required=True,
        tracking=True,
        domain="[('institution_type', '=?', borrow_institution_type), ('school_id', '=?', borrow_school_id), ('department_id', '=?', borrow_department_id), ('grade', '=?', borrow_grade), ('class_section', '=?', borrow_class_section), ('batch', '=?', borrow_batch)]",
    )
    member_avatar = fields.Image(string='Student Photo', related='member_id.avatar_image', readonly=True)
    member_name = fields.Char(string='Student Name', related='member_id.name', readonly=True)
    member_student_id = fields.Char(string='Student ID', related='member_id.student_id_number', readonly=True, store=True)
    member_institution_type = fields.Selection(related='member_id.institution_type', string='Institution Type', readonly=True, store=True)
    member_school_id = fields.Many2one('library.school', related='member_id.school_id', string='Institution / University', readonly=True, store=True)
    member_school_logo = fields.Image(string='Member Institution Logo', related='member_id.school_id.image', readonly=True)
    effective_school_logo = fields.Image(string='Institution Logo', compute='_compute_effective_school_logo', readonly=True)

    @api.depends('borrow_school_id.image', 'member_id.school_id.image')
    def _compute_effective_school_logo(self):
        for record in self:
            record.effective_school_logo = (record.member_id.school_id.image if record.member_id and record.member_id.school_id and record.member_id.school_id.image else False) or record.borrow_school_id.image
    member_department_id = fields.Many2one('library.department', related='member_id.department_id', string='Department', readonly=True, store=True)
    member_department_name = fields.Char(related='member_id.department_id.name', string='Department', readonly=True)
    member_academic_degree = fields.Char(related='member_id.academic_degree', string='Degree Program', readonly=True)
    member_degree_program_id = fields.Many2one('library.degree.program', related='member_id.degree_program_id', string='Degree Program', readonly=True)
    member_academic_year = fields.Selection(related='member_id.academic_year', string='Academic Year', readonly=True)
    member_batch = fields.Selection(related='member_id.batch', string='Batch', readonly=True)
    member_national_id = fields.Char(related='member_id.national_id', string='National ID (NIC)', readonly=True)
    member_school_name = fields.Selection(selection=SCHOOL_SELECTION, related='member_id.school_name', string='School Name', readonly=True, store=True)
    member_grade_id = fields.Many2one('library.grade', related='member_id.grade_id', string='Grade', readonly=True, store=True)
    member_grade = fields.Selection(selection=GRADE_SELECTION, related='member_id.grade', string='Grade', readonly=True, store=True)
    member_class_section = fields.Selection(selection=SECTION_SELECTION, related='member_id.class_section', string='Class Section', readonly=True, store=True)
    member_class = fields.Char(string='Class', related='member_id.student_class', readonly=True, store=True)
    member_card_no = fields.Char(string='Library Card Number', related='member_id.member_number', readonly=True, store=True)
    member_phone = fields.Char(string='Phone', related='member_id.phone', readonly=True)
    member_email = fields.Char(string='Email', related='member_id.email', readonly=True)
    member_joined_date = fields.Date(string='Membership Start Date', related='member_id.joined_date', readonly=True)
    member_expiry_date = fields.Date(string='Membership Expiry Date', related='member_id.expiry_date', readonly=True)
    member_days_remaining = fields.Integer(string='Days Remaining', related='member_id.days_remaining', readonly=True)
    member_active_borrows = fields.Integer(string='Active Loans', related='member_id.active_borrow_count', readonly=True)
    member_max_borrow_limit = fields.Integer(string='Max Borrow Limit', related='member_id.max_borrow_limit', readonly=True)
    member_unpaid_fines = fields.Monetary(string='Unpaid Fines', related='member_id.unpaid_fines_total', currency_field='currency_id', readonly=True)
    user_id = fields.Many2one('res.users', related='member_id.user_id', string='User Account', store=True)
    member_state = fields.Selection(
        selection=MEMBER_STATE_SELECTION,
        related='member_id.state',
        string='Membership Status',
        readonly=True,
        store=True,
    )
    member_ambition_id = fields.Many2one('library.ambition', related='member_id.ambition_id', string='Career Ambition', readonly=True, store=True)
    member_ambition_name = fields.Char(related='member_id.ambition_id.name', string="Student's Ambition", readonly=True)
    member_interest_ids = fields.Many2many('library.interest', related='member_id.interest_ids', string="Student's Hobbies & Interests", readonly=True)
    filter_interest_id = fields.Many2one('library.interest', string="Interest")
    membership_validity = fields.Char(
        related='member_id.membership_validity',
        string='Membership Validity',
        readonly=True,
    )
    member_category = fields.Selection(
        related='member_id.member_category',
        string='Member Category',
        readonly=True,
        store=True,
    )
    member_educator_title = fields.Selection(
        related='member_id.educator_title',
        string='Honorific Title',
        readonly=True,
    )
    member_educator_designation = fields.Selection(
        related='member_id.educator_designation',
        string='Designation',
        readonly=True,
    )
    member_teaching_subject = fields.Selection(
        related='member_id.teaching_subject',
        string='Teaching Subject',
        readonly=True,
    )
    member_employee_code = fields.Char(
        related='member_id.employee_code',
        string='Staff Code',
        readonly=True,
    )

    JUNIOR_GRADE_NAMES = {
        'nursery', 'kindergarten', 'kg',
        'grade 1', 'grade 2', 'grade 3', 'grade 4', 'grade 5',
        'grade - 1', 'grade - 2', 'grade - 3', 'grade - 4', 'grade - 5',
        'grade 01', 'grade 02', 'grade 03', 'grade 04', 'grade 05'
    }

    def _is_junior_context(self, dept, grade_name):
        if dept:
            if dept.library_unit_access == 'junior_only':
                return True
            if dept.library_unit_access == 'both':
                return False
            dept_name = (dept.name or '').lower()
            dept_code = (dept.code or '').lower()
            if any(k in dept_name or k in dept_code for k in ['early', 'lower primary', 'upper primary', 'primary', 'pre_grade', 'eyfs', 'lprim', 'uprim', 'prim']):
                return True
        if grade_name:
            clean = grade_name.lower().split('(')[0].split('/')[0].strip()
            return clean in self.JUNIOR_GRADE_NAMES
        return False

    @api.depends('borrow_institution_type', 'borrow_department_id', 'borrow_grade_id', 'borrow_grade', 'member_id', 'member_id.department_id', 'member_id.grade_id', 'member_id.grade')
    def _compute_is_junior_only_section(self):
        for rec in self:
            is_junior = False
            if rec.borrow_institution_type == 'school':
                dept = rec.borrow_department_id or (rec.member_id and rec.member_id.department_id)
                grade_str = rec.borrow_grade_id.name or rec.borrow_grade or (rec.member_id and (rec.member_id.grade_id.name if rec.member_id.grade_id else rec.member_id.grade))
                is_junior = self._is_junior_context(dept, grade_str)
            rec.is_junior_only_section = is_junior

    def _sync_library_unit_tier(self):
        if self.borrow_institution_type == 'school':
            dept = self.borrow_department_id or (self.member_id and self.member_id.department_id)
            grade_str = self.borrow_grade_id.name or self.borrow_grade or (self.member_id and (self.member_id.grade_id.name if self.member_id.grade_id else self.member_id.grade))
            
            if dept or grade_str or self.member_id:
                is_junior = self._is_junior_context(dept, grade_str)
                if is_junior:
                    if not self.borrow_school_library_unit or self.borrow_school_library_unit not in ['junior', 'elibrary']:
                        self.borrow_school_library_unit = 'junior'
                    self.library_unit_filter = self.borrow_school_library_unit
                    self.library_unit_school_junior = self.borrow_school_library_unit
                    if self.book_id and (self.book_id.library_unit not in ['junior', 'both_school', 'all'] or self.book_id.collection_type == 'electronic'):
                        self.book_id = False
                else:
                    if not self.borrow_school_library_unit or self.borrow_school_library_unit not in ['junior', 'senior', 'elibrary']:
                        self.borrow_school_library_unit = 'senior'
                    self.library_unit_filter = self.borrow_school_library_unit
                    self.library_unit_school_senior = self.borrow_school_library_unit
            elif self.book_id:
                if self.book_id.collection_type == 'electronic':
                    self.borrow_school_library_unit = 'elibrary'
                    self.library_unit_filter = 'elibrary'
                elif self.book_id.library_unit in ['junior', 'senior']:
                    self.borrow_school_library_unit = self.book_id.library_unit
                    self.library_unit_filter = self.book_id.library_unit
                    if self.book_id.library_unit == 'junior':
                        self.library_unit_school_junior = 'junior'
                    else:
                        self.library_unit_school_senior = 'senior'
        elif self.borrow_institution_type == 'university':
            if not self.library_unit_filter or self.library_unit_filter not in ['central', 'faculty', 'departmental', 'research', 'elibrary']:
                self.library_unit_filter = 'central'
            self.library_unit_university = self.library_unit_filter

    @api.onchange('borrow_school_library_unit')
    def _onchange_borrow_school_library_unit(self):
        if self.borrow_school_library_unit:
            self.library_unit_filter = self.borrow_school_library_unit
            if self.borrow_school_library_unit in ['junior', 'elibrary']:
                self.library_unit_school_junior = self.borrow_school_library_unit
            if self.borrow_school_library_unit in ['junior', 'senior', 'elibrary']:
                self.library_unit_school_senior = self.borrow_school_library_unit

            if self.book_id:
                if self.borrow_school_library_unit == 'elibrary' and self.book_id.collection_type != 'electronic':
                    self.book_id = False
                elif self.borrow_school_library_unit != 'elibrary' and self.book_id.collection_type == 'electronic':
                    self.book_id = False
                elif self.borrow_school_library_unit in ['junior', 'senior'] and self.book_id.library_unit and self.book_id.library_unit not in [self.borrow_school_library_unit, 'both_school', 'all']:
                    if self.member_id or self.borrow_grade_id or self.borrow_department_id:
                        self.book_id = False
            return self._onchange_borrow_filters()

    @api.onchange('library_unit_school_junior')
    def _onchange_library_unit_school_junior(self):
        if self.library_unit_school_junior:
            self.library_unit_filter = self.library_unit_school_junior
            self.borrow_school_library_unit = self.library_unit_school_junior
            return self._onchange_borrow_school_library_unit()

    @api.onchange('library_unit_school_senior')
    def _onchange_library_unit_school_senior(self):
        if self.library_unit_school_senior:
            self.library_unit_filter = self.library_unit_school_senior
            self.borrow_school_library_unit = self.library_unit_school_senior
            return self._onchange_borrow_school_library_unit()

    @api.onchange('library_unit_university')
    def _onchange_library_unit_university(self):
        if self.library_unit_university:
            self.library_unit_filter = self.library_unit_university
            return self._onchange_borrow_item_type()

    @api.onchange('borrow_institution_type')
    def _onchange_borrow_institution_type(self):
        if self.borrow_institution_type != 'school':
            self.borrow_school_id = False
        else:
            if not self.borrow_school_id:
                self.borrow_school_id = self._default_school_id()
            if not self.borrow_school_library_unit:
                self.borrow_school_library_unit = 'junior'
        self.borrow_department_id = False
        self.borrow_grade_id = False
        self.borrow_grade = False
        self.borrow_class_section = False
        self.member_id = False
        self._sync_library_unit_tier()
        return self._onchange_borrow_filters()

    @api.onchange('borrow_department_id')
    def _onchange_borrow_department_id(self):
        if self.borrow_grade_id and self.borrow_department_id and self.borrow_grade_id.section_id != self.borrow_department_id:
            self.borrow_grade_id = False
            self.borrow_grade = False
        if self.member_id and self.borrow_department_id and self.member_id.department_id != self.borrow_department_id:
            self.member_id = False
        self._sync_library_unit_tier()
        return self._onchange_borrow_filters()

    @api.onchange('borrow_grade_id')
    def _onchange_borrow_grade_id(self):
        if self.borrow_grade_id:
            valid_keys = [k for k, _ in self.GRADE_SELECTION]
            if self.borrow_grade_id.name in valid_keys:
                self.borrow_grade = self.borrow_grade_id.name
            else:
                self.borrow_grade = False
            if self.borrow_grade_id.section_id and not self.borrow_department_id:
                self.borrow_department_id = self.borrow_grade_id.section_id
        else:
            self.borrow_grade = False
        if self.member_id and self.borrow_grade and self.member_id.grade != self.borrow_grade:
            self.member_id = False
        self._sync_library_unit_tier()
        return self._onchange_borrow_filters()

    @api.onchange('borrow_member_category')
    def _onchange_borrow_member_category(self):
        if self.member_id:
            if self.borrow_member_category == 'student' and self.member_id.member_category != 'student':
                self.member_id = False
            elif self.borrow_member_category == 'teacher' and self.member_id.member_category == 'student':
                self.member_id = False
        if self.borrow_member_category == 'teacher':
            self.borrow_grade_id = False
            self.borrow_grade = False
            self.borrow_class_section = False
            self.borrow_department_id = False
        return self._onchange_borrow_filters()

    @api.onchange('borrow_member_category', 'borrow_institution_type', 'borrow_school_id', 'borrow_school_library_unit', 'borrow_department_id', 'borrow_grade_id', 'borrow_grade', 'borrow_class_section')
    def _onchange_borrow_filters(self):
        domain = []
        dept_domain = []
        grade_domain = []

        if self.borrow_member_category == 'student':
            domain.append(('member_category', '=', 'student'))
        elif self.borrow_member_category == 'teacher':
            domain.append(('member_category', 'in', ('teacher', 'staff', 'lecturer')))

        if self.borrow_institution_type:
            domain.append(('institution_type', '=', self.borrow_institution_type))
            dept_domain.append(('institution_type', '=', self.borrow_institution_type))

        if self.borrow_institution_type == 'school':
            if self.borrow_school_id:
                domain.append(('school_id', '=', self.borrow_school_id.id))
            
            # Filter school sections based on library unit: Senior Library strictly shows 3 senior sections (Middle School, Senior, Post Senior)
            unit = self.borrow_school_library_unit or 'junior'
            if unit == 'senior':
                dept_domain.append(('library_unit', '=', 'senior'))
            else:
                dept_domain.append(('institution_type', '=', 'school'))

        if self.borrow_department_id and self.borrow_member_category == 'student':
            domain.append(('department_id', '=', self.borrow_department_id.id))
            grade_domain.append(('section_id', '=', self.borrow_department_id.id))

        grade_val = self.borrow_grade_id.name if self.borrow_grade_id else self.borrow_grade
        if grade_val and self.borrow_institution_type == 'school' and self.borrow_member_category == 'student':
            domain.append(('grade', '=', grade_val))
        if self.borrow_class_section and self.borrow_institution_type == 'school' and self.borrow_member_category == 'student':
            domain.append(('class_section', '=', self.borrow_class_section))

        if self.member_id:
            if self.borrow_member_category == 'student' and self.member_id.member_category != 'student':
                self.member_id = False
            elif self.borrow_member_category == 'teacher' and self.member_id.member_category == 'student':
                self.member_id = False
            elif self.borrow_institution_type and self.member_id.institution_type and self.member_id.institution_type != self.borrow_institution_type:
                self.member_id = False
            elif self.borrow_school_id and self.borrow_institution_type == 'school' and self.member_id.school_id and self.member_id.school_id != self.borrow_school_id:
                self.member_id = False
            elif self.borrow_department_id and self.borrow_member_category == 'student' and self.member_id.department_id != self.borrow_department_id:
                self.member_id = False
            elif grade_val and self.borrow_institution_type == 'school' and self.borrow_member_category == 'student' and self.member_id.grade != grade_val:
                self.member_id = False
            elif self.borrow_class_section and self.borrow_institution_type == 'school' and self.borrow_member_category == 'student' and self.member_id.class_section != self.borrow_class_section:
                self.member_id = False

        res = {
            'domain': {
                'member_id': domain,
                'borrow_department_id': dept_domain,
                'borrow_grade_id': grade_domain,
            }
        }
        book_res = self._onchange_borrow_item_type()
        if book_res and 'domain' in book_res:
            res['domain']['book_id'] = book_res['domain'].get('book_id', [])
            if 'borrow_category_id' in book_res['domain']:
                res['domain']['borrow_category_id'] = book_res['domain']['borrow_category_id']
        return res

    @api.onchange('member_id')
    def _onchange_member_id(self):
        if self.member_id:
            if self.member_id.member_category in ['teacher', 'staff', 'lecturer']:
                self.borrow_member_category = 'teacher'
            elif self.member_id.member_category == 'student':
                self.borrow_member_category = 'student'
            if self.member_id.institution_type:
                self.borrow_institution_type = self.member_id.institution_type
            if self.member_id.school_id:
                self.borrow_school_id = self.member_id.school_id
            if self.member_id.department_id:
                self.borrow_department_id = self.member_id.department_id
                if self.member_id.department_id.library_unit_access == 'junior_only':
                    self.borrow_school_library_unit = 'junior'
                    self.library_unit_filter = 'junior'
                elif self.member_id.department_id.library_unit_access == 'both':
                    self.borrow_school_library_unit = 'senior'
                    self.library_unit_filter = 'senior'
            if self.member_id.grade_id:
                self.borrow_grade_id = self.member_id.grade_id
                self.borrow_grade = self.member_id.grade_id.name
            elif self.member_id.grade:
                self.borrow_grade = self.member_id.grade
                g_rec = self.env['library.grade'].search([('name', '=', self.member_id.grade)], limit=1)
                if g_rec:
                    self.borrow_grade_id = g_rec.id
            if self.member_id.class_section:
                self.borrow_class_section = self.member_id.class_section
            if self.member_id.interest_ids and not self.filter_interest_id:
                self.filter_interest_id = self.member_id.interest_ids[0].id
        self._sync_library_unit_tier()
        return self._onchange_borrow_filters()

    @api.onchange('filter_interest_id')
    def _onchange_filter_interest_id(self):
        if self.filter_interest_id:
            cat_ids = self.filter_interest_id.category_ids.ids
            direct_book_ids = self.filter_interest_id.book_ids.ids
            if cat_ids and direct_book_ids:
                domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)]
            elif cat_ids:
                domain = [('category_id', 'in', cat_ids)]
            elif direct_book_ids:
                domain = [('id', 'in', direct_book_ids)]
            else:
                domain = []
            return {'domain': {'book_id': domain}}
        return {'domain': {'book_id': []}}

    @api.onchange('borrow_category_id')
    def _onchange_borrow_category_id(self):
        return self._onchange_borrow_item_type()

    @api.onchange('borrow_category_id', 'borrow_item_type', 'library_unit_filter', 'borrow_school_library_unit', 'member_id', 'borrow_department_id', 'borrow_grade_id')
    def _onchange_borrow_item_type(self):
        if self.book_id:
            domain = ['|', ('state', '=', 'available'), ('id', '=', self.book_id.id)]
        else:
            domain = [('state', '=', 'available')]

        if self.borrow_school_library_unit == 'elibrary' or self.library_unit_filter == 'elibrary':
            domain.append(('collection_type', '=', 'electronic'))
        elif self.borrow_institution_type == 'school':
            dept = self.borrow_department_id or (self.member_id and self.member_id.department_id)
            grade_str = self.borrow_grade_id.name or self.borrow_grade or (self.member_id and (self.member_id.grade_id.name if self.member_id.grade_id else self.member_id.grade))
            is_junior = self._is_junior_context(dept, grade_str) if (dept or grade_str or self.member_id) else (self.borrow_school_library_unit == 'junior')
            is_educator = getattr(self.member_id, 'is_educator', False) or (self.member_id and self.member_id.member_category in ['teacher', 'staff', 'lecturer'])

            if is_junior and not is_educator:
                domain.append(('collection_type', '=', 'physical'))
                domain.append(('library_unit', 'in', ['junior', 'both_school']))
            else:
                domain.append(('collection_type', '=', 'physical'))
                domain.append(('library_unit', 'in', ['junior', 'senior', 'both_school']))
        elif self.borrow_institution_type == 'university':
            if self.library_unit_filter == 'elibrary':
                domain.append(('collection_type', '=', 'electronic'))
            elif self.library_unit_filter and self.library_unit_filter != 'all':
                domain.append(('library_unit', '=', self.library_unit_filter))

        if self.borrow_item_type and self.borrow_item_type != 'all':
            domain.append(('item_type', '=', self.borrow_item_type))

        if self.borrow_category_id:
            domain.append(('category_id', '=', self.borrow_category_id.id))

        cat_domain = []
        if self.borrow_school_library_unit == 'elibrary' or self.library_unit_filter == 'elibrary':
            cat_domain = [('collection_type', 'in', ['electronic', 'all'])]
        elif self.borrow_school_library_unit in ['junior', 'senior']:
            cat_domain = [('collection_type', 'in', ['physical', 'all'])]

        return {
            'domain': {
                'book_id': domain,
                'borrow_category_id': cat_domain,
            }
        }

    def _get_section_key(self, dept=None, grade_str=''):
        code = str(dept.code if dept else '').strip().upper()
        name = str(dept.name if dept else '').strip().lower()
        grade = str(grade_str or '').strip()
        if code in ['PRE_GRADE', 'EYFS'] or 'early' in name or any(g in grade for g in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten']):
            return 'eyfs'
        if code in ['LOWER_PRIMARY', 'LPRIM', 'PRIM'] or 'lower primary' in name or any(g in grade for g in ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3']):
            return 'lprim'
        if code in ['UPPER_PRIMARY', 'UPRIM'] or 'upper primary' in name or any(g in grade for g in ['Grade 4', 'Grade 5', 'Year 4', 'Year 5']):
            return 'uprim'
        if code in ['MIDDLE', 'MID'] or 'middle' in name or any(g in grade for g in ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8']):
            return 'mid'
        if code in ['SENIOR', 'USEC', 'SEC'] or ('senior' in name and 'post' not in name) or any(g in grade for g in ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11']):
            return 'usec'
        if code in ['POST_SENIOR', 'SSEC', 'SEN', 'COL'] or 'post senior' in name or any(g in grade for g in ['Grade 12', 'Grade 13', 'Year 12', 'Year 13']):
            return 'ssec'
        return 'eyfs'

    @api.constrains('borrow_date', 'state')
    def _check_borrow_date(self):
        today = fields.Date.today()
        for rec in self:
            if rec.state == 'issued' and rec.borrow_date and rec.borrow_date != today:
                raise ValidationError(_("The Issued Date must be the current date (%s) as books can only be issued at the moment of circulation.") % today)

    @api.constrains('member_id', 'book_id', 'borrow_department_id', 'borrow_grade_id')
    def _check_borrow_library_unit_policy(self):
        IrConfig = self.env['ir.config_parameter'].sudo()
        for rec in self:
            if not rec.book_id:
                continue

            dept = rec.borrow_department_id or (rec.member_id and rec.member_id.department_id)
            grade_str = rec.borrow_grade_id.name or rec.borrow_grade or (rec.member_id and (rec.member_id.grade_id.name if rec.member_id.grade_id else rec.member_id.grade))
            is_educator = getattr(rec.member_id, 'is_educator', False) or (rec.member_id and rec.member_id.member_category in ['teacher', 'lecturer'])

            if is_educator:
                continue

            sec_key = rec._get_section_key(dept, grade_str)

            if rec.borrow_institution_type == 'school':
                if rec.book_id.collection_type == 'electronic':
                    allowed = IrConfig.get_param(f'library.elibrary_access_{sec_key}', 'True') == 'True'
                    if not allowed:
                        raise ValidationError(_(
                            "Borrowing Policy Restriction:\n\n"
                            "Students in '%s' are currently not allowed access to E-Library digital resources based on General Settings."
                        ) % (dept.name if dept else 'Selected Section'))
                elif rec.book_id.library_unit == 'junior':
                    allowed = IrConfig.get_param(f'library.junior_access_{sec_key}', 'True') == 'True'
                    if not allowed:
                        raise ValidationError(_(
                            "Borrowing Policy Restriction:\n\n"
                            "Students in '%s' are currently not allowed to borrow books from the Junior Library based on General Settings."
                        ) % (dept.name if dept else 'Selected Section'))
                elif rec.book_id.library_unit == 'senior':
                    allowed = IrConfig.get_param(f'library.senior_access_{sec_key}', 'True') == 'True'
                    if not allowed:
                        raise ValidationError(_(
                            "Borrowing Policy Restriction:\n\n"
                            "Students in '%s' are currently not allowed to borrow books from the Senior Library based on General Settings."
                        ) % (dept.name if dept else 'Selected Section'))

            elif rec.borrow_institution_type == 'university' and rec.book_id.collection_type == 'electronic':
                pass  # All university departments have open access to E-Library digital resources

    def on_barcode_scanned(self, barcode):
        """Processes barcodes scanned anywhere on the Borrow form."""
        if not barcode:
            return
        code = barcode.strip()

        # 1. Check if matches student
        member = self.env['library.member'].search([
            '|', '|',
            ('student_id_number', '=ilike', code),
            ('member_number', '=ilike', code),
            ('name', '=ilike', code)
        ], limit=1)
        if member:
            self.member_id = member.id
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _("Student Card Scanned"),
                    'message': _("Selected Student: %s") % member.name,
                    'type': 'info',
                    'sticky': False,
                }
            }

        # 2. Check if matches book / item
        book = self.env['library.book'].search([
            '|', '|', '|',
            ('barcode', '=ilike', code),
            ('isbn', '=ilike', code),
            ('barcode', '=', code),
            ('isbn', '=', code)
        ], limit=1)
        if not book:
            clean_code = code.replace('-', '').replace(' ', '')
            book = self.env['library.book'].search([
                '|', ('barcode', '=ilike', clean_code), ('isbn', '=ilike', clean_code)
            ], limit=1)
        if book:
            self.book_id = book.id
            self.scan_isbn = book.barcode or book.isbn or code
            self.borrow_item_type = book.item_type
            if book.category_id:
                self.borrow_category_id = book.category_id.id
            if book.collection_type == 'electronic':
                self.borrow_school_library_unit = 'elibrary'
                self.library_unit_filter = 'elibrary'
            elif book.library_unit in ['junior', 'senior']:
                self.borrow_school_library_unit = book.library_unit
                self.library_unit_filter = book.library_unit
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _("Book Barcode Scanned"),
                    'message': _("Selected Item: %s (ISBN/Barcode: %s)") % (book.name, book.barcode or book.isbn or code),
                    'type': 'success',
                    'sticky': False,
                }
            }


    @api.depends('book_id', 'book_id.isbn')
    def _compute_scan_isbn(self):
        for record in self:
            if record.book_id and record.book_id.isbn:
                record.scan_isbn = record.book_id.isbn
            elif not record.scan_isbn:
                record.scan_isbn = False

    @api.onchange('scan_isbn')
    def _onchange_scan_isbn(self):
        if self.scan_isbn:
            raw_isbn = self.scan_isbn.strip()
            clean_code = raw_isbn.replace('-', '').replace(' ', '')
            # 1. Search book by Barcode, ISBN, or Title
            matched_book = self.env['library.book'].search([
                '|', '|', '|',
                ('barcode', '=ilike', raw_isbn),
                ('isbn', '=', raw_isbn),
                ('isbn', '=ilike', raw_isbn),
                ('name', '=ilike', raw_isbn)
            ], limit=1)

            if not matched_book and clean_code:
                matched_book = self.env['library.book'].search([
                    '|',
                    ('barcode', '=ilike', clean_code),
                    ('isbn', '=ilike', clean_code)
                ], limit=1)

            if not matched_book:
                all_books = self.env['library.book'].search([])
                for b in all_books:
                    if b.barcode and b.barcode.replace('-', '').replace(' ', '') == clean_code:
                        matched_book = b
                        break
                    if b.isbn and b.isbn.replace('-', '').replace(' ', '') == clean_code:
                        matched_book = b
                        break

            # 2. Auto-register and fetch metadata if book does not exist yet (standard 10/13 digit ISBN)
            if not matched_book and (len(clean_code) in (10, 13) or raw_isbn.startswith(('978', '979'))):
                try:
                    new_book = self.env['library.book'].create({
                        'name': f"Book {raw_isbn}",
                        'isbn': raw_isbn,
                        'barcode': raw_isbn,
                        'item_type': self.borrow_item_type if self.borrow_item_type and self.borrow_item_type != 'all' else 'text_book',
                        'collection_type': 'physical',
                        'total_qty': 1,
                        'available_qty': 1,
                    })
                    try:
                        new_book.action_fetch_metadata()
                    except Exception:
                        pass
                    matched_book = new_book
                except Exception:
                    pass

            if matched_book:
                self.book_id = matched_book.id
                self.scan_isbn = matched_book.barcode or matched_book.isbn or raw_isbn
                if matched_book.item_type:
                    self.borrow_item_type = matched_book.item_type
                if matched_book.category_id:
                    self.borrow_category_id = matched_book.category_id.id
                if matched_book.collection_type == 'electronic':
                    self.borrow_school_library_unit = 'elibrary'
                    self.library_unit_filter = 'elibrary'
                elif matched_book.library_unit in ['junior', 'senior']:
                    self.borrow_school_library_unit = matched_book.library_unit
                    self.library_unit_filter = matched_book.library_unit
                    if matched_book.library_unit == 'junior':
                        self.library_unit_school_junior = 'junior'
                    elif matched_book.library_unit == 'senior':
                        self.library_unit_school_senior = 'senior'
                return {
                    'domain': {
                        'book_id': [('state', '=', 'available')]
                    }
                }
            else:
                return {
                    'warning': {
                        'title': _('Book Not Found'),
                        'message': _("No book found matching barcode or ISBN '%s'.") % raw_isbn
                    }
                }

    @api.onchange('book_id')
    def _onchange_book_id(self):
        if self.book_id:
            self.scan_isbn = self.book_id.barcode or self.book_id.isbn or self.scan_isbn
            if self.book_id.item_type:
                self.borrow_item_type = self.book_id.item_type
            if self.book_id.category_id:
                self.borrow_category_id = self.book_id.category_id.id
            if self.book_id.collection_type == 'electronic':
                self.borrow_school_library_unit = 'elibrary'
                self.library_unit_filter = 'elibrary'
            elif self.book_id.library_unit in ['junior', 'senior']:
                self.borrow_school_library_unit = self.book_id.library_unit
                self.library_unit_filter = self.book_id.library_unit
                if self.book_id.library_unit == 'junior':
                    self.library_unit_school_junior = 'junior'
                elif self.book_id.library_unit == 'senior':
                    self.library_unit_school_senior = 'senior'

    def _default_return_due_date(self):
        calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
        days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
        return fields.Date.today() + timedelta(days=days)

    borrow_date = fields.Date(string='Issue Date', default=fields.Date.context_today, required=True, tracking=True)
    return_due_date = fields.Date(string='Due Date', tracking=True, default=_default_return_due_date, compute='_compute_return_due_date', store=True, readonly=False)
    actual_return_date = fields.Date(string='Returned Date', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('issued', 'Issued'),
        ('returned', 'Returned'),
        ('expired', 'Expired'),
    ], string='Status', default='draft', tracking=True, compute='_compute_state', store=True, readonly=False)
    
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    
    # Fine & Due details - Fully editable by Librarian with smart auto-computations
    daily_due_rate = fields.Monetary(
        string='Daily Late Fee Rate (Rs.)',
        currency_field='currency_id',
        default=lambda self: float(self.env['ir.config_parameter'].sudo().get_param('library.daily_due', '10.0')),
        compute='_compute_daily_due_rate',
        store=True,
        readonly=False,
    )
    days_overdue = fields.Integer(
        string='Overdue Days',
        compute='_compute_days_overdue',
        store=True,
        readonly=False,
    )
    late_fee_amount = fields.Monetary(
        string='Late Fee Due (Rs.)',
        currency_field='currency_id',
        compute='_compute_late_fee_amount',
        store=True,
        readonly=False,
    )
    book_price = fields.Monetary(
        related='book_id.book_price',
        string='Book Price (Rs.)',
        readonly=True
    )
    return_condition = fields.Selection([
        ('good', 'Good Condition'),
        ('damaged', 'Damaged Book'),
        ('lost', 'Lost Book'),
    ], string='Book Condition', default='good', tracking=True)
    is_damaged = fields.Boolean(
        string='Damaged',
        default=False,
        tracking=True,
        help="Check this box if the book is damaged on return to automatically charge the full book price as penalty."
    )
    is_lost = fields.Boolean(
        string='Lost',
        default=False,
        tracking=True,
        help="Check this box if the book is lost to automatically charge the full book replacement price as penalty."
    )
    damage_fine_amount = fields.Monetary(
        string='Damaged Book Penalty (Rs.)',
        currency_field='currency_id',
        compute='_compute_damage_fine_amount',
        store=True,
        readonly=False,
        tracking=True,
        help="Penalty fee for lost or damaged book. Defaults to the full book replacement price."
    )
    damage_loss_details = fields.Text(string='Damage Reason and Notes', tracking=True)
    total_fine_amount = fields.Monetary(
        string='Total Fine Due (Rs.)',
        currency_field='currency_id',
        compute='_compute_total_fine_amount',
        store=True,
        tracking=True
    )
    fine_reason = fields.Char(
        string='Fine Reason',
        compute='_compute_fine_reason',
        store=True,
        tracking=True
    )
    fine_breakdown_html = fields.Html(
        string='Fine Breakdown & Calculation',
        compute='_compute_fine_breakdown_html',
        help="Clear itemized summary showing the exact breakdown of overdue fees and book damage replacement charges."
    )
    fine_amount = fields.Monetary(
        string='Fine Amount',
        related='total_fine_amount',
        readonly=True,
    )
    fine_state = fields.Selection([
        ('none', 'No Fine'),
        ('unpaid', 'Unpaid Fine'),
        ('paid', 'Fine Settled'),
        ('waived', 'Fine Waived by Library Head'),
    ], string='Fine Status', default='none', compute='_compute_fine_state', store=True, readonly=False, tracking=True)
    fine_paid_date = fields.Date(string='Fine Settled Date', readonly=True, tracking=True)
    fine_waived_date = fields.Date(string='Fine Waived Date', readonly=True, tracking=True)
    fine_waived_reason = fields.Char(string='Fine Waived Reason', tracking=True)

    # Automatic Invoice & Email Settlement Tracking
    invoice_id = fields.Many2one('account.move', string='Settlement Invoice', readonly=True, copy=False, tracking=True)
    invoice_number = fields.Char(related='invoice_id.name', string='Invoice #', readonly=True)
    invoice_state = fields.Selection(related='invoice_id.state', string='Invoice State', readonly=True)
    invoice_payment_state = fields.Selection(related='invoice_id.payment_state', string='Payment Status', readonly=True)
    fine_invoice_sent = fields.Boolean(string='Invoice Sent to Email', default=False, readonly=True, copy=False)
    fine_invoice_sent_date = fields.Datetime(string='Invoice Sent At', readonly=True, copy=False)
    fine_invoice_recipient = fields.Char(string='Invoice Recipient Email', readonly=True, copy=False)
    
    countdown_status = fields.Char(string='Loan Status', compute='_compute_countdown_status')
    days_remaining = fields.Integer(string='Days Remaining', compute='_compute_days_remaining')
    is_due_soon = fields.Boolean(string='Due Soon (Within 3 Days)', compute='_compute_is_due_soon', search='_search_is_due_soon')
    is_librarian = fields.Boolean(compute='_compute_is_librarian')
    notes = fields.Text(string='Notes')

    def _compute_is_librarian(self):
        is_lib = self.env.user.has_group('library.group_library_user') or self.env.user.has_group('library.group_library_manager')
        for record in self:
            record.is_librarian = is_lib

    @api.depends('borrow_date')
    def _compute_return_due_date(self):
        for record in self:
            if record.borrow_date and not record.return_due_date:
                calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
                days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
                record.return_due_date = record.borrow_date + timedelta(days=days)

    def _compute_daily_due_rate(self):
        default_rate = float(self.env['ir.config_parameter'].sudo().get_param('library.daily_due', '10.0'))
        for record in self:
            if not record.daily_due_rate:
                record.daily_due_rate = default_rate

    @api.depends('return_due_date', 'actual_return_date', 'state', 'fine_state')
    def _compute_days_overdue(self):
        today = fields.Date.today()
        for record in self:
            if record.fine_state in ['paid', 'waived'] and record.days_overdue:
                continue
            if record.return_due_date:
                end_date = record.actual_return_date or today
                if end_date > record.return_due_date:
                    record.days_overdue = max(0, (end_date - record.return_due_date).days)
                else:
                    record.days_overdue = 0
            else:
                record.days_overdue = 0

    @api.depends('days_overdue', 'daily_due_rate', 'fine_state')
    def _compute_late_fee_amount(self):
        for record in self:
            if record.fine_state in ['paid', 'waived'] and record.late_fee_amount > 0:
                continue
            rate = record.daily_due_rate if record.daily_due_rate is not None else float(self.env['ir.config_parameter'].sudo().get_param('library.daily_due', '10.0'))
            record.late_fee_amount = (record.days_overdue or 0) * rate

    @api.onchange('is_damaged')
    def _onchange_is_damaged(self):
        if self.is_damaged:
            self.is_lost = False
            self.return_condition = 'damaged'
            self.damage_fine_amount = self.book_id.book_price or 1000.0
        else:
            if self.return_condition == 'damaged':
                self.return_condition = 'good'
                self.damage_fine_amount = 0.0
                self.damage_loss_details = False
        self._compute_total_fine_amount()
        self._compute_fine_reason()
        self._compute_fine_state()

    @api.onchange('is_lost')
    def _onchange_is_lost(self):
        if self.is_lost:
            self.is_damaged = False
            self.return_condition = 'lost'
            self.damage_fine_amount = self.book_id.book_price or 1000.0
        else:
            if self.return_condition == 'lost':
                self.return_condition = 'good'
                self.damage_fine_amount = 0.0
                self.damage_loss_details = False
        self._compute_total_fine_amount()
        self._compute_fine_reason()
        self._compute_fine_state()

    @api.onchange('return_condition')
    def _onchange_return_condition(self):
        if self.return_condition == 'damaged':
            self.is_damaged = True
            self.is_lost = False
            if not self.damage_fine_amount or self.damage_fine_amount <= 0:
                self.damage_fine_amount = self.book_id.book_price or 1000.0
        elif self.return_condition == 'lost':
            self.is_damaged = False
            self.is_lost = True
            if not self.damage_fine_amount or self.damage_fine_amount <= 0:
                self.damage_fine_amount = self.book_id.book_price or 1000.0
        else:
            self.is_damaged = False
            self.is_lost = False
            self.damage_fine_amount = 0.0
            self.damage_loss_details = False
        self._compute_total_fine_amount()
        self._compute_fine_reason()
        self._compute_fine_state()

    @api.depends('return_condition', 'is_damaged', 'is_lost', 'book_id.book_price', 'fine_state')
    def _compute_damage_fine_amount(self):
        for record in self:
            if record.fine_state in ['paid', 'waived'] and record.damage_fine_amount > 0:
                continue
            if record.is_damaged or record.is_lost or record.return_condition in ['damaged', 'lost']:
                if not record.damage_fine_amount or record.damage_fine_amount <= 0:
                    record.damage_fine_amount = record.book_id.book_price or 1000.0
            else:
                record.damage_fine_amount = 0.0

    @api.depends('late_fee_amount', 'damage_fine_amount')
    def _compute_total_fine_amount(self):
        for record in self:
            record.total_fine_amount = (record.late_fee_amount or 0.0) + (record.damage_fine_amount or 0.0)

    @api.depends('return_condition', 'is_damaged', 'is_lost', 'days_overdue', 'late_fee_amount', 'damage_fine_amount', 'daily_due_rate')
    def _compute_fine_reason(self):
        for record in self:
            reasons = []
            if (record.days_overdue or 0) > 0 and (record.late_fee_amount or 0) > 0:
                reasons.append(f"Late Overdue Fine ({record.days_overdue} Day(s) @ Rs. {record.daily_due_rate or 10.0:,.0f}/day: Rs. {record.late_fee_amount:,.2f})")

            if record.is_lost or record.return_condition == 'lost':
                reasons.append(f"Lost Book Replacement (Full Price: Rs. {record.damage_fine_amount:,.2f})")
            elif record.is_damaged or record.return_condition == 'damaged':
                reasons.append(f"Damaged Book Fine (Full Book Price: Rs. {record.damage_fine_amount:,.2f})")

            if reasons:
                record.fine_reason = " + ".join(reasons)
            else:
                record.fine_reason = "No Fine"

    @api.depends('late_fee_amount', 'damage_fine_amount', 'total_fine_amount', 'days_overdue', 'daily_due_rate', 'return_condition', 'is_damaged', 'is_lost', 'book_id.book_price', 'damage_loss_details')
    def _compute_fine_breakdown_html(self):
        for record in self:
            if not record.total_fine_amount or record.total_fine_amount <= 0:
                record.fine_breakdown_html = "<div class='text-muted small py-2'><i class='fa fa-check-circle text-success me-1'/>No fines or damage penalties assessed.</div>"
                continue

            rows = []
            if (record.late_fee_amount or 0) > 0:
                rows.append(f"""
                    <tr style='border-bottom: 1px solid #f1f5f9;'>
                        <td style='padding: 8px 10px;'>
                            <strong style='color: #b91c1c;'><i class='fa fa-clock-o me-1'/>Late Return Overdue Fee</strong>
                        </td>
                        <td style='padding: 8px 10px;' class='text-muted'>
                            {record.days_overdue} day(s) overdue × Rs. {record.daily_due_rate or 10.0:,.2f} per day
                        </td>
                        <td style='padding: 8px 10px; text-align: right; font-weight: bold; color: #b91c1c;'>
                            Rs. {record.late_fee_amount:,.2f}
                        </td>
                    </tr>
                """)

            if (record.damage_fine_amount or 0) > 0:
                is_lost = record.return_condition == 'lost'
                title = "Lost Book Replacement Charge" if is_lost else "Damaged Book Penalty (Full Price Charged)"
                icon = "fa-ban" if is_lost else "fa-exclamation-triangle"
                desc = record.damage_loss_details or f"Full replacement cost of book '{record.book_id.name}'"
                rows.append(f"""
                    <tr style='border-bottom: 1px solid #f1f5f9;'>
                        <td style='padding: 8px 10px;'>
                            <strong style='color: #c2410c;'><i class='fa {icon} me-1'/>{title}</strong>
                        </td>
                        <td style='padding: 8px 10px;' class='text-muted'>
                            {desc}
                        </td>
                        <td style='padding: 8px 10px; text-align: right; font-weight: bold; color: #c2410c;'>
                            Rs. {record.damage_fine_amount:,.2f}
                        </td>
                    </tr>
                """)

            record.fine_breakdown_html = f"""
                <div class='border rounded-3 p-3 bg-white shadow-sm mt-2'>
                    <div class='fw-bold text-dark mb-2 small text-uppercase'><i class='fa fa-list-alt text-primary me-1'/>Itemized Fine Assessment:</div>
                    <table class='table table-sm table-borderless m-0 w-100' style='font-size: 13px;'>
                        <thead>
                            <tr class='border-bottom text-muted' style='font-size: 11px; text-transform: uppercase;'>
                                <th style='padding: 6px 10px;'>Charge Component</th>
                                <th style='padding: 6px 10px;'>Calculation &amp; Reason</th>
                                <th style='padding: 6px 10px; text-align: right;'>Amount (Rs.)</th>
                            </tr>
                        </thead>
                        <tbody>
                            {''.join(rows)}
                            <tr class='border-top' style='background-color: #f8fafc;'>
                                <td colspan='2' style='padding: 10px 10px; font-weight: bold; font-size: 14px; color: #0f172a;'>
                                    Total Combined Fine Payable:
                                </td>
                                <td style='padding: 10px 10px; text-align: right; font-weight: bold; font-size: 16px; color: #dc2626;'>
                                    Rs. {record.total_fine_amount:,.2f}
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            """

    @api.depends('total_fine_amount', 'actual_return_date', 'return_due_date', 'return_condition')
    def _compute_fine_state(self):
        for record in self:
            if record.fine_state in ['waived', 'paid']:
                continue
            if (record.total_fine_amount or 0) > 0:
                record.fine_state = 'unpaid'
            else:
                record.fine_state = 'none'

    @api.model
    def _cron_update_overdue_and_fines(self):
        """Daily & on-demand updater for overdue loans, fines and student balances"""
        today = fields.Date.today()
        # 1. Update loans that are past due date
        overdue_loans = self.sudo().search([
            ('return_due_date', '<', today),
            ('actual_return_date', '=', False),
            ('state', 'in', ['draft', 'issued'])
        ])
        for loan in overdue_loans:
            loan.write({'state': 'expired'})
        
        # 2. Recompute all active and overdue loans
        all_unreturned = self.sudo().search([('actual_return_date', '=', False), ('state', '!=', 'returned')])
        for loan in all_unreturned:
            loan._compute_days_overdue()
            loan._compute_late_fee_amount()
            loan._compute_fine_state()
            loan._compute_countdown_status()
            loan._compute_days_remaining()
        
        # 3. Update members unpaid fines total
        members = self.env['library.member'].sudo().search([])
        for member in members:
            member._compute_borrow_counts()

    @api.model
    def web_search_read(self, domain=None, specification=None, offset=0, limit=None, order=None, count_limit=None):
        try:
            self._cron_update_overdue_and_fines()
        except Exception:
            pass
        return super().web_search_read(domain=domain, specification=specification, offset=offset, limit=limit, order=order, count_limit=count_limit)

    @api.onchange('borrow_date')
    def _onchange_borrow_date(self):
        if self.borrow_date:
            calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
            days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
            self.return_due_date = self.borrow_date + timedelta(days=days)
            self._onchange_schedule_dates()

    @api.onchange('return_due_date', 'actual_return_date')
    def _onchange_schedule_dates(self):
        today = fields.Date.today()
        if self.return_due_date:
            end_date = self.actual_return_date or today
            if end_date > self.return_due_date:
                self.days_overdue = max(0, (end_date - self.return_due_date).days)
            else:
                self.days_overdue = 0
        else:
            self.days_overdue = 0
        self._onchange_fine_calculation()

    @api.onchange('days_overdue', 'daily_due_rate')
    def _onchange_fine_calculation(self):
        rate = self.daily_due_rate if self.daily_due_rate is not None else 10.0
        self.late_fee_amount = (self.days_overdue or 0) * rate
        if self.fine_state not in ['paid', 'waived']:
            self.fine_state = 'unpaid' if self.late_fee_amount > 0 else 'none'

    @api.onchange('late_fee_amount')
    def _onchange_late_fee_amount(self):
        if self.fine_state not in ['paid', 'waived']:
            self.fine_state = 'unpaid' if (self.late_fee_amount or 0) > 0 else 'none'

    @api.depends('return_due_date', 'actual_return_date', 'state')
    def _compute_days_remaining(self):
        today = fields.Date.today()
        for record in self:
            if record.state in ['issued', 'expired'] and record.return_due_date and not record.actual_return_date:
                record.days_remaining = (record.return_due_date - today).days
            else:
                record.days_remaining = 0

    @api.depends('return_due_date', 'state', 'actual_return_date')
    def _compute_is_due_soon(self):
        today = fields.Date.today()
        for record in self:
            if record.state == 'issued' and record.return_due_date and not record.actual_return_date:
                diff = (record.return_due_date - today).days
                record.is_due_soon = (0 <= diff <= 3)
            else:
                record.is_due_soon = False

    def _search_is_due_soon(self, operator, value):
        today = fields.Date.today()
        due_limit = today + timedelta(days=3)
        if (operator == '=' and value) or (operator == '!=' and not value):
            return [
                ('state', '=', 'issued'),
                ('return_due_date', '>=', today),
                ('return_due_date', '<=', due_limit),
                ('actual_return_date', '=', False)
            ]
        else:
            return ['!', '&', ('state', '=', 'issued'), '&', ('return_due_date', '>=', today), ('return_due_date', '<=', due_limit)]

    @api.depends('return_due_date', 'state', 'actual_return_date')
    def _compute_countdown_status(self):
        today = fields.Date.today()
        for record in self:
            if record.state == 'returned':
                if record.actual_return_date:
                    record.countdown_status = f"Returned ({record.actual_return_date})"
                else:
                    record.countdown_status = "Returned"
            elif record.state in ['issued', 'expired']:
                if record.return_due_date:
                    diff = (record.return_due_date - today).days
                    if diff > 1:
                        record.countdown_status = f"{diff} days remaining"
                    elif diff == 1:
                        record.countdown_status = "1 day remaining (Due Tomorrow)"
                    elif diff == 0:
                        record.countdown_status = "Due Today!"
                    else:
                        record.countdown_status = f"Overdue by {abs(diff)} day(s)!"
                else:
                    record.countdown_status = "Issued"
            else:
                record.countdown_status = "Draft"

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'REG/NEW') in ['REG/NEW', 'BORROW-NEW']:
                vals['name'] = self.env['ir.sequence'].next_by_code('library.borrow') or 'REG/2026/08/21/0001'
            if vals.get('scan_isbn') and not vals.get('book_id'):
                raw_isbn = str(vals['scan_isbn']).strip()
                clean_code = raw_isbn.replace('-', '').replace(' ', '')
                book = self.env['library.book'].search([
                    '|', '|', '|',
                    ('barcode', '=ilike', raw_isbn),
                    ('isbn', '=', raw_isbn),
                    ('isbn', '=ilike', raw_isbn),
                    ('name', '=ilike', raw_isbn)
                ], limit=1)
                if not book and clean_code:
                    book = self.env['library.book'].search([
                        '|',
                        ('barcode', '=ilike', clean_code),
                        ('isbn', '=ilike', clean_code)
                    ], limit=1)
                if not book and clean_code:
                    all_books = self.env['library.book'].search([])
                    for b in all_books:
                        if b.barcode and b.barcode.replace('-', '').replace(' ', '') == clean_code:
                            book = b
                            break
                        if b.isbn and b.isbn.replace('-', '').replace(' ', '') == clean_code:
                            book = b
                            break
                if book:
                    vals['book_id'] = book.id
            if not vals.get('return_due_date'):
                b_date = fields.Date.to_date(vals.get('borrow_date')) or fields.Date.today()
                calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
                days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
                vals['return_due_date'] = b_date + timedelta(days=days)
        return super().create(vals_list)

    def write(self, vals):
        return super().write(vals)

    @api.depends('return_due_date', 'actual_return_date', 'borrow_date')
    def _compute_state(self):
        today = fields.Date.today()
        for record in self:
            if record.actual_return_date:
                record.state = 'returned'
            elif record.state in ['issued', 'expired'] and record.return_due_date and record.return_due_date < today:
                record.state = 'expired'

    def action_confirm_borrow(self):
        """Circulation Flow - Step: Issue Book to Student smoothly without errors"""
        for record in self:
            if not record.book_id:
                raise UserError("Please select a book to issue.")
            if not record.member_id:
                raise UserError("Please select a student to issue the book to.")

            # Check educator material restriction:
            if record.book_id.is_teacher_material:
                is_educator = getattr(record.member_id, 'is_educator', False) or (record.member_id.member_category in ['teacher', 'lecturer'])
                if not is_educator:
                    raise UserError(
                        f"Restricted Educator Material: '{record.book_id.name}' is categorized as exclusive Educator Material "
                        f"({dict(record.book_id._fields['item_type'].selection).get(record.book_id.item_type, 'Teacher Guide / Marking Scheme / Lesson Plan')}).\n"
                        f"Only registered School Teachers and University Lecturers are authorized to borrow this material."
                    )

            # Check Library Unit & Department Access Rules (Junior/Senior Library, University Branches)
            can_access, access_reason = record.book_id.check_member_borrow_access(record.member_id)
            if not can_access:
                raise UserError(access_reason)

            # Check active borrow limit (3 books for standard students, 10 for teachers/lecturers)
            limit = record.member_id.max_borrow_limit or (10 if getattr(record.member_id, 'is_educator', False) else 3)
            active_loans = self.env['library.borrow'].search([
                ('member_id', '=', record.member_id.id),
                ('state', 'in', ['issued', 'expired']),
                ('id', '!=', record.id)
            ])
            if len(active_loans) >= limit:
                loan_titles = ", ".join(active_loans.mapped('book_id.name'))
                member_type_label = "Educator" if getattr(record.member_id, 'is_educator', False) else "Student"
                raise UserError(
                    f"Borrow Limit Reached: {member_type_label} '{record.member_id.name}' currently has {len(active_loans)} active borrowed items ('{loan_titles}').\n"
                    f"Maximum allowed borrow limit is {limit} items at a time. Please return an existing borrowed item first."
                )

            # 1. Ensure book quantity is valid
            if record.book_id.available_qty <= 0:
                record.book_id.sudo().write({'total_qty': max(record.book_id.total_qty + 1, record.book_id.issued_qty + 1)})
                record.book_id.sudo()._compute_quantities()

            # 2. Ensure member is active
            if record.member_id.state in ['draft', 'expired']:
                record.member_id.sudo().write({
                    'state': 'active',
                    'expiry_date': fields.Date.today() + timedelta(days=365)
                })

            # 3. Ensure dates are valid
            if not record.borrow_date:
                record.borrow_date = fields.Date.today()
            if not record.return_due_date or record.return_due_date < record.borrow_date:
                calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
                days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
                record.return_due_date = record.borrow_date + timedelta(days=days)

            record.sudo().write({'state': 'issued'})
            record.book_id.sudo().action_borrow()
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()

    def action_return_book(self):
        """Circulation Flow - Return Book & add back to inventory with Damaged / Lost condition handling"""
        today = fields.Date.today()
        for record in self:
            if record.is_lost or record.return_condition == 'lost':
                cond = 'lost'
            elif record.is_damaged or record.return_condition == 'damaged':
                cond = 'damaged'
            else:
                cond = 'good'

            record.sudo().write({
                'actual_return_date': today,
                'state': 'returned',
                'return_condition': cond,
                'is_damaged': (cond == 'damaged'),
                'is_lost': (cond == 'lost'),
            })
            record._compute_days_overdue()
            record._compute_late_fee_amount()
            record._compute_damage_fine_amount()
            record._compute_total_fine_amount()
            record._compute_fine_reason()
            record._compute_fine_state()
            if cond != 'lost':
                record.book_id.sudo().action_return()
            else:
                record.book_id.sudo()._compute_quantities()
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()
            if cond == 'damaged':
                record.message_post(
                    body=f"⚠️ Book '{record.book_id.name}' was returned <strong>DAMAGED</strong>. Full book price penalty of Rs. {record.damage_fine_amount:,.2f} LKR applied.",
                    message_type='comment'
                )
            elif cond == 'lost':
                record.message_post(
                    body=f"❌ Book '{record.book_id.name}' was declared <strong>LOST</strong> by student. Replacement cost fine of Rs. {record.damage_fine_amount:,.2f} LKR applied.",
                    message_type='comment'
                )

    def action_mark_damaged(self):
        """Circulation desk quick action: Mark book as returned DAMAGED and charge replacement cost."""
        today = fields.Date.today()
        for record in self:
            record.sudo().write({
                'is_damaged': True,
                'is_lost': False,
                'return_condition': 'damaged',
                'actual_return_date': record.actual_return_date or today,
                'state': 'returned',
            })
            record._compute_days_overdue()
            record._compute_late_fee_amount()
            record._compute_damage_fine_amount()
            record._compute_total_fine_amount()
            record._compute_fine_reason()
            record._compute_fine_state()
            record.book_id.sudo().action_return()
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()
            record.message_post(
                body=f"⚠️ Book '{record.book_id.name}' was returned <strong>DAMAGED</strong>. Full book price penalty of Rs. {record.damage_fine_amount:,.2f} LKR applied.",
                message_type='comment'
            )
        if len(self) == 1:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Book Marked Damaged',
                    'message': f"Book returned damaged. Penalty fine of Rs. {self.damage_fine_amount:,.2f} added (Total Fine Due: Rs. {self.total_fine_amount:,.2f}).",
                    'type': 'warning',
                    'sticky': False,
                }
            }

    def action_mark_lost(self):
        """Circulation desk quick action: Mark book as declared LOST by borrower and charge replacement cost."""
        today = fields.Date.today()
        for record in self:
            record.sudo().write({
                'is_lost': True,
                'is_damaged': False,
                'return_condition': 'lost',
                'actual_return_date': record.actual_return_date or today,
                'state': 'returned',
            })
            record._compute_days_overdue()
            record._compute_late_fee_amount()
            record._compute_damage_fine_amount()
            record._compute_total_fine_amount()
            record._compute_fine_reason()
            record._compute_fine_state()
            if record.book_id:
                record.book_id.sudo()._compute_quantities()
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()
            record.message_post(
                body=f"❌ Book '{record.book_id.name}' was declared <strong>LOST</strong> by student. Replacement cost fine of Rs. {record.damage_fine_amount:,.2f} LKR applied.",
                message_type='comment'
            )
        if len(self) == 1:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Book Marked Lost',
                    'message': f"Book declared lost. Replacement cost of Rs. {self.damage_fine_amount:,.2f} added to fines (Total Fine Due: Rs. {self.total_fine_amount:,.2f}).",
                    'type': 'danger',
                    'sticky': False,
                }
            }

    def _create_or_get_fine_invoice(self):
        """Create, post, and register payment for an official customer invoice for late fees & damage penalties."""
        self.ensure_one()
        if self.invoice_id:
            return self.invoice_id

        if not self.total_fine_amount or self.total_fine_amount <= 0:
            return False

        # 1. Partner
        partner = self.member_id._get_or_create_partner() if self.member_id else False
        if not partner:
            partner = self.env['res.partner'].sudo().create({
                'name': self.member_name or 'Library Student',
                'email': self.member_email,
                'phone': self.member_phone,
                'is_company': False,
                'customer_rank': 1,
            })

        # 2. Journal & Income Account
        company = self.env.company
        sale_journal = self.env['account.journal'].search([
            ('type', '=', 'sale'),
            ('company_id', '=', company.id)
        ], limit=1)
        if not sale_journal:
            sale_journal = self.env['account.journal'].search([('type', '=', 'sale')], limit=1)

        income_acc = self.env['account.account'].search([
            ('account_type', 'in', ['income', 'income_other']),
        ], limit=1)
        if not income_acc:
            income_acc = sale_journal.default_account_id if hasattr(sale_journal, 'default_account_id') and sale_journal.default_account_id else False

        # 3. Determine library unit, grade, and class
        if self.book_library_unit == 'junior' or (self.member_id and self.member_id.library_tier == 'junior') or self.borrow_school_library_unit == 'junior':
            library_name = "Junior Library (Grades 1-5)"
            lib_unit_short = "Junior Library"
        elif self.book_library_unit == 'senior' or (self.member_id and self.member_id.library_tier == 'senior') or self.borrow_school_library_unit == 'senior':
            library_name = "Senior Library (Grades 6-13)"
            lib_unit_short = "Senior Library"
        else:
            library_name = "Physical Library"
            lib_unit_short = "Physical Library"

        grade_val = self.borrow_grade_id.name or self.borrow_grade or (self.member_id.grade if self.member_id else 'N/A')
        class_sec = self.borrow_class_section or (self.member_id.class_section if self.member_id else '')
        class_display = self.member_class or (self.member_id.student_class if self.member_id else (f"{grade_val} - {class_sec}" if class_sec else grade_val))
        student_name = self.member_name or (self.member_id.name if self.member_id else 'Student')
        student_id_no = self.member_student_id or (self.member_id.student_id_number if self.member_id else '-')

        # 4. Build invoice line items
        invoice_lines = []
        book_title = self.book_id.name if self.book_id else 'Book'
        if (self.late_fee_amount or 0) > 0:
            invoice_lines.append((0, 0, {
                'name': f"Late Return Overdue Fee - {book_title} ({self.days_overdue} Days)",
                'quantity': 1.0,
                'price_unit': self.late_fee_amount,
                'account_id': income_acc.id if income_acc else False,
            }))

        if (self.damage_fine_amount or 0) > 0:
            cond_title = "Lost Book Fee" if self.return_condition == 'lost' else "Damaged Book Penalty Fee"
            invoice_lines.append((0, 0, {
                'name': f"{cond_title} - {book_title}",
                'quantity': 1.0,
                'price_unit': self.damage_fine_amount,
                'account_id': income_acc.id if income_acc else False,
            }))

        if not invoice_lines:
            invoice_lines.append((0, 0, {
                'name': f"Library Circulation Fine - {book_title}",
                'quantity': 1.0,
                'price_unit': self.total_fine_amount,
                'account_id': income_acc.id if income_acc else False,
            }))

        # Create Invoice
        invoice_vals = {
            'move_type': 'out_invoice',
            'partner_id': partner.id,
            'journal_id': sale_journal.id if sale_journal else False,
            'invoice_date': fields.Date.today(),
            'date': fields.Date.today(),
            'ref': self.name,
            'narration': False,
            'invoice_line_ids': invoice_lines,
        }

        invoice = self.env['account.move'].sudo().create(invoice_vals)
        invoice.sudo().action_post()

        # 5. Register Payment (since fine was settled/paid at counter)
        try:
            pay_wizard = self.env['account.payment.register'].with_context(
                active_model='account.move',
                active_ids=invoice.ids
            ).sudo().create({})
            pay_wizard.action_create_payments()
        except Exception as e:
            _logger.warning("Could not auto-register payment for fine invoice %s: %s", invoice.name, e)

        self.sudo().write({'invoice_id': invoice.id})
        return invoice

    def _send_fine_invoice_email(self):
        """Render official PDF invoice, attach it, and send settlement receipt email to student."""
        self.ensure_one()
        if not self.invoice_id:
            return False, "No invoice found for this borrowing record."

        target_email = self.member_email or (self.member_id.email if self.member_id else False)
        if not target_email and self.member_id and self.member_id.partner_id:
            target_email = self.member_id.partner_id.email
        
        if not target_email or not str(target_email).strip():
            return False, "Student does not have an email address configured."

        target_email = str(target_email).strip()

        # 1. Render PDF Invoice
        attachment_ids = []
        safe_name = (self.invoice_id.name or 'Invoice').replace('/', '_')
        try:
            pdf_content, _ = self.env['ir.actions.report'].sudo()._render_qweb_pdf('account.account_invoices', [self.invoice_id.id])
            if pdf_content:
                attachment = self.env['ir.attachment'].sudo().create({
                    'name': f"{safe_name}_Fine_Receipt.pdf",
                    'type': 'binary',
                    'datas': base64.b64encode(pdf_content),
                    'res_model': 'library.borrow',
                    'res_id': self.id,
                    'mimetype': 'application/pdf',
                })
                attachment_ids.append(attachment.id)
        except Exception as e:
            _logger.warning("Error generating PDF invoice attachment for %s: %s", self.invoice_id.name, e)

        # 2. Build HTML Body
        company = self.env.company
        currency_symbol = self.currency_id.symbol or 'LKR'
        student_name = self.member_name or (self.member_id.name if self.member_id else 'Student')
        student_id = self.member_student_id or (self.member_id.student_id_number if self.member_id else '-')
        
        # Library Unit & Styling Badges
        if self.book_library_unit == 'junior' or (self.member_id and self.member_id.library_tier == 'junior') or self.borrow_school_library_unit == 'junior':
            library_name = "Junior Library (Primary Grades 1 - 5)"
            lib_unit_short = "Junior Library"
            lib_badge_bg = "#ecfdf5"
            lib_badge_color = "#047857"
            lib_badge_border = "#10b981"
        elif self.book_library_unit == 'senior' or (self.member_id and self.member_id.library_tier == 'senior') or self.borrow_school_library_unit == 'senior':
            library_name = "Senior Library (Middle & Senior Grades 6 - 13)"
            lib_unit_short = "Senior Library"
            lib_badge_bg = "#eef2ff"
            lib_badge_color = "#4338ca"
            lib_badge_border = "#6366f1"
        else:
            library_name = "Physical Library"
            lib_unit_short = "Physical Library"
            lib_badge_bg = "#f0f9ff"
            lib_badge_color = "#0284c7"
            lib_badge_border = "#0ea5e9"

        grade_val = self.borrow_grade_id.name or self.borrow_grade or (self.member_id.grade if self.member_id else 'N/A')
        class_sec = self.borrow_class_section or (self.member_id.class_section if self.member_id else '')
        student_class = self.member_class or (self.member_id.student_class if self.member_id else (f"{grade_val} - Class {class_sec}" if class_sec else grade_val))
        school_name = self.member_school_name or (self.member_id.school_id.name if self.member_id and self.member_id.school_id else company.name)
        book_title = self.book_id.name or 'Library Book'
        author = self.book_author_display or 'N/A'
        isbn = self.book_isbn or 'N/A'
        today_str = fields.Date.today().strftime('%Y-%m-%d')
        invoice_num = self.invoice_id.name or 'N/A'
        fine_amt = f"{self.total_fine_amount:,.2f}"

        # Breakdown HTML rows
        fine_breakdown_rows = ""
        if (self.damage_fine_amount or 0) > 0:
            cond_name = "Lost Book Replacement Cost" if self.return_condition == 'lost' else "Damaged Book Penalty"
            fine_breakdown_rows += f"""
                <tr>
                    <td style="padding: 8px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">{cond_name}:</td>
                    <td style="padding: 8px 14px; border-bottom: 1px solid #e2e8f0; color: #dc2626; font-weight: 600;">Rs. {self.damage_fine_amount:,.2f} {currency_symbol}</td>
                </tr>
            """
        if (self.late_fee_amount or 0) > 0:
            fine_breakdown_rows += f"""
                <tr>
                    <td style="padding: 8px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Late Overdue Fee ({self.days_overdue} days):</td>
                    <td style="padding: 8px 14px; border-bottom: 1px solid #e2e8f0; color: #dc2626; font-weight: 600;">Rs. {self.late_fee_amount:,.2f} {currency_symbol}</td>
                </tr>
            """

        html_body = f"""
        <div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 650px; margin: 0 auto; background-color: #f8fafc; padding: 24px; border-radius: 12px; border: 1px solid #e2e8f0;">
            <div style="text-align: center; padding-bottom: 20px; border-bottom: 2px solid #0284c7;">
                <h2 style="color: #0f172a; margin: 0; font-size: 24px; font-weight: 700;">{school_name}</h2>
                <p style="color: #64748b; margin: 4px 0 0 0; font-size: 14px;">Library Circulation Desk · Fine Settlement &amp; Payment Receipt</p>
            </div>

            <div style="background-color: #ecfdf5; border: 1px solid #10b981; border-radius: 8px; padding: 14px 18px; margin: 20px 0; text-align: center;">
                <span style="display: inline-block; background-color: #10b981; color: white; font-weight: bold; font-size: 13px; padding: 4px 12px; border-radius: 20px; text-transform: uppercase;">
                    Payment Settled &amp; Paid
                </span>
                <h3 style="color: #065f46; margin: 10px 0 4px 0; font-size: 20px;">Amount Settled: Rs. {fine_amt} {currency_symbol}</h3>
                <p style="color: #047857; margin: 0; font-size: 13px;">Official Invoice #{invoice_num} · Settled Date: {today_str}</p>
            </div>

            <p style="color: #334155; font-size: 15px; line-height: 1.6;">
                Dear <strong>{student_name}</strong>,
            </p>
            <p style="color: #475569; font-size: 14px; line-height: 1.6;">
                This email confirms that your library fine/penalty has been <strong>successfully settled in full</strong>. Your official tax invoice/receipt is attached to this email as a PDF document.
            </p>

            <table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
                <tr style="background-color: #f1f5f9;">
                    <th colspan="2" style="text-align: left; padding: 10px 14px; color: #1e293b; font-weight: 600; border-radius: 6px 6px 0 0;">
                        Student &amp; Circulation Details
                    </th>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b; width: 40%;">Library Section:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">
                        <span style="display: inline-block; background-color: {lib_badge_bg}; color: {lib_badge_color}; border: 1px solid {lib_badge_border}; padding: 3px 10px; border-radius: 6px; font-weight: 700; font-size: 13px;">
                            🏛️ {library_name}
                        </span>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Academic Grade &amp; Class:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">
                        <span style="display: inline-block; background-color: #f1f5f9; color: #334155; padding: 3px 8px; border-radius: 4px; font-size: 13px; font-weight: 600;">
                            Grade: {grade_val} &nbsp;·&nbsp; Class: {student_class}
                        </span>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Student Name &amp; ID:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">{student_name} <span style="color: #64748b; font-weight: 500;">(ID: {student_id})</span></td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Borrowed Book:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">{book_title}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Author / ISBN:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a;">{author} (ISBN: {isbn})</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Borrow Reference:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">{self.name}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Fine Reason / Type:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #b91c1c; font-weight: 700;">
                        {self.fine_reason}
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Return Condition:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a; font-weight: 600;">
                        {dict(self._fields['return_condition'].selection).get(self.return_condition, 'Good / Intact')}
                    </td>
                </tr>
                {fine_breakdown_rows}
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Issued Date / Due Date:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a;">{self.borrow_date or '-'} → {self.return_due_date or '-'}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Actual Returned Date:</td>
                    <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #0f172a;">{self.actual_return_date or today_str}</td>
                </tr>
                <tr style="background-color: #f8fafc;">
                    <td style="padding: 12px 14px; color: #0f172a; font-weight: 700; font-size: 15px;">Total Fine Settled:</td>
                    <td style="padding: 12px 14px; color: #059669; font-weight: 700; font-size: 16px;">Rs. {fine_amt} {currency_symbol}</td>
                </tr>
            </table>

            <div style="margin-top: 24px; padding: 16px; background-color: #ffffff; border-radius: 8px; border: 1px solid #e2e8f0;">
                <p style="margin: 0; color: #475569; font-size: 13px; line-height: 1.5;">
                    <strong style="color: #0f172a;">📎 Attachment Note:</strong> An official system invoice (<strong>{safe_name}_Fine_Receipt.pdf</strong>) has been generated and attached to this email. You can retain this for your school payment records.
                </p>
            </div>

            <div style="text-align: center; margin-top: 24px; color: #94a3b8; font-size: 12px;">
                <p style="margin: 0;">Thank you for settling your library dues promptly and supporting the library community.</p>
                <p style="margin: 4px 0 0 0;">{school_name} Library System</p>
            </div>
        </div>
        """

        # 3. Create and Send mail.mail
        mail_vals = {
            'subject': f"[{lib_unit_short}] Library Fine Settlement Invoice #{invoice_num} - {student_name} ({self.fine_reason})",
            'body_html': html_body,
            'email_to': target_email,
            'email_from': self.env.user.email_formatted or self.env.company.email_formatted,
            'attachment_ids': [(6, 0, attachment_ids)],
            'record_name': self.name,
            'model': 'library.borrow',
            'res_id': self.id,
        }
        mail = self.env['mail.mail'].sudo().create(mail_vals)
        mail.send()

        self.sudo().write({
            'fine_invoice_sent': True,
            'fine_invoice_sent_date': fields.Datetime.now(),
            'fine_invoice_recipient': target_email,
        })

        # Post chatter messages
        self.message_post(
            body=f"Official Fine Invoice <strong>{invoice_num}</strong> of Rs. {fine_amt} LKR ({self.fine_reason}) was emailed to <strong>{target_email}</strong> with PDF invoice attached.",
            message_type='notification'
        )
        if self.member_id:
            self.member_id.message_post(
                body=f"Fine Settlement Invoice <strong>{invoice_num}</strong> of Rs. {fine_amt} LKR for book '{book_title}' ({self.fine_reason}) was emailed to <strong>{target_email}</strong>.",
                message_type='notification'
            )

        return True, target_email

    def action_pay_fine(self):
        """Circulation Flow - Fine fully settled with auto-invoice, email dispatch, and instant standard PDF invoice download."""
        today = fields.Date.today()
        for record in self:
            record.sudo().write({
                'fine_state': 'paid',
                'fine_paid_date': today,
            })
            record.message_post(
                body=f"Fine of Rs. {record.total_fine_amount:,.2f} LKR ({record.fine_reason}) was FULLY SETTLED / PAID by student on {today}.",
                message_type='comment'
            )
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()

            # Auto-generate invoice if total_fine_amount > 0
            if record.total_fine_amount > 0:
                inv = record._create_or_get_fine_invoice()
                record._send_fine_invoice_email()

        if len(self) == 1 and self.invoice_id:
            return self.action_download_invoice()
        return True

    def action_send_invoice_email(self):
        """Manually send or resend the settlement invoice email to the student."""
        self.ensure_one()
        if not self.invoice_id:
            inv = self._create_or_get_fine_invoice()
            if not inv:
                raise UserError("No fine invoice could be found or generated for this record.")
        
        success, recipient_or_err = self._send_fine_invoice_email()
        if success:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Invoice Emailed!',
                    'message': f"Settlement invoice {self.invoice_id.name} was successfully emailed to {recipient_or_err}.",
                    'type': 'success',
                    'sticky': False,
                }
            }
        else:
            raise UserError(f"Could not send invoice email: {recipient_or_err}")

    def action_view_invoice(self):
        """Open the generated fine invoice in account.move form view."""
        self.ensure_one()
        if not self.invoice_id:
            raise UserError("No invoice has been created for this borrowing record yet.")
        return {
            'name': 'Fine Settlement Invoice',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': self.invoice_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_download_invoice(self):
        """Circulation Flow - Direct download of the Fine Settlement PDF Invoice."""
        self.ensure_one()
        if not self.invoice_id:
            if self.total_fine_amount and self.total_fine_amount > 0:
                self._create_or_get_fine_invoice()
            else:
                raise UserError("No invoice has been created for this borrowing record yet.")
        if not self.invoice_id:
            raise UserError("No invoice record is available to download.")
        return self.env.ref('account.account_invoices').report_action(self.invoice_id)

    def action_waive_fine(self):
        """Circulation Flow - Fine Waived by Library Head"""
        if not (self.env.user.has_group('library.group_library_manager') or self.env.su):
            raise UserError("Only the Library Head / Manager has permission to waive late fines.")
        today = fields.Date.today()
        for record in self:
            record.sudo().write({
                'fine_state': 'waived',
                'fine_waived_date': today,
            })
            record.message_post(
                body=f"Fine of Rs. {record.total_fine_amount:,.2f} LKR ({record.fine_reason}) was WAIVED by Library Head ({self.env.user.name}) on {today}.",
                message_type='comment'
            )
            if record.member_id:
                record.member_id.sudo()._compute_borrow_counts()
