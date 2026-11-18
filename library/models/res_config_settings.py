# -*- coding: utf-8 -*-
from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # Institutional Type & Hierarchy Configuration
    library_institution_type = fields.Selection([
        ('school', 'School Library'),
        ('university', 'University Library'),
        ('public', 'Public National Library'),
    ], string='Library Type', config_parameter='library.institution_type', default='school')

    library_school_name = fields.Char(
        string='School Name',
        config_parameter='library.school_name',
        default="ILMA International Girls' School",
        help='Default name of the school or institute.'
    )
    library_default_school_id = fields.Many2one(
        'library.school',
        string='Default School',
        domain="[('institution_type', 'in', ('school', 'private_school'))]",
        help='Default school selected for students.'
    )
    library_school_logo = fields.Image(
        string='School Logo',
        related='library_default_school_id.image',
        readonly=True
    )
    library_default_university_id = fields.Many2one(
        'library.school',
        string='Default University / Campus',
        domain="[('institution_type', 'in', ('university', 'institute'))]",
        help='Default university or campus selected for students/staff.'
    )
    library_university_logo = fields.Image(
        string='University Logo',
        related='library_default_university_id.image',
        readonly=True
    )
    library_default_public_library_id = fields.Many2one(
        'library.school',
        string='Default Public Library / Branch',
        domain="[('institution_type', '=', 'public_library')]",
        help='Default public library or branch selected for members.'
    )
    library_public_library_logo = fields.Image(
        string='Public Library Logo',
        related='library_default_public_library_id.image',
        readonly=True
    )

    # 1. School Academic Sections (Checkboxes)
    library_section_eyfs = fields.Boolean(
        string='Early Years Foundation Stage (EYFS)',
        config_parameter='library.section_eyfs',
        default=True,
        help='Include Playgroup, Nursery, LKG, UKG (Ages 2-5)'
    )
    library_section_lprim = fields.Boolean(
        string='Lower Primary (Grades 1-2)',
        config_parameter='library.section_lprim',
        default=True,
        help='Include Grade 1 and Grade 2 (Ages 6-7)'
    )
    library_section_uprim = fields.Boolean(
        string='Upper Primary (Grades 3-5)',
        config_parameter='library.section_uprim',
        default=True,
        help='Include Grades 3, 4 and 5 (Ages 8-10)'
    )
    library_section_mid = fields.Boolean(
        string='Middle School (Grades 6-8)',
        config_parameter='library.section_mid',
        default=True,
        help='Include Grades 6, 7 and 8 (Ages 11-13)'
    )
    library_section_usec = fields.Boolean(
        string='Upper Secondary (Grades 9-10 / O-Level)',
        config_parameter='library.section_usec',
        default=True,
        help='Include Grades 9 and 10 (Ages 14-15)'
    )
    library_section_ssec = fields.Boolean(
        string='Senior Secondary (Grades 11-13 / A-Level)',
        config_parameter='library.section_ssec',
        default=True,
        help='Include Grades 11, 12 and 13 (Ages 16-18)'
    )

    # 2. School Class Divisions / Sections (Checkboxes)
    library_class_a = fields.Boolean(
        string='Class A',
        config_parameter='library.class_a',
        default=True
    )
    library_class_b = fields.Boolean(
        string='Class B',
        config_parameter='library.class_b',
        default=True
    )
    library_class_c = fields.Boolean(
        string='Class C',
        config_parameter='library.class_c',
        default=True
    )
    library_class_d = fields.Boolean(
        string='Class D',
        config_parameter='library.class_d',
        default=True
    )
    library_class_e = fields.Boolean(
        string='Class E',
        config_parameter='library.class_e',
        default=False
    )
    library_class_f = fields.Boolean(
        string='Class F',
        config_parameter='library.class_f',
        default=False
    )
    library_class_g = fields.Boolean(
        string='Class G',
        config_parameter='library.class_g',
        default=False
    )
    library_class_h = fields.Boolean(
        string='Class H',
        config_parameter='library.class_h',
        default=False
    )

    library_school_sections = fields.Char(
        string='School Sections Summary',
        config_parameter='library.school_sections',
        default='Class A, Class B, Class C, Class D',
        help='Configured school sections and class divisions summary.'
    )
    library_default_department_id = fields.Many2one(
        'library.department',
        string='Default Department',
        help='Default department or division selected for new members.'
    )

    @api.onchange('library_class_a', 'library_class_b', 'library_class_c', 'library_class_d',
                  'library_class_e', 'library_class_f', 'library_class_g', 'library_class_h')
    def _onchange_class_checkboxes(self):
        classes = []
        if self.library_class_a: classes.append('Class A')
        if self.library_class_b: classes.append('Class B')
        if self.library_class_c: classes.append('Class C')
        if self.library_class_d: classes.append('Class D')
        if self.library_class_e: classes.append('Class E')
        if self.library_class_f: classes.append('Class F')
        if self.library_class_g: classes.append('Class G')
        if self.library_class_h: classes.append('Class H')
        if classes:
            self.library_school_sections = ', '.join(classes)

    # -------------------------------------------------------------
    # School Library Unit Access Matrix by Section (Junior / Senior / E-Library)
    # -------------------------------------------------------------
    # 1. Junior Library Access Checkboxes (All 6 Sections)
    library_junior_access_eyfs = fields.Boolean(
        string='Early Years (EYFS)',
        config_parameter='library.junior_access_eyfs',
        default=True,
        help='Allow Early Years students (Playgroup, Nursery, LKG, UKG) to access & borrow from Junior Library.'
    )
    library_junior_access_lprim = fields.Boolean(
        string='Lower Primary (Grades 1-2)',
        config_parameter='library.junior_access_lprim',
        default=True,
        help='Allow Lower Primary students (Grades 1-2) to access & borrow from Junior Library.'
    )
    library_junior_access_uprim = fields.Boolean(
        string='Upper Primary (Grades 3-5)',
        config_parameter='library.junior_access_uprim',
        default=True,
        help='Allow Upper Primary students (Grades 3-5) to access & borrow from Junior Library.'
    )
    library_junior_access_mid = fields.Boolean(
        string='Middle School (Grades 6-8)',
        config_parameter='library.junior_access_mid',
        default=True,
        help='Allow Middle School students (Grades 6-8) to access & borrow from Junior Library.'
    )
    library_junior_access_usec = fields.Boolean(
        string='Upper Secondary (Grades 9-10)',
        config_parameter='library.junior_access_usec',
        default=True,
        help='Allow Upper Secondary students (Grades 9-10 / O-Level) to access & borrow from Junior Library.'
    )
    library_junior_access_ssec = fields.Boolean(
        string='Senior Secondary (Grades 11-13)',
        config_parameter='library.junior_access_ssec',
        default=True,
        help='Allow Senior Secondary students (Grades 11-13 / A-Level) to access & borrow from Junior Library.'
    )

    # 2. Senior Library Access Checkboxes (All 6 Sections)
    library_senior_access_eyfs = fields.Boolean(
        string='Early Years (EYFS)',
        config_parameter='library.senior_access_eyfs',
        default=False,
        help='Allow Early Years students to access & borrow from Senior Library.'
    )
    library_senior_access_lprim = fields.Boolean(
        string='Lower Primary (Grades 1-2)',
        config_parameter='library.senior_access_lprim',
        default=False,
        help='Allow Lower Primary students to access & borrow from Senior Library.'
    )
    library_senior_access_uprim = fields.Boolean(
        string='Upper Primary (Grades 3-5)',
        config_parameter='library.senior_access_uprim',
        default=False,
        help='Allow Upper Primary students to access & borrow from Senior Library.'
    )
    library_senior_access_mid = fields.Boolean(
        string='Middle School (Grades 6-8)',
        config_parameter='library.senior_access_mid',
        default=True,
        help='Allow Middle School students to access & borrow from Senior Library.'
    )
    library_senior_access_usec = fields.Boolean(
        string='Upper Secondary (Grades 9-10)',
        config_parameter='library.senior_access_usec',
        default=True,
        help='Allow Upper Secondary students to access & borrow from Senior Library.'
    )
    library_senior_access_ssec = fields.Boolean(
        string='Senior Secondary (Grades 11-13)',
        config_parameter='library.senior_access_ssec',
        default=True,
        help='Allow Senior Secondary students to access & borrow from Senior Library.'
    )

    # 3. E-Library Digital Access Checkboxes (All 6 Sections)
    library_elibrary_access_eyfs = fields.Boolean(
        string='Early Years (EYFS)',
        config_parameter='library.elibrary_access_eyfs',
        default=True,
        help='Allow Early Years students access to Digital E-Library.'
    )
    library_elibrary_access_lprim = fields.Boolean(
        string='Lower Primary (Grades 1-2)',
        config_parameter='library.elibrary_access_lprim',
        default=True,
        help='Allow Lower Primary students access to Digital E-Library.'
    )
    library_elibrary_access_uprim = fields.Boolean(
        string='Upper Primary (Grades 3-5)',
        config_parameter='library.elibrary_access_uprim',
        default=True,
        help='Allow Upper Primary students access to Digital E-Library.'
    )
    library_elibrary_access_mid = fields.Boolean(
        string='Middle School (Grades 6-8)',
        config_parameter='library.elibrary_access_mid',
        default=True,
        help='Allow Middle School students access to Digital E-Library.'
    )
    library_elibrary_access_usec = fields.Boolean(
        string='Upper Secondary (Grades 9-10)',
        config_parameter='library.elibrary_access_usec',
        default=True,
        help='Allow Upper Secondary students access to Digital E-Library.'
    )
    library_elibrary_access_ssec = fields.Boolean(
        string='Senior Secondary (Grades 11-13)',
        config_parameter='library.elibrary_access_ssec',
        default=True,
        help='Allow Senior Secondary students access to Digital E-Library.'
    )

    # School Junior / Senior Library Access Rules
    library_school_senior_restrict = fields.Boolean(
        string='Restrict Senior Library to Senior Students',
        config_parameter='library.school_senior_restrict',
        default=False,
        help='When enabled, Senior Library books can only be borrowed by Senior students (Grades 6-13). Junior students (Grades 1-5) can only borrow from Junior Library. Senior students can borrow from both.'
    )
    library_junior_max_grade = fields.Integer(
        string='Junior Library Max Grade',
        config_parameter='library.junior_max_grade',
        default=5,
        help='Maximum grade number considered Junior (e.g. 5 for Grade 1-5 Primary).'
    )

    # -------------------------------------------------------------
    # University Faculties & Academic Departments (Square Checkboxes)
    # -------------------------------------------------------------
    library_uni_fac_computing = fields.Boolean(
        string='Faculty of Computing & IT',
        config_parameter='library.uni_fac_computing',
        default=True,
        help='Faculty of Computing & Information Technology (CS, SE, Data Science, Cyber Security)'
    )
    library_uni_fac_business = fields.Boolean(
        string='Faculty of Business & Management',
        config_parameter='library.uni_fac_business',
        default=True,
        help='Faculty of Business Management, Accounting, Marketing, HR & Logistics'
    )
    library_uni_fac_engineering = fields.Boolean(
        string='Faculty of Engineering',
        config_parameter='library.uni_fac_engineering',
        default=True,
        help='Faculty of Engineering (Civil, Mechanical, Electrical, Mechatronics)'
    )
    library_uni_fac_science = fields.Boolean(
        string='Faculty of Applied Sciences',
        config_parameter='library.uni_fac_science',
        default=True,
        help='Faculty of Applied Sciences, Mathematics, Chemistry & Physics'
    )
    library_uni_fac_medicine = fields.Boolean(
        string='Faculty of Medicine & Health Sciences',
        config_parameter='library.uni_fac_medicine',
        default=True,
        help='Faculty of Medicine, Nursing, Pharmacy & Biomedical Sciences'
    )
    library_uni_fac_law = fields.Boolean(
        string='Faculty of Law',
        config_parameter='library.uni_fac_law',
        default=True,
        help='Faculty of Law & Legal Studies'
    )
    library_uni_fac_humanities = fields.Boolean(
        string='Faculty of Humanities & Social Sciences',
        config_parameter='library.uni_fac_humanities',
        default=True,
        help='Faculty of Arts, Languages, Social Sciences & Mass Communication'
    )
    library_uni_fac_graduate = fields.Boolean(
        string='Faculty of Graduate Studies & Research',
        config_parameter='library.uni_fac_graduate',
        default=True,
        help='Faculty of Graduate Studies, Masters, PhD & Research Institutes'
    )
    library_uni_faculties_summary = fields.Char(
        string='Active Faculties Summary',
        config_parameter='library.uni_faculties_summary',
        default='Computing, Business, Engineering, Science, Medicine, Law',
        help='Summary of operational faculties configured for the university.'
    )

    # University Academic Batches / Intakes (Square Checkboxes)
    library_uni_batch_21_1 = fields.Boolean(
        string='Batch 21.1',
        config_parameter='library.uni_batch_21_1',
        default=False
    )
    library_uni_batch_21_2 = fields.Boolean(
        string='Batch 21.2',
        config_parameter='library.uni_batch_21_2',
        default=False
    )
    library_uni_batch_22_1 = fields.Boolean(
        string='Batch 22.1',
        config_parameter='library.uni_batch_22_1',
        default=False
    )
    library_uni_batch_22_2 = fields.Boolean(
        string='Batch 22.2',
        config_parameter='library.uni_batch_22_2',
        default=False
    )
    library_uni_batch_23_1 = fields.Boolean(
        string='Batch 23.1',
        config_parameter='library.uni_batch_23_1',
        default=True
    )
    library_uni_batch_23_2 = fields.Boolean(
        string='Batch 23.2',
        config_parameter='library.uni_batch_23_2',
        default=True
    )
    library_uni_batch_24_1 = fields.Boolean(
        string='Batch 24.1',
        config_parameter='library.uni_batch_24_1',
        default=True
    )
    library_uni_batch_24_2 = fields.Boolean(
        string='Batch 24.2',
        config_parameter='library.uni_batch_24_2',
        default=True
    )
    library_uni_batch_25_1 = fields.Boolean(
        string='Batch 25.1',
        config_parameter='library.uni_batch_25_1',
        default=True
    )
    library_uni_batch_25_2 = fields.Boolean(
        string='Batch 25.2',
        config_parameter='library.uni_batch_25_2',
        default=True
    )
    library_uni_batch_26_1 = fields.Boolean(
        string='Batch 26.1',
        config_parameter='library.uni_batch_26_1',
        default=False
    )
    library_uni_batch_26_2 = fields.Boolean(
        string='Batch 26.2',
        config_parameter='library.uni_batch_26_2',
        default=False
    )
    library_uni_batches_summary = fields.Char(
        string='Active Batches Summary',
        config_parameter='library.uni_batches_summary',
        default='Batch 23.1, Batch 23.2, Batch 24.1, Batch 24.2, Batch 25.1, Batch 25.2',
        help='Summary of operational university batches / intakes.'
    )

    @api.onchange(
        'library_uni_batch_21_1', 'library_uni_batch_21_2',
        'library_uni_batch_22_1', 'library_uni_batch_22_2',
        'library_uni_batch_23_1', 'library_uni_batch_23_2',
        'library_uni_batch_24_1', 'library_uni_batch_24_2',
        'library_uni_batch_25_1', 'library_uni_batch_25_2',
        'library_uni_batch_26_1', 'library_uni_batch_26_2'
    )
    def _onchange_uni_batch_checkboxes(self):
        batches = []
        if self.library_uni_batch_21_1: batches.append('Batch 21.1')
        if self.library_uni_batch_21_2: batches.append('Batch 21.2')
        if self.library_uni_batch_22_1: batches.append('Batch 22.1')
        if self.library_uni_batch_22_2: batches.append('Batch 22.2')
        if self.library_uni_batch_23_1: batches.append('Batch 23.1')
        if self.library_uni_batch_23_2: batches.append('Batch 23.2')
        if self.library_uni_batch_24_1: batches.append('Batch 24.1')
        if self.library_uni_batch_24_2: batches.append('Batch 24.2')
        if self.library_uni_batch_25_1: batches.append('Batch 25.1')
        if self.library_uni_batch_25_2: batches.append('Batch 25.2')
        if self.library_uni_batch_26_1: batches.append('Batch 26.1')
        if self.library_uni_batch_26_2: batches.append('Batch 26.2')
        if batches:
            self.library_uni_batches_summary = ', '.join(batches)
        else:
            self.library_uni_batches_summary = 'None selected'

    # University Academic Years / Semesters (Square Checkboxes)
    library_uni_ay_foundation = fields.Boolean(
        string='Foundation / Pre-University',
        config_parameter='library.uni_ay_foundation',
        default=True
    )
    library_uni_ay_y1s1 = fields.Boolean(
        string='1st Year - Semester 1',
        config_parameter='library.uni_ay_y1s1',
        default=True
    )
    library_uni_ay_y1s2 = fields.Boolean(
        string='1st Year - Semester 2',
        config_parameter='library.uni_ay_y1s2',
        default=True
    )
    library_uni_ay_y2s1 = fields.Boolean(
        string='2nd Year - Semester 1',
        config_parameter='library.uni_ay_y2s1',
        default=True
    )
    library_uni_ay_y2s2 = fields.Boolean(
        string='2nd Year - Semester 2',
        config_parameter='library.uni_ay_y2s2',
        default=True
    )
    library_uni_ay_y3s1 = fields.Boolean(
        string='3rd Year - Semester 1',
        config_parameter='library.uni_ay_y3s1',
        default=True
    )
    library_uni_ay_y3s2 = fields.Boolean(
        string='3rd Year - Semester 2',
        config_parameter='library.uni_ay_y3s2',
        default=True
    )
    library_uni_ay_y4s1 = fields.Boolean(
        string='4th Year - Semester 1',
        config_parameter='library.uni_ay_y4s1',
        default=True
    )
    library_uni_ay_y4s2 = fields.Boolean(
        string='4th Year - Semester 2',
        config_parameter='library.uni_ay_y4s2',
        default=True
    )
    library_uni_ay_msc1 = fields.Boolean(
        string='Postgraduate / Masters (Year 1)',
        config_parameter='library.uni_ay_msc1',
        default=True
    )
    library_uni_ay_msc2 = fields.Boolean(
        string='Postgraduate / Masters (Year 2)',
        config_parameter='library.uni_ay_msc2',
        default=True
    )
    library_uni_ay_phd = fields.Boolean(
        string='PhD / Doctoral Researcher',
        config_parameter='library.uni_ay_phd',
        default=True
    )
    library_uni_academic_years_summary = fields.Char(
        string='Active Academic Years Summary',
        config_parameter='library.uni_academic_years_summary',
        default='Foundation, Year 1 (S1/S2), Year 2 (S1/S2), Year 3 (S1/S2), Year 4 (S1/S2), Masters, PhD',
        help='Summary of operational academic years and semesters configured for the university.'
    )

    @api.onchange(
        'library_uni_ay_foundation',
        'library_uni_ay_y1s1', 'library_uni_ay_y1s2',
        'library_uni_ay_y2s1', 'library_uni_ay_y2s2',
        'library_uni_ay_y3s1', 'library_uni_ay_y3s2',
        'library_uni_ay_y4s1', 'library_uni_ay_y4s2',
        'library_uni_ay_msc1', 'library_uni_ay_msc2',
        'library_uni_ay_phd'
    )
    def _onchange_uni_academic_year_checkboxes(self):
        ays = []
        if self.library_uni_ay_foundation: ays.append('Foundation')
        if self.library_uni_ay_y1s1: ays.append('Y1S1')
        if self.library_uni_ay_y1s2: ays.append('Y1S2')
        if self.library_uni_ay_y2s1: ays.append('Y2S1')
        if self.library_uni_ay_y2s2: ays.append('Y2S2')
        if self.library_uni_ay_y3s1: ays.append('Y3S1')
        if self.library_uni_ay_y3s2: ays.append('Y3S2')
        if self.library_uni_ay_y4s1: ays.append('Y4S1')
        if self.library_uni_ay_y4s2: ays.append('Y4S2')
        if self.library_uni_ay_msc1: ays.append('MSc Y1')
        if self.library_uni_ay_msc2: ays.append('MSc Y2')
        if self.library_uni_ay_phd: ays.append('PhD')
        self.library_uni_academic_years_summary = ', '.join(ays) if ays else 'None selected'

    # Degree Programs Active Selection for Selected Campus
    library_uni_degree_program_ids = fields.Many2many(
        'library.degree.program',
        string='Active Degree Programs for Campus',
        relation='library_config_degree_program_rel',
        column1='config_id',
        column2='degree_id',
        help='Degree programs active for the selected campus / university.'
    )
    library_uni_degree_programs_summary = fields.Char(
        string='Active Degree Programs Summary',
        compute='_compute_uni_degree_programs_summary',
        help='Summary of degree programs active for the campus.'
    )

    @api.depends('library_uni_degree_program_ids', 'library_default_university_id')
    def _compute_uni_degree_programs_summary(self):
        for rec in self:
            count = len(rec.library_uni_degree_program_ids)
            if count > 0:
                names = rec.library_uni_degree_program_ids.mapped('name')[:3]
                more = f" (+{count - 3} more)" if count > 3 else ""
                rec.library_uni_degree_programs_summary = f"{count} Active Programs: {', '.join(names)}{more}"
            elif rec.library_default_university_id:
                all_uni_progs = self.env['library.degree.program'].search([('university_id', '=', rec.library_default_university_id.id)])
                rec.library_uni_degree_programs_summary = f"All {len(all_uni_progs)} Programs Enabled for {rec.library_default_university_id.name}"
            else:
                rec.library_uni_degree_programs_summary = "Select a University to configure degree programs"

    @api.onchange('library_default_university_id')
    def _onchange_library_default_university_id(self):
        if self.library_default_university_id:
            uni = self.library_default_university_id
            if uni.allowed_degree_program_ids:
                self.library_uni_degree_program_ids = uni.allowed_degree_program_ids
            else:
                all_deg = self.env['library.degree.program'].search([('university_id', '=', uni.id)])
                self.library_uni_degree_program_ids = all_deg
        else:
            self.library_uni_degree_program_ids = False

    @api.onchange('library_uni_fac_computing', 'library_uni_fac_business', 'library_uni_fac_engineering',
                  'library_uni_fac_science', 'library_uni_fac_medicine', 'library_uni_fac_law',
                  'library_uni_fac_humanities', 'library_uni_fac_graduate')
    def _onchange_uni_faculty_checkboxes(self):
        facs = []
        if self.library_uni_fac_computing: facs.append('Computing & IT')
        if self.library_uni_fac_business: facs.append('Business')
        if self.library_uni_fac_engineering: facs.append('Engineering')
        if self.library_uni_fac_science: facs.append('Science')
        if self.library_uni_fac_medicine: facs.append('Medicine')
        if self.library_uni_fac_law: facs.append('Law')
        if self.library_uni_fac_humanities: facs.append('Humanities')
        if self.library_uni_fac_graduate: facs.append('Graduate Studies')
        if facs:
            self.library_uni_faculties_summary = ', '.join(facs)

    # University Library Units Access Rules
    library_uni_enforce_dept_access = fields.Boolean(
        string='Enforce Faculty & Departmental Library Access',
        config_parameter='library.uni_enforce_dept_access',
        default=True,
        help='When enabled, materials located in Departmental Units or Faculty Branches are restricted to members belonging to those respective departments.'
    )
    library_uni_research_staff_only = fields.Boolean(
        string='Restrict Research Archives to Lecturers and Researchers',
        config_parameter='library.uni_research_staff_only',
        default=False,
        help='When enabled, materials in Research Archives can only be borrowed by Teachers, Lecturers, and Researchers.'
    )

    # -------------------------------------------------------------
    # Public & National Library Divisions (Square Checkboxes)
    # -------------------------------------------------------------
    library_pub_div_lending = fields.Boolean(
        string='General Lending Division',
        config_parameter='library.pub_div_lending',
        default=True,
        help='General Lending Division for member book borrowing and circulation.'
    )
    library_pub_div_reference = fields.Boolean(
        string='Reference & Research Division',
        config_parameter='library.pub_div_reference',
        default=True,
        help='Reference collections, dictionaries, encyclopedias, and study halls.'
    )
    library_pub_div_children = fields.Boolean(
        string='Children & Young Adults Section',
        config_parameter='library.pub_div_children',
        default=True,
        help='Books, activity corners, and reading programs for children and teens.'
    )
    library_pub_div_periodicals = fields.Boolean(
        string='Periodicals, Magazines & Newspapers',
        config_parameter='library.pub_div_periodicals',
        default=True,
        help='Daily newspapers, international magazines, periodicals, and gazettes.'
    )
    library_pub_div_archives = fields.Boolean(
        string='National Archives & Rare Manuscripts',
        config_parameter='library.pub_div_archives',
        default=True,
        help='Historical manuscripts, legal deposits, rare books, and preservation archives.'
    )
    library_pub_div_digital = fields.Boolean(
        string='Digital E-Learning & Cyber Library',
        config_parameter='library.pub_div_digital',
        default=True,
        help='Digital library workstations, e-journals, computers, and online databases.'
    )
    library_pub_div_special = fields.Boolean(
        string='Braille & Special Needs Services',
        config_parameter='library.pub_div_special',
        default=True,
        help='Braille collections, audiobooks, and accessibility services for special needs members.'
    )
    library_pub_div_mobile = fields.Boolean(
        string='Mobile Library Services & Bookmobiles',
        config_parameter='library.pub_div_mobile',
        default=False,
        help='Community mobile lending libraries, bookmobiles, and outreach services.'
    )
    library_pub_divisions_summary = fields.Char(
        string='Active Divisions Summary',
        config_parameter='library.pub_divisions_summary',
        default='General Lending, Reference, Children, Periodicals, Digital, Archives',
        help='Summary of operational divisions configured for the public/national library.'
    )

    @api.onchange('library_pub_div_lending', 'library_pub_div_reference', 'library_pub_div_children',
                  'library_pub_div_periodicals', 'library_pub_div_archives', 'library_pub_div_digital',
                  'library_pub_div_special', 'library_pub_div_mobile')
    def _onchange_pub_division_checkboxes(self):
        divs = []
        if self.library_pub_div_lending: divs.append('General Lending')
        if self.library_pub_div_reference: divs.append('Reference')
        if self.library_pub_div_children: divs.append('Children & Teens')
        if self.library_pub_div_periodicals: divs.append('Periodicals')
        if self.library_pub_div_archives: divs.append('Archives & Rare Books')
        if self.library_pub_div_digital: divs.append('Digital / Cyber')
        if self.library_pub_div_special: divs.append('Braille & Special Needs')
        if self.library_pub_div_mobile: divs.append('Mobile Library')
        if divs:
            self.library_pub_divisions_summary = ', '.join(divs)

    # Configuration section
    library_calculate_return_date = fields.Boolean(
        string='Calculate return date',
        config_parameter='library.calculate_return_date',
        default=True,
        help='Calculate expected return date from issued date.'
    )
    library_return_days = fields.Integer(
        string='Return in (Days)',
        config_parameter='library.return_days',
        default=10,
        help='Number of days allowed before returning the book.'
    )
    library_daily_due = fields.Float(
        string='Daily Due',
        config_parameter='library.daily_due',
        default=10.00,
        help='Due amount added each day after issued book expired.'
    )

    def _default_due_journal(self):
        journal = self.env['account.journal'].search([('type', '=', 'sale')], limit=1)
        if not journal:
            journal = self.env['account.journal'].search([('type', 'in', ('sale', 'general'))], limit=1)
        return journal

    def _default_membership_journal(self):
        journal = self.env['account.journal'].search([('type', '=', 'sale')], limit=1)
        if not journal:
            journal = self.env['account.journal'].search([('type', 'in', ('sale', 'general'))], limit=1)
        return journal

    # Journal Configuration
    library_due_journal_id = fields.Many2one(
        'account.journal',
        string='Due Journal',
        domain="[('type', 'in', ('sale', 'general'))]",
        help='Journal for register due amount invoicing.'
    )
    library_membership_journal_id = fields.Many2one(
        'account.journal',
        string='Membership Journal',
        domain="[('type', 'in', ('sale', 'general'))]",
        help='Journal for invoicing membership renewal.'
    )

    # Member Id Generation
    library_member_prefix = fields.Char(
        string='Member Id Prefix',
        config_parameter='library.member_prefix',
        default='MEB',
        help='Prefix for generating member id.'
    )
    library_member_suffix = fields.Char(
        string='Member Id Suffix',
        config_parameter='library.member_suffix',
        default='2019',
        help='Suffix for generating member id.'
    )

    @api.model
    def default_get(self, fields_list):
        res = super(ResConfigSettings, self).default_get(fields_list)
        
        # Ensure standard company required fields have safe values
        company = self.env.company
        if company:
            if 'currency_id' in fields_list and not res.get('currency_id'):
                res['currency_id'] = company.currency_id.id if company.currency_id else False
            if 'fiscalyear_last_day' in fields_list and not res.get('fiscalyear_last_day'):
                res['fiscalyear_last_day'] = company.fiscalyear_last_day or 31
            if 'fiscalyear_last_month' in fields_list and not res.get('fiscalyear_last_month'):
                res['fiscalyear_last_month'] = company.fiscalyear_last_month or '12'
            if 'account_price_include' in fields_list and not res.get('account_price_include'):
                res['account_price_include'] = company.account_price_include or 'tax_excluded'

        # Ensure University and School defaults
        if 'library_default_university_id' in fields_list and not res.get('library_default_university_id'):
            uni_param = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            if uni_param and uni_param.isdigit():
                uni = self.env['library.school'].browse(int(uni_param))
                if uni.exists():
                    res['library_default_university_id'] = uni.id
            if not res.get('library_default_university_id'):
                fallback = self.env['library.school'].search([('institution_type', 'in', ('university', 'institute'))], limit=1)
                if fallback:
                    res['library_default_university_id'] = fallback.id

        if 'library_default_school_id' in fields_list and not res.get('library_default_school_id'):
            sch_param = self.env['ir.config_parameter'].sudo().get_param('library.default_school_id')
            if sch_param and sch_param.isdigit():
                sch = self.env['library.school'].browse(int(sch_param))
                if sch.exists():
                    res['library_default_school_id'] = sch.id
            if not res.get('library_default_school_id'):
                fallback_sch = self.env['library.school'].search([('institution_type', 'in', ('school', 'private_school'))], limit=1)
                if fallback_sch:
                    res['library_default_school_id'] = fallback_sch.id

        return res

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        get_param = self.env['ir.config_parameter'].sudo().get_param

        # Default School
        sch_param = get_param('library.default_school_id', default=False)
        if sch_param and sch_param.isdigit():
            sch_id = int(sch_param)
            if self.env['library.school'].browse(sch_id).exists():
                res['library_default_school_id'] = sch_id
            else:
                fallback_sch = self.env['library.school'].search([('institution_type', 'in', ('school', 'private_school'))], limit=1)
                res['library_default_school_id'] = fallback_sch.id if fallback_sch else False
        else:
            fallback_sch = self.env['library.school'].search([('institution_type', 'in', ('school', 'private_school'))], limit=1)
            res['library_default_school_id'] = fallback_sch.id if fallback_sch else False

        # Default University
        uni_param = get_param('library.default_university_id', default=False)
        if uni_param and uni_param.isdigit():
            uni_id = int(uni_param)
            uni = self.env['library.school'].browse(uni_id)
            if uni.exists():
                res['library_default_university_id'] = uni_id
                if uni.allowed_degree_program_ids:
                    res['library_uni_degree_program_ids'] = [(6, 0, uni.allowed_degree_program_ids.ids)]
                else:
                    all_deg = self.env['library.degree.program'].search([('university_id', '=', uni.id)])
                    res['library_uni_degree_program_ids'] = [(6, 0, all_deg.ids)]
            else:
                fallback_uni = self.env['library.school'].search([('institution_type', 'in', ('university', 'institute'))], limit=1)
                res['library_default_university_id'] = fallback_uni.id if fallback_uni else False
                if fallback_uni:
                    deg_ids = fallback_uni.allowed_degree_program_ids.ids or self.env['library.degree.program'].search([('university_id', '=', fallback_uni.id)]).ids
                    res['library_uni_degree_program_ids'] = [(6, 0, deg_ids)]
        else:
            fallback_uni = self.env['library.school'].search([('institution_type', 'in', ('university', 'institute'))], limit=1)
            res['library_default_university_id'] = fallback_uni.id if fallback_uni else False
            if fallback_uni:
                deg_ids = fallback_uni.allowed_degree_program_ids.ids or self.env['library.degree.program'].search([('university_id', '=', fallback_uni.id)]).ids
                res['library_uni_degree_program_ids'] = [(6, 0, deg_ids)]

        # Default Public Library
        pub_param = get_param('library.default_public_library_id', default=False)
        if pub_param and pub_param.isdigit():
            pub_id = int(pub_param)
            if self.env['library.school'].browse(pub_id).exists():
                res['library_default_public_library_id'] = pub_id
            else:
                fallback_pub = self.env['library.school'].search([('institution_type', '=', 'public_library')], limit=1)
                res['library_default_public_library_id'] = fallback_pub.id if fallback_pub else False
        else:
            fallback_pub = self.env['library.school'].search([('institution_type', '=', 'public_library')], limit=1)
            res['library_default_public_library_id'] = fallback_pub.id if fallback_pub else False

        # Default Department / Division
        dept_param = get_param('library.default_department_id', default=False)
        if dept_param and dept_param.isdigit():
            dept_id = int(dept_param)
            res['library_default_department_id'] = dept_id if self.env['library.department'].browse(dept_id).exists() else False
        else:
            res['library_default_department_id'] = False

        # Journals
        due_param = get_param('library.due_journal_id', default=False)
        if due_param and due_param.isdigit():
            due_id = int(due_param)
            res['library_due_journal_id'] = due_id if self.env['account.journal'].browse(due_id).exists() else False
        else:
            def_due = self._default_due_journal()
            res['library_due_journal_id'] = def_due.id if def_due else False

        mem_param = get_param('library.membership_journal_id', default=False)
        if mem_param and mem_param.isdigit():
            mem_id = int(mem_param)
            res['library_membership_journal_id'] = mem_id if self.env['account.journal'].browse(mem_id).exists() else False
        else:
            def_mem = self._default_membership_journal()
            res['library_membership_journal_id'] = def_mem.id if def_mem else False

        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        set_param = self.env['ir.config_parameter'].sudo().set_param
        
        itype = self.library_institution_type or 'school'
        set_param('library.institution_type', itype)

        # School Settings
        if self.library_default_school_id:
            set_param('library.default_school_id', str(self.library_default_school_id.id))
            if itype == 'school':
                set_param('library.school_name', self.library_default_school_id.name)
        
        # University Settings
        if self.library_default_university_id:
            set_param('library.default_university_id', str(self.library_default_university_id.id))
            if itype == 'university':
                set_param('library.school_name', self.library_default_university_id.name)
            try:
                deg_ids = self.library_uni_degree_program_ids.ids if self.library_uni_degree_program_ids else []
                self.library_default_university_id.sudo().write({
                    'allowed_degree_program_ids': [(6, 0, deg_ids)]
                })
            except Exception:
                pass

        # Public Library Settings
        if self.library_default_public_library_id:
            set_param('library.default_public_library_id', str(self.library_default_public_library_id.id))
            if itype == 'public':
                set_param('library.school_name', self.library_default_public_library_id.name)

        if self.library_default_department_id:
            set_param('library.default_department_id', str(self.library_default_department_id.id))
        
        if self.library_due_journal_id:
            set_param('library.due_journal_id', str(self.library_due_journal_id.id))
        if self.library_membership_journal_id:
            set_param('library.membership_journal_id', str(self.library_membership_journal_id.id))

        self._apply_institution_menu_visibility(itype)
        self._apply_institution_security_groups(itype)

    @api.model
    def _apply_institution_security_groups(self, itype=None):
        """Dynamically assign/revoke School Mode vs University Mode Security Groups for internal library users."""
        if not itype:
            itype = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', default='school')

        group_school = self.env.ref('library.group_library_school_mode', raise_if_not_found=False)
        group_uni = self.env.ref('library.group_library_university_mode', raise_if_not_found=False)

        if not group_school or not group_uni:
            return

        # Target internal users (Librarians, Officers, Managers, Administrators)
        internal_users = self.env['res.users'].sudo().search([('share', '=', False)])

        if itype == 'university':
            # Assign University Mode, Revoke School Mode
            group_uni.sudo().write({'user_ids': [(4, u.id) for u in internal_users]})
            group_school.sudo().write({'user_ids': [(3, u.id) for u in internal_users]})
        else:
            # Default to School Mode: Assign School Mode, Revoke University Mode
            group_school.sudo().write({'user_ids': [(4, u.id) for u in internal_users]})
            group_uni.sudo().write({'user_ids': [(3, u.id) for u in internal_users]})

        # Clear cache so menus and access rules update immediately
        try:
            self.env.registry.clear_cache()
        except Exception:
            pass

    @api.model
    def _apply_institution_menu_visibility(self, itype=None):
        if not itype:
            itype = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', default='school')

        school_menu_xmlids = [
            'library.menu_junior_library_root',
            'library.menu_senior_library_root',
            'library.menu_elibrary_root',
            'library.menu_library_config_schools',
            'library.menu_library_config_departments',
            'library.menu_library_config_all_students',
            'library.menu_library_config_educators',
        ]

        uni_menu_xmlids = [
            'library.menu_uni_central_library_root',
            'library.menu_uni_faculty_library_root',
            'library.menu_uni_research_library_root',
            'library.menu_library_config_universities',
            'library.menu_library_config_faculties',
            'library.menu_library_config_degree_programs',
            'library.menu_library_config_undergrads',
            'library.menu_library_config_professors',
        ]

        if itype == 'university':
            for xmlid in uni_menu_xmlids:
                try:
                    menu = self.env.ref(xmlid, raise_if_not_found=False)
                    if menu:
                        menu.sudo().write({'active': True})
                except Exception:
                    pass
            for xmlid in school_menu_xmlids:
                try:
                    menu = self.env.ref(xmlid, raise_if_not_found=False)
                    if menu:
                        menu.sudo().write({'active': False})
                except Exception:
                    pass
        else:
            for xmlid in school_menu_xmlids:
                try:
                    menu = self.env.ref(xmlid, raise_if_not_found=False)
                    if menu:
                        menu.sudo().write({'active': True})
                except Exception:
                    pass
            for xmlid in uni_menu_xmlids:
                try:
                    menu = self.env.ref(xmlid, raise_if_not_found=False)
                    if menu:
                        menu.sudo().write({'active': False})
                except Exception:
                    pass





