# -*- coding: utf-8 -*-
import re
from odoo import models, fields, api

class LibraryStaffCode(models.Model):
    _name = 'library.staff.code'
    _description = 'Staff Code / Employee Code'
    _order = 'name asc'

    name = fields.Char(string='Staff Code', required=True, index=True)
    description = fields.Char(string='Description / Department')

    _sql_constraints = [
        ('name_uniq', 'unique (name)', 'The Staff Code must be unique!')
    ]


class LibraryMember(models.Model):
    _name = 'library.member'
    _description = 'Library Member / Student'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    DESIGNATION_SELECTION = [
        ('principal', 'Principal / Head of School'),
        ('deputy_principal', 'Deputy Principal / Vice Principal'),
        ('section_head', 'Sectional Head / Head of Department (HOD)'),
        ('senior_teacher', 'Senior Teacher'),
        ('teacher', 'Teacher'),
        ('assistant_teacher', 'Assistant Teacher'),
        ('primary_teacher', 'Primary School Teacher'),
        ('secondary_teacher', 'Secondary School Teacher'),
        ('preschool_teacher', 'Pre-School / Kindergarten Teacher'),
        ('special_education_teacher', 'Special Education Teacher'),
        ('subject_teacher', 'Subject Teacher'),
        ('class_teacher', 'Class Teacher'),
        ('it_instructor', 'IT / Computer Instructor'),
        ('librarian', 'Teacher Librarian / Head Librarian'),
        ('assistant_librarian', 'Assistant Librarian'),
        ('lab_instructor', 'Laboratory Instructor'),
        ('sports_coach', 'Sports Coach / Physical Training Instructor'),
        ('counselor', 'School Counselor / Student Advisor'),
        ('administrative_staff', 'Administrative Staff / Office Executive'),
        ('other', 'Other'),
    ]

    TEACHING_SUBJECT_SELECTION = [
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('physics', 'Physics'),
        ('chemistry', 'Chemistry'),
        ('biology', 'Biology'),
        ('combined_mathematics', 'Combined Mathematics'),
        ('english_language', 'English Language'),
        ('english_literature', 'English Literature'),
        ('sinhala_language', 'Sinhala Language & Literature'),
        ('tamil_language', 'Tamil Language & Literature'),
        ('history', 'History'),
        ('geography', 'Geography'),
        ('civics', 'Civics & Governance'),
        ('ict', 'Information & Communication Technology (ICT)'),
        ('computer_science', 'Computer Science'),
        ('commerce', 'Commerce & Accounting'),
        ('business_studies', 'Business Studies'),
        ('economics', 'Economics'),
        ('buddhism', 'Buddhism'),
        ('islam', 'Islam'),
        ('christianity', 'Christianity'),
        ('hinduism', 'Hinduism'),
        ('art', 'Art / Fine Arts'),
        ('music_oriental', 'Music (Oriental)'),
        ('music_western', 'Music (Western)'),
        ('dancing', 'Dancing'),
        ('drama', 'Drama & Theatre'),
        ('health_pe', 'Health & Physical Education'),
        ('home_economics', 'Home Economics / Food Science'),
        ('general_knowledge', 'General Knowledge / Life Skills'),
        ('primary_education', 'Primary Education (General)'),
        ('french', 'French'),
        ('german', 'German'),
        ('japanese', 'Japanese'),
        ('chinese', 'Chinese'),
        ('other', 'Other Subject'),
    ]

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
        ('LKG', 'LKG'),
        ('UKG', 'UKG'),
        ('Kindergarten', 'Kindergarten'),
        ('Grade 1', 'Grade 1'),
        ('Grade 2', 'Grade 2'),
        ('Grade 3', 'Grade 3'),
        ('Grade 4', 'Grade 4'),
        ('Grade 5', 'Grade 5'),
        ('Grade 6', 'Grade 6'),
        ('Grade 7', 'Grade 7'),
        ('Grade 8', 'Grade 8'),
        ('Grade 9', 'Grade 9'),
        ('Grade 10', 'Grade 10'),
        ('Grade 11', 'Grade 11'),
        ('Grade 12', 'Grade 12'),
        ('Grade 13', 'Grade 13'),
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

    def _default_institution_type(self):
        return self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')

    institution_type = fields.Selection([
        ('school', 'School Library'),
        ('university', 'University Library'),
        ('public', 'Public National Library'),
    ], string='Library Type', default=_default_institution_type, required=True, tracking=True)

    department_id = fields.Many2one(
        'library.department',
        string='Faculty',
        tracking=True,
    )
    department_code = fields.Char(related='department_id.code', string='Dept Code', readonly=True)
    national_id = fields.Char(string='National ID (NIC)', tracking=True)
    BATCH_SELECTION = [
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
    ]

    ACADEMIC_YEAR_SELECTION = [
        ('foundation', 'Foundation / Pre-University'),
        ('y1s1', '1st Year - Semester 1'),
        ('y1s2', '1st Year - Semester 2'),
        ('y2s1', '2nd Year - Semester 1'),
        ('y2s2', '2nd Year - Semester 2'),
        ('y3s1', '3rd Year - Semester 1'),
        ('y3s2', '3rd Year - Semester 2'),
        ('y4s1', '4th Year - Semester 1'),
        ('y4s2', '4th Year - Semester 2'),
        ('msc1', 'Postgraduate / Masters (Year 1)'),
        ('msc2', 'Postgraduate / Masters (Year 2)'),
        ('phd', 'PhD / Doctoral Researcher'),
    ]

    degree_program_id = fields.Many2one(
        'library.degree.program',
        string='Degree Program',
        domain="[('university_id', '=?', school_id), ('department_id', '=?', department_id)]",
        tracking=True
    )
    academic_degree = fields.Char(string='Degree Program Name', compute='_compute_academic_degree', store=True, readonly=False, tracking=True)
    academic_year = fields.Selection(ACADEMIC_YEAR_SELECTION, string='Academic Year', tracking=True)
    batch = fields.Selection(
        BATCH_SELECTION,
        string='Batch',
        default='24.1',
        tracking=True,
    )

    @api.depends('degree_program_id', 'degree_program_id.name')
    def _compute_academic_degree(self):
        for rec in self:
            if rec.degree_program_id:
                rec.academic_degree = rec.degree_program_id.name
            elif not rec.academic_degree:
                rec.academic_degree = False

    @api.onchange('degree_program_id')
    def _onchange_degree_program_id(self):
        if self.degree_program_id:
            if self.degree_program_id.department_id and not self.department_id:
                self.department_id = self.degree_program_id.department_id
            if self.degree_program_id.university_id and not self.school_id:
                self.school_id = self.degree_program_id.university_id

    @api.onchange('school_id')
    def _onchange_school_id_degree(self):
        if self.institution_type == 'university' and self.school_id:
            if self.degree_program_id and self.degree_program_id.university_id != self.school_id:
                self.degree_program_id = False
            domain = [('university_id', '=', self.school_id.id)]
            if self.school_id.allowed_degree_program_ids:
                domain = [('id', 'in', self.school_id.allowed_degree_program_ids.ids)]
            if self.department_id:
                domain.append(('department_id', '=', self.department_id.id))
            return {'domain': {'degree_program_id': domain}}

    @api.onchange('department_id')
    def _onchange_department_id_degree(self):
        if self.institution_type == 'university':
            if self.degree_program_id and self.department_id and self.degree_program_id.department_id and self.degree_program_id.department_id != self.department_id:
                self.degree_program_id = False
            domain = []
            if self.school_id:
                if self.school_id.allowed_degree_program_ids:
                    domain = [('id', 'in', self.school_id.allowed_degree_program_ids.ids)]
                else:
                    domain = [('university_id', '=', self.school_id.id)]
            if self.department_id:
                domain.append(('department_id', '=', self.department_id.id))
            return {'domain': {'degree_program_id': domain}}
    member_category = fields.Selection([
        ('student', 'Student'),
        ('teacher', 'School Teacher'),
        ('lecturer', 'University Lecturer and Professor'),
        ('staff', 'Faculty and Staff'),
        ('public_reader', 'General Public Member'),
        ('researcher', 'Researcher and Scholar'),
        ('senior_citizen', 'Senior Citizen'),
        ('child', 'Child Member'),
    ], string='Member Category', default='student', tracking=True)

    is_educator = fields.Boolean(string='Is Educator', compute='_compute_is_educator', store=True, tracking=True)
    educator_title = fields.Selection([
        ('mr', 'Mr.'),
        ('mrs', 'Mrs.'),
        ('ms', 'Ms.'),
        ('dr', 'Dr.'),
        ('prof', 'Prof.'),
        ('rev', 'Rev.'),
    ], string='Honorific Title', tracking=True)
    educator_designation = fields.Selection(
        DESIGNATION_SELECTION,
        string='Designation',
        tracking=True,
        help='Select Designation / Role'
    )
    teaching_subject = fields.Selection(
        TEACHING_SUBJECT_SELECTION,
        string='Teaching Subject',
        tracking=True,
        help='Select Teaching Subject'
    )
    staff_code_id = fields.Many2one(
        'library.staff.code',
        string='Staff Code',
        tracking=True,
    )
    employee_code = fields.Char(string='Staff Code', tracking=True)

    @api.onchange('staff_code_id')
    def _onchange_staff_code_id(self):
        if self.staff_code_id:
            self.employee_code = self.staff_code_id.name

    @api.onchange('employee_code')
    def _onchange_employee_code(self):
        if self.employee_code:
            code_rec = self.env['library.staff.code'].search([('name', '=ilike', self.employee_code.strip())], limit=1)
            if code_rec:
                self.staff_code_id = code_rec.id

    name = fields.Char(string='Full Name', required=True, tracking=True)
    member_number = fields.Char(string='Library Card Number', required=True, copy=False, tracking=True, default=lambda self: 'LIB-NEW')
    user_id = fields.Many2one('res.users', string='Related User', tracking=True)

    def _default_school_id(self):
        self.env.cr.execute("SELECT 1 FROM information_schema.tables WHERE table_name = 'library_school'")
        if not self.env.cr.fetchone():
            return False
        itype = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')
        if itype == 'university':
            default_uni_id = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            if default_uni_id and default_uni_id.isdigit():
                return int(default_uni_id)
            uni = self.env['library.school'].search([('institution_type', 'in', ('university', 'institute'))], limit=1)
            return uni.id if uni else False
        elif itype == 'public':
            default_pub_id = self.env['ir.config_parameter'].sudo().get_param('library.default_public_library_id')
            if default_pub_id and default_pub_id.isdigit():
                return int(default_pub_id)
            pub = self.env['library.school'].search([('institution_type', '=', 'public_library')], limit=1)
            return pub.id if pub else False
        else:
            school = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1)
            if school:
                return school.id
            default_school_id = self.env['ir.config_parameter'].sudo().get_param('library.default_school_id')
            if default_school_id and default_school_id.isdigit():
                sch = self.env['library.school'].browse(int(default_school_id))
                if sch.exists():
                    return sch.id
            return False

    school_id = fields.Many2one(
        'library.school',
        string='School Name',
        default=_default_school_id,
        tracking=True,
    )
    school_logo = fields.Image(
        string='School / Institution Logo',
        related='school_id.image',
        readonly=True
    )
    school_name = fields.Selection(
        SCHOOL_SELECTION,
        string='School Name',
        default="ILMA International Girls' School",
        tracking=True,
    )
    grade_id = fields.Many2one(
        'library.grade',
        string='Grade',
        tracking=True,
    )
    grade = fields.Selection(
        GRADE_SELECTION,
        string='Grade',
        default='Grade 10',
        tracking=True,
    )
    class_section = fields.Selection(
        SECTION_SELECTION,
        string='Class Section',
        default='A',
        tracking=True,
    )
    student_class = fields.Char(string='Class', compute='_compute_student_class', store=True, tracking=True)
    student_id_number = fields.Char(string='Student ID', tracking=True)
    email = fields.Char(string='Email', tracking=True)
    phone = fields.Char(string='Phone', tracking=True)
    address = fields.Text(string='Address')
    partner_id = fields.Many2one('res.partner', string='Related Partner / Customer', tracking=True, copy=False)
    invoice_count = fields.Integer(string='Invoices Count', compute='_compute_invoice_count')
    joined_date = fields.Date(string='Membership Start Date', default=fields.Date.context_today, tracking=True)
    expiry_date = fields.Date(string='Membership Expiry Date', tracking=True)
    days_remaining = fields.Integer(string='Days Remaining', compute='_compute_membership_validity')
    max_borrow_limit = fields.Integer(string='Max Borrow Limit', default=3, help='Maximum simultaneous active book loans allowed (fixed at 3 books for all students).')
    is_librarian = fields.Boolean(compute='_compute_is_librarian')
    
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    ambition_id = fields.Many2one('library.ambition', string='Career Ambition', tracking=True)
    ambition_category_ids = fields.Many2many('library.category', string='Ambition Recommended Categories', related='ambition_id.category_ids', readonly=True)
    ambition_book_count = fields.Integer(string='Recommended Books', compute='_compute_ambition_stats')
    
    interest_ids = fields.Many2many(
        'library.interest',
        'library_member_interest_rel',
        'member_id',
        'interest_id',
        string='Interests and Hobbies',
        tracking=True,
        help='Favorite reading interests, hobbies, or passion subjects'
    )
    interest_book_count = fields.Integer(string='Interest Books Count', compute='_compute_interest_stats')
    block_reason = fields.Text(string='Block Reason', tracking=True)
    block_reason_display = fields.Char(string='Reason for Block', compute='_compute_block_reason_display', store=True)
    can_borrow = fields.Boolean(string='Eligible to Borrow', compute='_compute_borrow_eligibility')
    borrow_eligibility_status = fields.Char(string='Borrowing Eligibility Status', compute='_compute_borrow_eligibility')
    borrow_restriction_reasons = fields.Html(string='Borrowing Restrictions and Policy', compute='_compute_borrow_eligibility')
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('blocked', 'Blocked'),
    ], string='Membership Status', default='active', tracking=True, compute='_compute_state', store=True, readonly=False)

    membership_validity = fields.Char(string='Membership Validity', compute='_compute_membership_validity')

    avatar_image = fields.Image(string='Avatar Image', max_width=1024, max_height=1024)
    active = fields.Boolean(string='Active', default=True)

    ilma_student_id = fields.Many2one(
        'ilma.student',
        string='Linked Student Record',
        index=True,
        ondelete='set null',
        copy=False,
        help='Original student profile in Ilma Students app',
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Linked Employee Record',
        index=True,
        ondelete='set null',
        copy=False,
        help='Original staff or teacher profile in Employees app',
    )

    @api.model
    def _get_next_student_id_for_grade_and_section(self, grade, class_section='A'):
        import re
        if not grade:
            grade = 'Grade 1'
        match = re.search(r'\d+', str(grade))
        grade_num = match.group() if match else '1'
        section = class_section or 'A'
        prefix = f"{grade_num}-{section}-"
        legacy_prefix = f"GRA-{grade_num}-{section}-"
        
        existing_records = self.sudo().search([
            '|',
            ('student_id_number', '=like', f"{prefix}%"),
            ('student_id_number', '=like', f"{legacy_prefix}%")
        ])
        max_num = 0
        for rec in existing_records:
            val = rec.student_id_number or ''
            if val.startswith('GRA-'):
                val = val[4:]
            if val.startswith(prefix):
                remainder = val[len(prefix):]
                parts = remainder.split('-')
                try:
                    num = int(parts[0])
                    if num > max_num:
                        max_num = num
                except (ValueError, IndexError):
                    pass
        next_num = max_num + 1
        return f"{prefix}{next_num:03d}"

    @api.depends('member_category')
    def _compute_is_educator(self):
        for record in self:
            record.is_educator = record.member_category in ['teacher', 'lecturer']

    @api.model
    def _get_next_educator_id(self, institution_type='school', department_id=None):
        """Auto-generate Teacher ID (TID-001) or Lecturer ID (LEC-001) based on institution type."""
        import re
        if institution_type == 'university':
            prefix = 'LEC-'
        else:
            prefix = 'TID-'

        dept_code = ''
        if department_id and institution_type == 'university':
            dept = self.env['library.department'].browse(department_id) if isinstance(department_id, int) else department_id
            if dept and dept.exists() and dept.code:
                clean_dept = re.sub(r'[^A-Za-z0-9]', '', str(dept.code)).upper()[:4]
                if clean_dept:
                    dept_code = f"{clean_dept}-"

        full_prefix = f"{prefix}{dept_code}"
        existing_records = self.sudo().search([
            '|',
            ('student_id_number', '=like', f"{full_prefix}%"),
            ('member_number', '=like', f"{full_prefix}%")
        ])
        max_num = 0
        for rec in existing_records:
            for val in [rec.student_id_number, rec.member_number]:
                if val and val.startswith(full_prefix):
                    remainder = val[len(full_prefix):]
                    parts = remainder.split('-')
                    try:
                        num = int(parts[0])
                        if num > max_num:
                            max_num = num
                    except (ValueError, IndexError):
                        pass
        next_num = max_num + 1
        return f"{full_prefix}{next_num:03d}"

    @api.model
    def _get_next_university_student_id(self, school_id=None, department_id=None, batch='24.1'):
        """
        Generate faculty-wise and batch-wise student ID for universities.
        e.g., Computing batch 24.1 -> SOC-24.1-001, Business batch 23.2 -> FOB-23.2-001, Engineering batch 22.1 -> FOE-22.1-001
        """
        import re
        dept = False
        if department_id:
            dept = self.env['library.department'].browse(department_id) if isinstance(department_id, int) else department_id

        # Faculty prefix
        fac_code = 'SOC'
        if dept and dept.exists():
            name_low = (dept.name or '').lower()
            code_up = (dept.code or '').upper()
            if 'computing' in name_low or 'it' in name_low or code_up in ['FCT', 'SOC', 'CS', 'IT']:
                fac_code = 'SOC'
            elif 'business' in name_low or 'management' in name_low or code_up in ['BUS', 'FOB', 'MGT']:
                fac_code = 'FOB'
            elif 'engineer' in name_low or code_up in ['ENG', 'FOE']:
                fac_code = 'FOE'
            elif 'medicine' in name_low or 'health' in name_low or code_up in ['MED', 'FOM']:
                fac_code = 'FOM'
            elif 'science' in name_low or code_up in ['SCI', 'FOS']:
                fac_code = 'FOS'
            elif 'law' in name_low or code_up in ['LAW', 'FOL']:
                fac_code = 'FOL'
            elif 'humanities' in name_low or 'arts' in name_low or code_up in ['HUM', 'FOH', 'FASS']:
                fac_code = 'FOH'
            elif dept.code:
                fac_code = re.sub(r'[^A-Za-z0-9]', '', str(dept.code)).upper()[:4]
            else:
                fac_code = re.sub(r'[^A-Za-z0-9]', '', str(dept.name)).upper()[:3]

        batch_str = str(batch or '24.1').strip()
        prefix = f"{fac_code}-{batch_str}-"

        # Search existing student IDs
        existing = self.sudo().search([
            '|',
            ('student_id_number', '=like', f"{prefix}%"),
            ('member_number', '=like', f"{prefix}%")
        ])
        max_num = 0
        for rec in existing:
            val = rec.student_id_number or rec.member_number or ''
            if val.startswith(prefix):
                rem = val[len(prefix):]
                parts = rem.split('-')
                try:
                    num = int(parts[0])
                    if num > max_num:
                        max_num = num
                except (ValueError, IndexError):
                    pass
        next_num = max_num + 1
        return f"{prefix}{next_num:03d}"

    @api.model
    def _get_next_student_id_for_grade(self, grade):
        return self._get_next_student_id_for_grade_and_section(grade, 'A')

    @api.model
    def _get_card_number_for_student(self, student_id_number=None):
        if not student_id_number or student_id_number in ['STU-NEW', 'LIB-NEW', False]:
            return '1-A-001'
        return str(student_id_number).strip()

    @api.depends('grade', 'grade_id', 'class_section', 'member_category', 'is_educator')
    def _compute_student_class(self):
        import re
        for record in self:
            if record.member_category in ['teacher', 'staff', 'lecturer'] or getattr(record, 'is_educator', False):
                record.student_class = False
                continue
            grade_str = record.grade_id.name or record.grade or 'Grade 1'
            match = re.search(r'\d+', str(grade_str))
            num = match.group() if match else '1'
            section = record.class_section or 'A'
            record.student_class = f"{num}-{section}"

    @api.onchange('member_category')
    def _onchange_member_category(self):
        if self.member_category in ['teacher', 'staff', 'lecturer']:
            self.grade = False
            self.grade_id = False
            self.class_section = False
            self.student_class = False
            if self.member_category in ['teacher', 'staff']:
                self.institution_type = 'school'
            else:
                self.institution_type = 'university'
            next_id = self._get_next_educator_id(self.institution_type, self.department_id)
            self.student_id_number = next_id
            self.member_number = next_id
            self.max_borrow_limit = 10
            self.library_tier = False
            self.department_id = False
            self.grade_id = False
            self.grade = False
            self.class_section = False
        elif self.member_category == 'student':
            self.max_borrow_limit = 3
            if not self.library_tier:
                self.library_tier = 'junior'
            if self.grade:
                next_id = self._get_next_student_id_for_grade_and_section(self.grade, self.class_section or 'A')
                self.student_id_number = next_id
                self.member_number = self._get_card_number_for_student(next_id)

    @api.onchange('institution_type')
    def _onchange_institution_type(self):
        res = {}
        if self.institution_type == 'school':
            if not self.library_tier:
                self.library_tier = 'junior'
            if not self.school_id or self.school_id.institution_type not in ('school', 'private_school'):
                self.school_id = self._default_school_id()
            if self.department_id and (self.department_id.institution_type != 'school' or (self.department_id.library_unit and self.department_id.library_unit != self.library_tier)):
                self.department_id = False
                self.grade_id = False
                self.grade = False
            res['domain'] = {
                'school_id': [('institution_type', 'in', ('school', 'private_school'))],
                'department_id': [('institution_type', '=', 'school'), ('library_unit', '=', self.library_tier or 'junior')]
            }
            if self.member_category == 'student' and self.grade:
                next_id = self._get_next_student_id_for_grade_and_section(self.grade, self.class_section or 'A')
                self.student_id_number = next_id
                self.member_number = self._get_card_number_for_student(next_id)
        elif self.institution_type == 'university':
            self.grade_id = False
            self.grade = False
            self.class_section = False
            self.library_tier = False
            
            # Default University
            default_uni_id = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            if default_uni_id and default_uni_id.isdigit() and self.env['library.school'].browse(int(default_uni_id)).exists():
                self.school_id = int(default_uni_id)
            else:
                default_uni = self.env['library.school'].search([('institution_type', 'in', ('university', 'institute'))], limit=1)
                self.school_id = default_uni.id if default_uni else False
            
            # Default Faculty
            if not self.department_id or self.department_id.institution_type != 'university':
                def_fac = self.env['library.department'].search([('institution_type', '=', 'university')], limit=1)
                self.department_id = def_fac.id if def_fac else False
            
            if not self.batch:
                self.batch = '24.1'

            res['domain'] = {
                'school_id': [('institution_type', 'in', ('university', 'institute'))],
                'department_id': [('institution_type', '=', 'university')]
            }
            if self.member_category == 'student':
                next_id = self._get_next_university_student_id(self.school_id, self.department_id, self.batch or '24.1')
                self.student_id_number = next_id
                self.member_number = next_id
        elif self.institution_type == 'public':
            self.grade_id = False
            self.grade = False
            self.class_section = False
            self.library_tier = False
            default_pub_id = self.env['ir.config_parameter'].sudo().get_param('library.default_public_library_id')
            if default_pub_id and default_pub_id.isdigit() and self.env['library.school'].browse(int(default_pub_id)).exists():
                self.school_id = int(default_pub_id)
            else:
                default_pub = self.env['library.school'].search([('institution_type', '=', 'public_library')], limit=1)
                self.school_id = default_pub.id if default_pub else False

            if not self.department_id or self.department_id.institution_type != 'public':
                def_div = self.env['library.department'].search([('institution_type', '=', 'public')], limit=1)
                self.department_id = def_div.id if def_div else False

            res['domain'] = {
                'school_id': [('institution_type', '=', 'public_library')],
                'department_id': [('institution_type', '=', 'public')]
            }

        if self.member_category in ['teacher', 'lecturer']:
            next_id = self._get_next_educator_id(self.institution_type, self.department_id)
            self.student_id_number = next_id
            self.member_number = next_id
            self.max_borrow_limit = 10
        return res

    @api.onchange('batch', 'school_id')
    def _onchange_batch_and_school(self):
        if self.institution_type == 'university' and self.member_category == 'student':
            next_id = self._get_next_university_student_id(self.school_id, self.department_id, self.batch or '24.1')
            self.student_id_number = next_id
            self.member_number = next_id

    @api.onchange('department_id')
    def _onchange_department_id(self):
        res = {}
        if self.institution_type == 'school' and self.department_id:
            # Sync library tier from department
            if self.department_id.library_unit:
                self.library_tier = self.department_id.library_unit

            # If current grade does not belong to the selected department/section, reset it
            if self.grade_id and self.grade_id.section_id != self.department_id:
                self.grade_id = False
                self.grade = False
            
            res['domain'] = {
                'grade_id': [('section_id', '=', self.department_id.id)]
            }
            if not self.class_section:
                self.class_section = 'A'
        elif self.institution_type == 'university' and self.member_category == 'student':
            next_id = self._get_next_university_student_id(self.school_id, self.department_id, self.batch or '24.1')
            self.student_id_number = next_id
            self.member_number = next_id
        elif not self.department_id:
            self.grade_id = False
            self.grade = False

        if self.member_category in ['teacher', 'lecturer']:
            next_id = self._get_next_educator_id(self.institution_type, self.department_id)
            self.student_id_number = next_id
            self.member_number = next_id

        return res

    @api.onchange('library_tier')
    def _onchange_library_tier(self):
        if self.institution_type == 'school':
            tier = self.library_tier or 'junior'
            if self.department_id and self.department_id.library_unit and self.department_id.library_unit != tier:
                self.department_id = False
                self.grade_id = False
                self.grade = False
                self.student_class = False
            return {
                'domain': {
                    'department_id': [('institution_type', '=', 'school'), ('library_unit', '=', tier)],
                }
            }

    @api.onchange('grade_id')
    def _onchange_grade_id(self):
        if self.grade_id:
            self.grade = self.grade_id.name
            if self.grade_id.section_id and self.department_id != self.grade_id.section_id:
                self.department_id = self.grade_id.section_id
            if self.grade_id.library_unit:
                self.library_tier = self.grade_id.library_unit
            next_id = self._get_next_student_id_for_grade_and_section(self.grade, self.class_section or 'A')
            self.student_id_number = next_id
            self.member_number = self._get_card_number_for_student(next_id)

    @api.onchange('grade', 'class_section')
    def _onchange_grade_and_section(self):
        if self.grade and not self.grade_id:
            g_rec = self.env['library.grade'].search([('name', '=', self.grade)], limit=1)
            if g_rec:
                self.grade_id = g_rec.id
                if g_rec.section_id and not self.department_id:
                    self.department_id = g_rec.section_id
        if self.grade:
            next_id = self._get_next_student_id_for_grade_and_section(self.grade, self.class_section or 'A')
            self.student_id_number = next_id
            self.member_number = self._get_card_number_for_student(next_id)

    @api.onchange('student_id_number')
    def _onchange_student_id_number(self):
        if self.student_id_number:
            if self.member_category in ['teacher', 'staff', 'lecturer']:
                self.member_number = self.student_id_number
            else:
                self.member_number = self._get_card_number_for_student(self.student_id_number)

    @api.onchange('member_number')
    def _onchange_member_number(self):
        if self.member_number:
            self.student_id_number = self.member_number

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            cat = vals.get('member_category', 'student')
            itype = vals.get('institution_type', 'school')
            dept = vals.get('department_id')
            if cat in ['teacher', 'staff', 'lecturer']:
                if cat in ['teacher', 'staff'] and not vals.get('institution_type'):
                    vals['institution_type'] = 'school'
                    itype = 'school'
                elif cat == 'lecturer' and not vals.get('institution_type'):
                    vals['institution_type'] = 'university'
                    itype = 'university'
                curr_id = vals.get('student_id_number')
                if not curr_id or curr_id in ['LIB-NEW', 'STU-NEW'] or not (curr_id.startswith('TID-') or curr_id.startswith('TCH-') or curr_id.startswith('LEC-') or curr_id.startswith('STF-')):
                    vals['student_id_number'] = self._get_next_educator_id(itype, dept)
                vals['member_number'] = vals['student_id_number']
                if not vals.get('max_borrow_limit') or vals.get('max_borrow_limit') == 3:
                    vals['max_borrow_limit'] = 10
                if vals.get('staff_code_id') and not vals.get('employee_code'):
                    staff_rec = self.env['library.staff.code'].browse(vals['staff_code_id'])
                    if staff_rec.exists():
                        vals['employee_code'] = staff_rec.name
                elif vals.get('employee_code') and not vals.get('staff_code_id'):
                    staff_rec = self.env['library.staff.code'].search([('name', '=ilike', str(vals['employee_code']).strip())], limit=1)
                    if not staff_rec:
                        staff_rec = self.env['library.staff.code'].create({'name': str(vals['employee_code']).strip()})
                    vals['staff_code_id'] = staff_rec.id
            elif cat == 'student':
                vals['max_borrow_limit'] = 3
                if itype == 'university':
                    if not vals.get('student_id_number') or vals.get('student_id_number') in ['LIB-NEW', 'STU-NEW']:
                        vals['student_id_number'] = self._get_next_university_student_id(vals.get('school_id'), vals.get('department_id'), vals.get('batch', '24.1'))
                    if not vals.get('member_number') or vals.get('member_number') in ['LIB-NEW', 'STU-NEW']:
                        vals['member_number'] = vals['student_id_number']
                elif itype == 'school':
                    if (not vals.get('student_id_number') or vals.get('student_id_number') in ['LIB-NEW', 'STU-NEW']) and vals.get('grade'):
                        vals['student_id_number'] = self._get_next_student_id_for_grade_and_section(vals.get('grade'), vals.get('class_section', 'A'))
                    if not vals.get('member_number') or vals.get('member_number') in ['LIB-NEW', 'STU-NEW']:
                        vals['member_number'] = self._get_card_number_for_student(vals.get('student_id_number'))
        return super().create(vals_list)

    def write(self, vals):
        # Enforce uniform borrow limit of 3 books for all students
        if 'member_category' in vals and vals['member_category'] == 'student':
            vals['max_borrow_limit'] = 3
        elif 'max_borrow_limit' in vals:
            for record in self:
                if record.member_category == 'student' and vals.get('member_category', 'student') == 'student':
                    vals['max_borrow_limit'] = 3
        return super().write(vals)
    
    @api.depends('name', 'student_id_number')
    def _compute_display_name(self):
        for record in self:
            if record.student_id_number:
                record.display_name = f"{record.name} [{record.student_id_number}]"
            else:
                record.display_name = record.name

    @api.model
    def _name_search(self, name='', args=None, operator='ilike', limit=100, order=None):
        from odoo.osv import expression
        args = args or []
        if name:
            domain = ['|', '|', '|', '|',
                      ('name', operator, name),
                      ('student_id_number', operator, name),
                      ('student_class', operator, name),
                      ('member_number', operator, name),
                      ('email', operator, name)]
            return self._search(expression.AND([domain, args]), limit=limit, order=order)
        return super()._name_search(name=name, args=args, operator=operator, limit=limit, order=order)
    
    borrow_ids = fields.One2many('library.borrow', 'member_id', string='Borrow History')
    active_borrow_ids = fields.One2many(
        'library.borrow',
        'member_id',
        string='Currently Borrowed Books',
        domain=[('state', 'in', ['issued', 'expired'])],
    )
    fine_borrow_ids = fields.One2many(
        'library.borrow',
        'member_id',
        string='Fines & Penalties',
        domain=['|', ('fine_state', 'in', ['unpaid', 'paid', 'waived']), ('total_fine_amount', '>', 0)],
    )
    active_borrow_count = fields.Integer(string='Active Borrows', compute='_compute_borrow_counts', store=True)
    total_borrow_count = fields.Integer(string='Total Borrows', compute='_compute_borrow_counts', store=True)
    unpaid_fines_total = fields.Monetary(string='Outstanding Fines (Rs.)', currency_field='currency_id', compute='_compute_borrow_counts', store=True)
    paid_fines_total = fields.Monetary(string='Paid Fines (Rs.)', currency_field='currency_id', compute='_compute_borrow_counts', store=True)
    waived_fines_total = fields.Monetary(string='Waived Fines (Rs.)', currency_field='currency_id', compute='_compute_borrow_counts', store=True)
    total_fines_accrued = fields.Monetary(string='Total Fines Incurred (Rs.)', currency_field='currency_id', compute='_compute_borrow_counts', store=True)

    #  Top Readers & Recognition Tier System
    library_tier = fields.Selection([
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
    ], string='Library Tier', compute='_compute_library_tier', store=True, readonly=False, tracking=True)
    school_library_unit = fields.Selection(related='library_tier', readonly=False, string='Library Level')
    books_read_count = fields.Integer(string='Books Read', compute='_compute_borrow_counts', store=True, tracking=True)
    reading_points = fields.Integer(string='Reading Points (XP)', compute='_compute_borrow_counts', store=True, tracking=True)
    reader_tier = fields.Selection([
        ('none', 'Standard Reader'),
        ('bronze', 'Bronze Reader'),
        ('silver', 'Silver Reader'),
        ('gold', 'Gold Champion'),
        ('platinum', 'Platinum Elite'),
    ], string='Reader Honor Tier', default='none', compute='_compute_borrow_counts', store=True, readonly=False, tracking=True)
    reader_tier_auto = fields.Boolean(string='Auto Calculate Tier', default=True, help='Automatically upgrade tier based on books read.')
    reader_award_date = fields.Date(string='Tier Award Date', tracking=True)
    reader_badge_display = fields.Char(string='Reader Tier Badge', compute='_compute_reader_badge_display')

    @api.depends('grade', 'grade_id', 'grade_id.library_unit', 'department_id', 'department_id.library_unit', 'institution_type')
    def _compute_library_tier(self):
        junior_grades = {'playgroup', 'nursery', 'lkg', 'ukg', 'kindergarten', 'grade 1', 'grade 2', 'grade 3', 'grade 4', 'grade 5'}
        for record in self:
            if record.institution_type == 'school':
                if record.grade_id and record.grade_id.library_unit:
                    record.library_tier = record.grade_id.library_unit
                elif record.department_id and record.department_id.library_unit:
                    record.library_tier = record.department_id.library_unit
                elif record.grade:
                    grade_str = (record.grade_id.name if record.grade_id else (record.grade or '')).strip().lower()
                    if grade_str in junior_grades:
                        record.library_tier = 'junior'
                    else:
                        digits = re.findall(r'\d+', grade_str)
                        grade_num = int(digits[0]) if digits else 0
                        if 0 < grade_num <= 5:
                            record.library_tier = 'junior'
                        else:
                            record.library_tier = 'senior'
                elif record.library_tier:
                    record.library_tier = record.library_tier
                else:
                    record.library_tier = 'junior'
            else:
                record.library_tier = False

    def _compute_is_librarian(self):
        is_lib = self.env.user.has_group('library.group_library_user') or self.env.user.has_group('library.group_library_manager')
        for record in self:
            record.is_librarian = is_lib

    @api.depends('expiry_date')
    def _compute_state(self):
        today = fields.Date.today()
        for record in self:
            if record.state in ['blocked', 'draft']:
                continue
            if record.expiry_date and record.expiry_date < today:
                record.state = 'expired'
            elif record.state == 'expired' and (not record.expiry_date or record.expiry_date >= today):
                record.state = 'active'

    @api.depends('state', 'block_reason', 'unpaid_fines_total', 'active_borrow_count', 'borrow_ids.state', 'borrow_ids.days_overdue', 'borrow_ids.total_fine_amount', 'borrow_ids.fine_reason', 'borrow_ids.book_id.name')
    def _compute_block_reason_display(self):
        for record in self:
            if record.state == 'blocked':
                reasons = []
                if (record.unpaid_fines_total or 0.0) > 0.0:
                    reasons.append(f"Outstanding Fines: Rs. {record.unpaid_fines_total:,.2f}")
                
                damaged_or_lost = record.borrow_ids.filtered(lambda b: b.return_condition in ['damaged', 'lost'] and b.fine_state == 'unpaid')
                if damaged_or_lost:
                    reasons.append(f"Pending Damaged Book Penalty ({len(damaged_or_lost)} item(s))")

                overdue_loans = record.borrow_ids.filtered(lambda b: b.state == 'expired' or (b.days_overdue or 0) > 0)
                if overdue_loans:
                    titles = ", ".join(overdue_loans.mapped('book_id.name')[:2])
                    reasons.append(f"{len(overdue_loans)} Overdue Loan(s) ({titles})")
                elif record.active_borrow_count > 0:
                    reasons.append(f"{record.active_borrow_count} Active Loan(s)")
                
                if reasons:
                    record.block_reason_display = " & ".join(reasons)
                elif record.block_reason:
                    record.block_reason_display = record.block_reason
                else:
                    record.block_reason_display = "Account Blocked by Librarian"
            else:
                record.block_reason_display = ""

    @api.depends('state', 'expiry_date', 'joined_date', 'block_reason', 'block_reason_display')
    def _compute_membership_validity(self):
        today = fields.Date.today()
        for record in self:
            if record.state == 'blocked':
                record.days_remaining = 0
                reason_txt = record.block_reason_display or "Blocked"
                record.membership_validity = f"Blocked ({reason_txt})"
            elif record.state == 'draft':
                record.days_remaining = 0
                record.membership_validity = "Draft (Not Activated)"
            elif record.expiry_date and record.expiry_date < today:
                days_ago = (today - record.expiry_date).days
                record.days_remaining = -days_ago
                record.membership_validity = f"Expired ({days_ago} days ago)"
            elif record.expiry_date:
                days_left = (record.expiry_date - today).days
                record.days_remaining = days_left
                record.membership_validity = f"Active ({days_left} days left)"
            else:
                record.days_remaining = 0
                record.membership_validity = "Active (No Expiry Date)"

    @api.depends('state', 'expiry_date', 'active_borrow_count', 'max_borrow_limit', 'unpaid_fines_total', 'block_reason', 'block_reason_display')
    def _compute_borrow_eligibility(self):
        today = fields.Date.today()
        for record in self:
            reasons = []
            if record.state == 'blocked':
                block_desc = record.block_reason_display or record.block_reason or f"Account suspended by librarian due to unpaid fines of Rs. {record.unpaid_fines_total:,.2f} LKR or active loans."
                reasons.append(f"<li class='text-danger mb-1'> <strong>Account Blocked:</strong> {block_desc} Please settle any outstanding issues at the library counter to unblock your account.</li>")
            if record.unpaid_fines_total > 0:
                fine_reasons_list = [b.fine_reason for b in record.borrow_ids.filtered(lambda b: b.fine_state == 'unpaid' and b.fine_reason != 'No Fine')]
                reasons_str = f" ({', '.join(fine_reasons_list[:2])})" if fine_reasons_list else ""
                reasons.append(f"<li class='text-danger mb-1'> <strong>Outstanding Fines:</strong> You have unpaid library fines/penalties totaling <strong>Rs. {record.unpaid_fines_total:,.2f} LKR</strong>{reasons_str}. Borrowing new books is not allowed until all fines are settled.</li>")
            if record.state == 'expired' or (record.expiry_date and record.expiry_date < today):
                reasons.append(f"<li class='text-warning mb-1'> <strong>Membership Expired:</strong>Your library membership expired on <strong>{record.expiry_date}</strong>. Please contact the librarian to renew.</li>")
            if record.state == 'draft':
                reasons.append("<li class='text-muted mb-1'> <strong>Membership Draft:</strong>Your membership has not yet been activated.</li>")
            if record.active_borrow_count >= (record.max_borrow_limit or 3):
                reasons.append(f"<li class='text-primary mb-1'> <strong>Active Loan Limit Reached:</strong> You currently have <strong>{record.active_borrow_count}</strong> active borrowed book(s) (Maximum allowed limit: {record.max_borrow_limit or 3}). Please return a book to borrow another.</li>")

            if reasons:
                record.can_borrow = False
                record.borrow_eligibility_status = "Borrowing Restricted"
                record.borrow_restriction_reasons = f"<ul class='mb-0 ps-3'>{''.join(reasons)}</ul>"
            else:
                record.can_borrow = True
                record.borrow_eligibility_status = "Eligible to Borrow"
                remaining = max(0, (record.max_borrow_limit or 3) - record.active_borrow_count)
                record.borrow_restriction_reasons = f"<p class='text-success mb-0 fw-semibold'> <strong>Eligible to Borrow:</strong> Your membership is active and in good standing. You can borrow up to {remaining} more book(s).</p>"

    @api.onchange('school_id')
    def _onchange_school_id(self):
        if self.school_id:
            if self.school_id.name in dict(self.SCHOOL_SELECTION):
                self.school_name = self.school_id.name
            else:
                self.school_name = 'Other'

    @api.model_create_multi
    def create(self, vals_list):
        from datetime import timedelta
        today = fields.Date.today()
        for vals in vals_list:
            if not vals.get('joined_date'):
                vals['joined_date'] = today
            if not vals.get('expiry_date'):
                j_date = fields.Date.to_date(vals.get('joined_date')) or today
                vals['expiry_date'] = j_date + timedelta(days=365)
            if vals.get('school_id') and not vals.get('school_name'):
                school = self.env['library.school'].browse(vals['school_id'])
                if school.exists():
                    vals['school_name'] = school.name if school.name in dict(self.SCHOOL_SELECTION) else 'Other'
            elif not vals.get('school_name'):
                vals['school_name'] = "ILMA International Girls' School"
            
            # Synchronize grade and grade_id
            if vals.get('grade_id') and not vals.get('grade'):
                g_rec = self.env['library.grade'].browse(vals['grade_id'])
                if g_rec.exists():
                    vals['grade'] = g_rec.name
            elif vals.get('grade') and not vals.get('grade_id'):
                g_rec = self.env['library.grade'].search([('name', '=', vals['grade'])], limit=1)
                if g_rec:
                    vals['grade_id'] = g_rec.id

            grade = vals.get('grade', 'Grade 1')
            section = vals.get('class_section', 'A')
            if not vals.get('student_id_number') or str(vals.get('student_id_number', '')).strip() in ['STU-NEW', '']:
                vals['student_id_number'] = self._get_next_student_id_for_grade_and_section(grade, section)
            if not vals.get('member_number') or vals.get('member_number') in ['LIB-NEW', 'LIB-MEM-NEW', False]:
                vals['member_number'] = self._get_card_number_for_student(vals['student_id_number'])
        return super().create(vals_list)

    @api.onchange('joined_date')
    def _onchange_joined_date(self):
        if self.joined_date:
            from datetime import timedelta
            self.expiry_date = self.joined_date + timedelta(days=365)

    @api.depends('partner_id')
    def _compute_invoice_count(self):
        for record in self:
            if record.partner_id:
                record.invoice_count = self.env['account.move'].sudo().search_count([
                    ('partner_id', '=', record.partner_id.id),
                    ('move_type', '=', 'out_invoice'),
                ])
            else:
                record.invoice_count = 0

    def action_view_invoices(self):
        self.ensure_one()
        partner = self._get_or_create_partner()
        action = self.env['ir.actions.actions']._for_xml_id('account.action_move_out_invoice_type')
        action['domain'] = [('partner_id', '=', partner.id), ('move_type', '=', 'out_invoice')]
        action['context'] = {'default_move_type': 'out_invoice', 'default_partner_id': partner.id}
        return action

    def _get_or_create_partner(self):
        """Ensure a res.partner exists and is synced for this library student/member"""
        self.ensure_one()
        if self.partner_id:
            vals = {}
            if self.name and self.partner_id.name != self.name:
                vals['name'] = self.name
            if self.email and self.partner_id.email != self.email.strip():
                vals['email'] = self.email.strip()
            if self.phone and self.partner_id.phone != self.phone.strip():
                vals['phone'] = self.phone.strip()
            if self.address and self.partner_id.street != self.address:
                vals['street'] = self.address
            if vals:
                self.partner_id.sudo().write(vals)
            return self.partner_id

        partner = False
        if self.email and str(self.email).strip():
            partner = self.env['res.partner'].sudo().search([('email', '=ilike', str(self.email).strip())], limit=1)
        
        if not partner:
            partner_vals = {
                'name': self.name,
                'email': str(self.email).strip() if self.email else False,
                'phone': str(self.phone).strip() if self.phone else False,
                'street': self.address,
                'is_company': False,
                'customer_rank': 1,
                'comment': f"Library Member / Student ID: {self.student_id_number or self.member_number}",
            }
            partner = self.env['res.partner'].sudo().create(partner_vals)
        else:
            vals = {}
            if not partner.phone and self.phone:
                vals['phone'] = str(self.phone).strip()
            if not partner.street and self.address:
                vals['street'] = self.address
            if vals:
                partner.sudo().write(vals)

        self.sudo().write({'partner_id': partner.id})
        return partner

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'student_id_number' in vals and vals['student_id_number'] and 'member_number' not in vals:
                vals['member_number'] = str(vals['student_id_number']).strip()
            elif 'member_number' in vals and vals['member_number'] and 'student_id_number' not in vals:
                vals['student_id_number'] = str(vals['member_number']).strip()
        records = super().create(vals_list)
        for record in records:
            if record.email or record.phone:
                try:
                    record._get_or_create_partner()
                except Exception:
                    pass
        return records

    def write(self, vals):
        # Synchronize grade and grade_id
        if 'grade_id' in vals and vals['grade_id'] and 'grade' not in vals:
            g_rec = self.env['library.grade'].browse(vals['grade_id'])
            if g_rec.exists():
                vals['grade'] = g_rec.name
        elif 'grade' in vals and vals['grade'] and 'grade_id' not in vals:
            g_rec = self.env['library.grade'].search([('name', '=', vals['grade'])], limit=1)
            if g_rec:
                vals['grade_id'] = g_rec.id

        protected_fields = {'school_name', 'joined_date', 'expiry_date', 'grade', 'grade_id', 'class_section', 'student_id_number', 'state', 'max_borrow_limit'}
        if any(f in vals for f in protected_fields):
            is_lib = self.env.user.has_group('library.group_library_user') or self.env.user.has_group('library.group_library_manager')
            if not is_lib and not self.env.su:
                from odoo.exceptions import UserError
                raise UserError("Permission Denied: Only the Librarian can modify School, Membership Dates, Grade, Class Section, or Membership Status.")
        # Synchronize Student ID and Library Card Number (student ID = library card number)
        if 'student_id_number' in vals and vals['student_id_number'] and 'member_number' not in vals:
            vals['member_number'] = str(vals['student_id_number']).strip()
        elif 'member_number' in vals and vals['member_number'] and 'student_id_number' not in vals:
            vals['student_id_number'] = str(vals['member_number']).strip()
        res = super().write(vals)
        if any(k in vals for k in ['name', 'email', 'phone', 'address']):
            for record in self:
                if record.partner_id or record.email:
                    try:
                        record._get_or_create_partner()
                    except Exception:
                        pass
        return res

    @api.depends('borrow_ids', 'borrow_ids.state', 'borrow_ids.late_fee_amount', 'borrow_ids.damage_fine_amount', 'borrow_ids.total_fine_amount', 'borrow_ids.fine_state')
    def _compute_borrow_counts(self):
        for record in self:
            record.total_borrow_count = len(record.borrow_ids)
            record.active_borrow_count = len(record.borrow_ids.filtered(lambda b: b.state in ['borrowed', 'issued', 'expired']))
            unpaid_loans = record.borrow_ids.filtered(lambda b: b.fine_state == 'unpaid')
            paid_loans = record.borrow_ids.filtered(lambda b: b.fine_state == 'paid')
            waived_loans = record.borrow_ids.filtered(lambda b: b.fine_state == 'waived')
            record.unpaid_fines_total = sum(unpaid_loans.mapped('total_fine_amount'))
            record.paid_fines_total = sum(paid_loans.mapped('total_fine_amount'))
            record.waived_fines_total = sum(waived_loans.mapped('total_fine_amount'))
            record.total_fines_accrued = sum(record.borrow_ids.mapped('total_fine_amount'))
            
            #  Top Readers & XP Score
            returned_loans = record.borrow_ids.filtered(lambda b: b.state == 'returned')
            record.books_read_count = len(returned_loans)
            record.reading_points = (record.books_read_count * 10) + (record.active_borrow_count * 3)
            
            # Auto-assign tier if auto calculation is on
            if record.reader_tier_auto:
                if record.books_read_count >= 10 or record.reading_points >= 100:
                    record.reader_tier = 'gold'
                elif record.books_read_count >= 5 or record.reading_points >= 50:
                    record.reader_tier = 'silver'
                elif record.books_read_count >= 2 or record.reading_points >= 20:
                    record.reader_tier = 'bronze'
                else:
                    record.reader_tier = 'none'

    @api.depends('reader_tier')
    def _compute_reader_badge_display(self):
        for record in self:
            if record.reader_tier == 'gold':
                record.reader_badge_display = "Gold Champion"
            elif record.reader_tier == 'silver':
                record.reader_badge_display = "Silver Reader"
            elif record.reader_tier == 'bronze':
                record.reader_badge_display = "Bronze Reader"
            elif record.reader_tier == 'platinum':
                record.reader_badge_display = "Platinum Elite"
            else:
                record.reader_badge_display = "Standard Reader"

    def action_award_gold_tier(self):
        """Librarian manual award: Gold Champion"""
        for record in self:
            record.sudo().write({
                'reader_tier': 'gold',
                'reader_tier_auto': False,
                'reader_award_date': fields.Date.today(),
            })
            record.message_post(body=f"Awarded <strong>Gold Champion Reader</strong>tier by {self.env.user.name} on {fields.Date.today()}!")

    def action_award_silver_tier(self):
        """Librarian manual award: Silver Reader"""
        for record in self:
            record.sudo().write({
                'reader_tier': 'silver',
                'reader_tier_auto': False,
                'reader_award_date': fields.Date.today(),
            })
            record.message_post(body=f"Awarded <strong>Silver Reader</strong>tier by {self.env.user.name} on {fields.Date.today()}!")

    def action_award_bronze_tier(self):
        """Librarian manual award: Bronze Reader"""
        for record in self:
            record.sudo().write({
                'reader_tier': 'bronze',
                'reader_tier_auto': False,
                'reader_award_date': fields.Date.today(),
            })
            record.message_post(body=f"Awarded <strong>Bronze Reader</strong>tier by {self.env.user.name} on {fields.Date.today()}!")

    def action_reset_tier_auto(self):
        """Reset to auto calculated tier based on completed book reads"""
        for record in self:
            record.sudo().write({'reader_tier_auto': True})
            record._compute_borrow_counts()

    @api.model
    def action_recalculate_all_top_readers(self):
        """Batch action to refresh reading stats across all Grade 1 to 13 students"""
        students = self.search([])
        for s in students:
            s._compute_borrow_counts()
        return True

    def action_activate_membership(self):
        if not (self.env.user.has_group('library.group_library_user') or self.env.user.has_group('library.group_library_manager')):
            from odoo.exceptions import UserError
            raise UserError("Permission Denied: Only the Librarian has permission to activate or unblock student accounts.")
        self.write({
            'state': 'active',
            'block_reason': False,
        })

    def action_unblock_membership(self):
        return self.action_activate_membership()

    def action_block_membership(self):
        from odoo.exceptions import UserError
        if not (self.env.user.has_group('library.group_library_user') or self.env.user.has_group('library.group_library_manager')):
            raise UserError("Permission Denied: Only the Librarian has permission to block student accounts.")
        for record in self:
            reasons = []
            if (record.unpaid_fines_total or 0.0) >0.0:
                reasons.append(f"Unpaid late fines of Rs. {record.unpaid_fines_total:,.2f} LKR")
            if (record.active_borrow_count or 0) >0:
                overdue = len(record.borrow_ids.filtered(lambda b: b.state == 'expired'or (b.days_overdue or 0) >0))
                if overdue:
                    reasons.append(f"{overdue} Overdue Book Loan(s) pending return")
                else:
                    reasons.append(f"{record.active_borrow_count} Active Book Loan(s) unreturned")
            
            if not reasons:
                raise UserError(f"Block Failed: Student '{record.name}'has no unpaid fines and no active loans. Blocking is only for students with unpaid fines or active loans.")
            
            reason_str = " & ".join(reasons)
            record.write({
                'state': 'blocked',
                'block_reason': f"Blocked on {fields.Date.today()}: {reason_str}",
            })

    def action_renew_membership(self):
        from datetime import timedelta
        self.write({
            'state': 'active',
            'expiry_date': fields.Date.today() + timedelta(days=365)
        })

    def action_view_active_borrows(self):
        self.ensure_one()
        return {
            'name': f"Active Loans - {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'kanban,list,form',
            'domain': [('member_id', '=', self.id), ('state', 'in', ['issued', 'expired'])],
            'context': {'default_member_id': self.id, 'search_default_issued': 1},
        }

    def action_view_all_borrows(self):
        self.ensure_one()
        return {
            'name': f"Borrowing History - {self.name} [{self.student_id_number or ''}]",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'list,kanban,form',
            'domain': [('member_id', '=', self.id)],
            'context': {'default_member_id': self.id},
        }

    def action_view_fines(self):
        self.ensure_one()
        fines_tree_view = self.env.ref('library.view_library_borrow_fines_tree', raise_if_not_found=False)
        action = {
            'name': f"Late Fines & Penalties - {self.name} [{self.student_id_number or ''}]",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'list,kanban,form',
            'domain': [('member_id', '=', self.id), '|', ('fine_state', 'in', ['unpaid', 'paid', 'waived']), ('total_fine_amount', '>', 0)],
            'context': {'default_member_id': self.id},
        }
        if fines_tree_view:
            action['views'] = [(fines_tree_view.id, 'list'), (False, 'kanban'), (False, 'form')]
        return action

    @api.depends('ambition_id', 'ambition_id.category_ids', 'ambition_id.category_ids.book_ids', 'ambition_id.book_ids')
    def _compute_ambition_stats(self):
        for record in self:
            if record.ambition_id:
                cat_ids = record.ambition_id.category_ids.ids
                direct_book_ids = record.ambition_id.book_ids.ids
                domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else [('id', '=', False)]
                record.ambition_book_count = self.env['library.book'].search_count(domain)
            else:
                record.ambition_book_count = 0

    def action_view_recommended_books(self):
        self.ensure_one()
        cat_ids = self.ambition_id.category_ids.ids if self.ambition_id else []
        direct_book_ids = self.ambition_id.book_ids.ids if self.ambition_id else []
        domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else []
        return {
            'name': f"Recommended Books for {self.name}'s Ambition ({self.ambition_id.name if self.ambition_id else 'All'})",
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {'default_category_id': cat_ids[0] if cat_ids else False},
        }

    @api.depends('interest_ids', 'interest_ids.category_ids', 'interest_ids.book_ids')
    def _compute_interest_stats(self):
        for record in self:
            if record.interest_ids:
                cat_ids = record.interest_ids.mapped('category_ids').ids
                direct_book_ids = record.interest_ids.mapped('book_ids').ids
                domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else [('id', '=', False)]
                record.interest_book_count = self.env['library.book'].search_count(domain)
            else:
                record.interest_book_count = 0

    def action_view_interest_books(self):
        self.ensure_one()
        cat_ids = self.interest_ids.mapped('category_ids').ids
        direct_book_ids = self.interest_ids.mapped('book_ids').ids
        domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else []
        return {
            'name': f"Hobby & Interest Books for {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': domain,
        }

    @api.model
    def action_open_my_profile(self):
        user = self.env.user
        member = self.search([
            '|', ('user_id', '=', user.id), ('email', '=', user.login)
        ], limit=1)
        if not member:
            from datetime import timedelta
            member = self.sudo().create({
                'name': user.name or 'Student',
                'email': user.login or user.email,
                'user_id': user.id,
                'state': 'active',
                'joined_date': fields.Date.today(),
                'expiry_date': fields.Date.today() + timedelta(days=365),
                'school_name': 'Central College / Institute',
                'grade': 'Grade 11',
            })
        return {
            'name': 'My Membership Profile',
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'res_id': member.id,
            'view_mode': 'form',
            'target': 'current',
        }
