# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from datetime import date, datetime

class LibraryDashboard(models.TransientModel):
    _name = 'library.dashboard'
    _description = 'Library Executive Summary Dashboard'

    name = fields.Char(string='Dashboard Title', default='Library Executive Overview')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    today_date = fields.Date(string='Current Date', default=fields.Date.context_today)

    # ==========================================
    # INSTITUTION AWARENESS (School / University / Public)
    # ==========================================
    institution_type = fields.Selection([
        ('school', 'School Library'),
        ('university', 'University Library'),
        ('public', 'Public Library'),
    ], string='Operating Institution Type', compute='_compute_institution_info')
    institution_name = fields.Char(string='Institution Name', compute='_compute_institution_info')
    institution_logo = fields.Image(string='Institution Logo', compute='_compute_institution_info')

    def _compute_institution_info(self):
        ICP = self.env['ir.config_parameter'].sudo()
        default_sch_id = ICP.get_param('library.default_school_id')
        for rec in self:
            rec.institution_type = 'school'
            sch = False
            if default_sch_id and default_sch_id.isdigit():
                sch = self.env['library.school'].browse(int(default_sch_id))
                if not sch.exists():
                    sch = False
            if not sch:
                sch = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1) or self.env['library.school'].search([], limit=1)
            comp = self.env.company
            rec.institution_name = sch.name if sch else (ICP.get_param('library.school_name') or "ILMA International Girls' School")
            rec.institution_logo = sch.image if (sch and sch.image) else (comp.logo if comp else False)

    def action_open_change_logo_wizard(self):
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        default_sch_id = ICP.get_param('library.default_school_id')
        sch = False
        if default_sch_id and default_sch_id.isdigit():
            sch = self.env['library.school'].browse(int(default_sch_id))
            if not sch.exists():
                sch = False
        if not sch:
            sch = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1) or self.env['library.school'].search([], limit=1)

        comp = self.env.company
        name = sch.name if sch else (ICP.get_param('library.school_name') or (comp.name if comp else "ILMA International Girls' School"))
        logo = sch.image if (sch and sch.image) else (comp.logo if comp else False)

        wizard = self.env['library.logo.wizard'].create({
            'school_id': sch.id if sch else False,
            'institution_name': name,
            'institution_logo': logo,
            'update_company_logo': True,
        })
        return {
            'name': _('Upload / Change Institution Logo'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.logo.wizard',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }

    # ==========================================
    # GLOBAL KPI STATS
    # ==========================================
    total_all_titles = fields.Integer(string='Total Titles (All Libraries)', compute='_compute_dashboard_metrics')
    total_all_copies = fields.Integer(string='Total Copies (All Libraries)', compute='_compute_dashboard_metrics')
    total_physical_titles = fields.Integer(string='Physical Book Titles', compute='_compute_dashboard_metrics')
    total_physical_copies = fields.Integer(string='Total Book Copies', compute='_compute_dashboard_metrics')
    available_physical_copies = fields.Integer(string='Available on Shelves', compute='_compute_dashboard_metrics')
    borrowed_physical_copies = fields.Integer(string='Copies Currently Issued', compute='_compute_dashboard_metrics')
    
    total_digital_resources = fields.Integer(string='E-Library Digital Catalog', compute='_compute_dashboard_metrics')
    total_members_count = fields.Integer(string='Total Registered Members', compute='_compute_dashboard_metrics')
    total_students_count = fields.Integer(string='Total Students / Undergrads', compute='_compute_dashboard_metrics')
    total_educators_count = fields.Integer(string='Teachers & Lecturers', compute='_compute_dashboard_metrics')
    
    active_loans_count = fields.Integer(string='Active Circulations', compute='_compute_dashboard_metrics')
    overdue_loans_count = fields.Integer(string='Overdue Books', compute='_compute_dashboard_metrics')
    returned_today_count = fields.Integer(string='Returned Today', compute='_compute_dashboard_metrics')
    issued_today_count = fields.Integer(string='Issued Today', compute='_compute_dashboard_metrics')
    
    total_unpaid_fines = fields.Monetary(string='Outstanding Late Fees & Fines', currency_field='currency_id', compute='_compute_dashboard_metrics')
    total_unpaid_late_fees = fields.Monetary(string='Outstanding Late Fees', currency_field='currency_id', compute='_compute_dashboard_metrics')
    total_unpaid_penalties = fields.Monetary(string='Outstanding Penalties', currency_field='currency_id', compute='_compute_dashboard_metrics')
    total_paid_fines = fields.Monetary(string='Settled Fines Collected', currency_field='currency_id', compute='_compute_dashboard_metrics')
    total_waived_fines = fields.Monetary(string='Waived Fines', currency_field='currency_id', compute='_compute_dashboard_metrics')

    # ==========================================
    # JUNIOR LIBRARY METRICS (School)
    # ==========================================
    junior_titles_count = fields.Integer(string='Junior Book Titles', compute='_compute_dashboard_metrics')
    junior_copies_count = fields.Integer(string='Junior Total Copies', compute='_compute_dashboard_metrics')
    junior_students_count = fields.Integer(string='Junior Library Students', compute='_compute_dashboard_metrics')
    junior_active_loans = fields.Integer(string='Junior Active Loans', compute='_compute_dashboard_metrics')
    junior_overdue_loans = fields.Integer(string='Junior Overdue Loans', compute='_compute_dashboard_metrics')
    junior_unpaid_fines = fields.Monetary(string='Junior Unpaid Fines', currency_field='currency_id', compute='_compute_dashboard_metrics')

    # ==========================================
    # SENIOR LIBRARY METRICS (School)
    # ==========================================
    senior_titles_count = fields.Integer(string='Senior Book Titles', compute='_compute_dashboard_metrics')
    senior_copies_count = fields.Integer(string='Senior Total Copies', compute='_compute_dashboard_metrics')
    senior_students_count = fields.Integer(string='Senior Students (Grades 6-13)', compute='_compute_dashboard_metrics')
    senior_active_loans = fields.Integer(string='Senior Active Loans', compute='_compute_dashboard_metrics')
    senior_overdue_loans = fields.Integer(string='Senior Overdue Loans', compute='_compute_dashboard_metrics')
    senior_unpaid_fines = fields.Monetary(string='Senior Unpaid Fines', currency_field='currency_id', compute='_compute_dashboard_metrics')

    # ==========================================
    # 6 SCHOOL SECTION METRICS
    # ==========================================
    eyfs_members_count = fields.Integer(string='Early Years Students', compute='_compute_dashboard_metrics')
    lower_primary_members_count = fields.Integer(string='Lower Primary Students', compute='_compute_dashboard_metrics')
    upper_primary_members_count = fields.Integer(string='Upper Primary Students', compute='_compute_dashboard_metrics')
    middle_school_members_count = fields.Integer(string='Middle School Students', compute='_compute_dashboard_metrics')
    upper_sec_members_count = fields.Integer(string='Upper Secondary Students', compute='_compute_dashboard_metrics')
    senior_sec_members_count = fields.Integer(string='Senior Secondary Students', compute='_compute_dashboard_metrics')

    eyfs_loans_count = fields.Integer(string='Early Years Loans', compute='_compute_dashboard_metrics')
    lower_primary_loans_count = fields.Integer(string='Lower Primary Loans', compute='_compute_dashboard_metrics')
    upper_primary_loans_count = fields.Integer(string='Upper Primary Loans', compute='_compute_dashboard_metrics')
    middle_school_loans_count = fields.Integer(string='Middle School Loans', compute='_compute_dashboard_metrics')
    upper_sec_loans_count = fields.Integer(string='Upper Secondary Loans', compute='_compute_dashboard_metrics')
    senior_sec_loans_count = fields.Integer(string='Senior Secondary Loans', compute='_compute_dashboard_metrics')

    # ==========================================
    # UNIVERSITY SPECIFIC METRICS
    # ==========================================
    uni_undergrads_count = fields.Integer(string='Undergraduate Students', compute='_compute_dashboard_metrics')
    uni_lecturers_count = fields.Integer(string='Lecturers & Professors', compute='_compute_dashboard_metrics')
    uni_deg_prog_count = fields.Integer(string='Active Degree Programs', compute='_compute_dashboard_metrics')
    uni_faculties_count = fields.Integer(string='Academic Faculties', compute='_compute_dashboard_metrics')

    # Faculty breakdown metrics (Students & Active Loans)
    fac_computing_students = fields.Integer(string='Computing Students', compute='_compute_dashboard_metrics')
    fac_computing_loans = fields.Integer(string='Computing Loans', compute='_compute_dashboard_metrics')
    fac_business_students = fields.Integer(string='Business Students', compute='_compute_dashboard_metrics')
    fac_business_loans = fields.Integer(string='Business Loans', compute='_compute_dashboard_metrics')
    fac_engineering_students = fields.Integer(string='Engineering Students', compute='_compute_dashboard_metrics')
    fac_engineering_loans = fields.Integer(string='Engineering Loans', compute='_compute_dashboard_metrics')
    fac_science_students = fields.Integer(string='Applied Science Students', compute='_compute_dashboard_metrics')
    fac_science_loans = fields.Integer(string='Applied Science Loans', compute='_compute_dashboard_metrics')
    fac_medicine_students = fields.Integer(string='Medicine Students', compute='_compute_dashboard_metrics')
    fac_medicine_loans = fields.Integer(string='Medicine Loans', compute='_compute_dashboard_metrics')
    fac_humanities_students = fields.Integer(string='Humanities / Law Students', compute='_compute_dashboard_metrics')
    fac_humanities_loans = fields.Integer(string='Humanities / Law Loans', compute='_compute_dashboard_metrics')

    # University Library Units
    uni_central_titles = fields.Integer(string='Central Library Titles', compute='_compute_dashboard_metrics')
    uni_central_copies = fields.Integer(string='Central Library Copies', compute='_compute_dashboard_metrics')
    uni_central_loans = fields.Integer(string='Central Library Loans', compute='_compute_dashboard_metrics')
    uni_central_overdue = fields.Integer(string='Central Library Overdue', compute='_compute_dashboard_metrics')

    uni_faculty_titles = fields.Integer(string='Faculty Branch Titles', compute='_compute_dashboard_metrics')
    uni_faculty_copies = fields.Integer(string='Faculty Branch Copies', compute='_compute_dashboard_metrics')
    uni_faculty_loans = fields.Integer(string='Faculty Branch Loans', compute='_compute_dashboard_metrics')
    uni_faculty_overdue = fields.Integer(string='Faculty Branch Overdue', compute='_compute_dashboard_metrics')

    uni_research_titles = fields.Integer(string='Research Archives Titles', compute='_compute_dashboard_metrics')
    uni_research_copies = fields.Integer(string='Research Archives Copies', compute='_compute_dashboard_metrics')
    uni_research_loans = fields.Integer(string='Research Archives Loans', compute='_compute_dashboard_metrics')
    uni_research_overdue = fields.Integer(string='Research Archives Overdue', compute='_compute_dashboard_metrics')

    # University Batches Breakdown
    uni_batch_23_count = fields.Integer(string='Batch 23.x Students', compute='_compute_dashboard_metrics')
    uni_batch_24_count = fields.Integer(string='Batch 24.x Students', compute='_compute_dashboard_metrics')
    uni_batch_25_count = fields.Integer(string='Batch 25.x Students', compute='_compute_dashboard_metrics')
    uni_batch_26_count = fields.Integer(string='Batch 26.x Students', compute='_compute_dashboard_metrics')

    # ==========================================
    # E-LIBRARY METRICS (Digital Resources)
    # ==========================================
    ebooks_count = fields.Integer(string='E-Books', compute='_compute_dashboard_metrics')
    audiobooks_count = fields.Integer(string='Audio Books & Media', compute='_compute_dashboard_metrics')
    journals_count = fields.Integer(string='E-Journals & Magazines', compute='_compute_dashboard_metrics')
    maps_count = fields.Integer(string='Digital Maps & Assets', compute='_compute_dashboard_metrics')
    elibrary_copies_count = fields.Integer(string='E-Library Total Copies', compute='_compute_dashboard_metrics')
    elibrary_students_count = fields.Integer(string='E-Library Enrolled Students', compute='_compute_dashboard_metrics')
    elibrary_active_access = fields.Integer(string='Active Digital Access', compute='_compute_dashboard_metrics')
    elibrary_overdue_loans = fields.Integer(string='E-Library Overdue Materials', compute='_compute_dashboard_metrics')
    elibrary_unpaid_fines = fields.Monetary(string='E-Library Unpaid Late Fees', currency_field='currency_id', compute='_compute_dashboard_metrics')

    # Total Overall Collection Counter (Physical + Digital)
    total_all_collection_count = fields.Integer(string='Total Collection', compute='_compute_dashboard_metrics')

    def _compute_dashboard_metrics(self):
        Book = self.env['library.book']
        Member = self.env['library.member']
        Borrow = self.env['library.borrow']
        today = fields.Date.context_today(self)

        # Trigger on-demand sync of overdue loans and unpaid fines
        try:
            Borrow._cron_update_overdue_and_fines()
        except Exception:
            pass

        # Trigger on-demand sync of school students and teachers into library members
        try:
            Member._auto_sync_school_members()
        except Exception:
            pass

        # Trigger auto-merge for any duplicate books to combine copies
        try:
            Book._auto_merge_duplicate_books()
        except Exception:
            pass

        # Ensure legacy zero-stock books with no borrow history default to 1 copy
        try:
            zero_books = Book.search([('total_qty', '<=', 0)])
            for zb in zero_books:
                if not zb.borrow_ids:
                    zb.sudo().write({'total_qty': 1})
                    zb.sudo()._compute_quantities()
                    zb.sudo()._compute_state()
        except Exception:
            pass

        def _effective_unit(b):
            return (b.library_type_id.code if b.library_type_id and b.library_type_id.code else b.library_unit) or 'junior'

        def _item_code(b):
            return (b.material_type_id.code if b.material_type_id and b.material_type_id.code else b.item_type) or 'ebook'

        ebooks_codes = {'ebook', 'text_book', 'book', 'reference_book', 'novel', 'fiction'}
        audiobooks_codes = {'audiobook', 'audio_book', 'audio', 'video', 'educational_video', 'cd', 'dvd'}
        journals_codes = {'ejournal', 'emagazine', 'enewspaper', 'journal', 'magazine', 'newspaper', 'gazette'}
        maps_codes = {
            'digital_map', 'digital_past_paper', 'past_paper', 'past_paper_marking',
            'online_database', 'digital_teacher_guide', 'digital_marking_scheme',
            'digital_lesson_plan', 'teacher_guide', 'marking_scheme', 'lesson_plan',
            'research_paper', 'interactive',
        }

        for rec in self:
            all_books = Book.search([])
            dig_books = all_books.filtered(lambda b: b.collection_type == 'electronic' or _effective_unit(b) == 'elibrary')
            phys_books = all_books - dig_books

            # All 3 Libraries Totals (Junior + Senior + E-Library)
            rec.total_all_titles = len(all_books)
            rec.total_all_copies = sum(max(0, int(b.total_qty or 0)) for b in all_books)

            # Physical Books
            rec.total_physical_titles = len(phys_books)
            rec.total_physical_copies = sum(phys_books.mapped('total_qty'))
            rec.available_physical_copies = sum(phys_books.mapped('available_qty'))
            rec.borrowed_physical_copies = max(0, rec.total_physical_copies - rec.available_physical_copies)

            # Junior Books
            jr_books = phys_books.filtered(lambda b: _effective_unit(b) in ['junior', 'both_school'])
            rec.junior_titles_count = len(jr_books)
            rec.junior_copies_count = sum(jr_books.mapped('total_qty'))

            # Senior Books
            sr_books = phys_books.filtered(lambda b: _effective_unit(b) in ['senior', 'both_school'])
            rec.senior_titles_count = len(sr_books)
            rec.senior_copies_count = sum(sr_books.mapped('total_qty'))

            # Digital Materials
            rec.total_digital_resources = len(dig_books)
            rec.elibrary_copies_count = sum(max(0, int(b.total_qty or 0)) for b in dig_books)
            ebooks = dig_books.filtered(lambda b: _item_code(b) in ebooks_codes)
            audiobooks = dig_books.filtered(lambda b: _item_code(b) in audiobooks_codes)
            journals = dig_books.filtered(lambda b: _item_code(b) in journals_codes)
            maps = dig_books.filtered(lambda b: _item_code(b) in maps_codes)
            other_dig = dig_books - (ebooks | audiobooks | journals | maps)

            rec.ebooks_count = len(ebooks) + len(other_dig)
            rec.audiobooks_count = len(audiobooks)
            rec.journals_count = len(journals)
            rec.maps_count = len(maps)

            # Members
            all_members = Member.search([])
            rec.total_members_count = len(all_members)
            students = all_members.filtered(lambda m: m.member_category == 'student')
            rec.total_students_count = len(students)
            rec.total_educators_count = len(all_members.filtered(lambda m: m.member_category in ['teacher', 'lecturer', 'staff']))
            
            # Junior vs Senior vs E-Library Students
            rec.junior_students_count = len(students)
            rec.senior_students_count = len(students.filtered(lambda m: m.library_tier == 'senior' or (m.department_id and m.department_id.code in ['middle', 'senior', 'post_senior', 'MID', 'USEC', 'SSEC', 'SEN'])))
            rec.elibrary_students_count = len(students)

            # Loans & Borrowings
            active_borrows = Borrow.search([
                ('actual_return_date', '=', False),
                ('state', 'in', ['draft', 'issued', 'expired'])
            ])
            rec.active_loans_count = len(active_borrows)
            
            overdue_borrows = Borrow.search([
                ('actual_return_date', '=', False),
                '|',
                ('state', '=', 'expired'),
                '&',
                ('return_due_date', '<', today),
                ('state', 'in', ['draft', 'issued'])
            ])
            rec.overdue_loans_count = len(overdue_borrows)
            rec.returned_today_count = len(Borrow.search([('actual_return_date', '=', today), ('state', '=', 'returned')]))
            rec.issued_today_count = len(Borrow.search([('borrow_date', '=', today)]))

            # Partitioning Active Loans Across School Library Units
            elib_borrows = active_borrows.filtered(lambda b: b.borrow_school_library_unit == 'elibrary' or (b.book_id and b.book_id.collection_type == 'electronic'))
            rem_active = active_borrows - elib_borrows
            
            jr_active_borrows = rem_active.filtered(lambda b: (b.borrow_school_library_unit == 'junior') or (not b.borrow_school_library_unit and ((b.member_department_id and b.member_department_id.code in ['pre_grade', 'lower_primary', 'upper_primary', 'EYFS', 'LPRIM', 'UPRIM', 'PRIM']) or (b.member_grade in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5']))))
            sr_active_borrows = rem_active - jr_active_borrows

            rec.junior_active_loans = len(jr_active_borrows)
            rec.senior_active_loans = len(sr_active_borrows)
            rec.elibrary_active_access = len(elib_borrows)

            # Partitioning Overdue Loans
            elib_overdue = overdue_borrows.filtered(lambda b: b.borrow_school_library_unit == 'elibrary' or (b.book_id and b.book_id.collection_type == 'electronic'))
            rem_overdue = overdue_borrows - elib_overdue
            
            jr_overdue_borrows = rem_overdue.filtered(lambda b: (b.borrow_school_library_unit == 'junior') or (not b.borrow_school_library_unit and ((b.member_department_id and b.member_department_id.code in ['pre_grade', 'lower_primary', 'upper_primary', 'EYFS', 'LPRIM', 'UPRIM', 'PRIM']) or (b.member_grade in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5']))))
            sr_overdue_borrows = rem_overdue - jr_overdue_borrows

            rec.junior_overdue_loans = len(jr_overdue_borrows)
            rec.senior_overdue_loans = len(sr_overdue_borrows)
            rec.elibrary_overdue_loans = len(elib_overdue)

            # Junior, Senior and E-Library Borrows for Fines
            jr_borrows = Borrow.search([
                '|', ('borrow_school_library_unit', '=', 'junior'),
                '|', ('member_department_id.code', 'in', ['pre_grade', 'lower_primary', 'upper_primary', 'EYFS', 'LPRIM', 'UPRIM', 'PRIM']),
                ('member_grade', 'in', ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5', 'Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'])
            ])
            rec.junior_unpaid_fines = sum(jr_borrows.filtered(lambda b: b.fine_state == 'unpaid').mapped('late_fee_amount'))

            sr_borrows = Borrow.search([
                '|', ('borrow_school_library_unit', '=', 'senior'),
                '|', ('member_department_id.code', 'in', ['middle', 'senior', 'post_senior', 'MID', 'USEC', 'SSEC', 'SEN']),
                ('member_grade', 'in', ['Grade 6', 'Grade 7', 'Grade 8', 'Grade 9', 'Grade 10', 'Grade 11', 'Grade 12', 'Grade 13', 'Year 6', 'Year 7', 'Year 8', 'Year 9', 'Year 10', 'Year 11', 'Year 12', 'Year 13'])
            ])
            rec.senior_unpaid_fines = sum(sr_borrows.filtered(lambda b: b.fine_state == 'unpaid').mapped('late_fee_amount'))

            elib_all_borrows = Borrow.search([
                '|', ('borrow_school_library_unit', '=', 'elibrary'),
                ('book_id.collection_type', '=', 'electronic'),
            ])
            rec.elibrary_unpaid_fines = sum(elib_all_borrows.filtered(lambda b: b.fine_state == 'unpaid').mapped('late_fee_amount'))

            # Total Overall Collection
            rec.total_all_collection_count = rec.total_physical_copies + rec.total_digital_resources

            # 6 School Sections: Members & Loans
            rec.eyfs_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['pre_grade', 'EYFS']) or (m.grade in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten'])))
            rec.lower_primary_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['lower_primary', 'LPRIM', 'PRIM']) or (m.grade in ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3'])))
            rec.upper_primary_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['upper_primary', 'UPRIM']) or (m.grade in ['Grade 4', 'Grade 5', 'Year 4', 'Year 5'])))
            rec.middle_school_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['middle', 'MID']) or (m.grade in ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8'])))
            rec.upper_sec_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['senior', 'USEC']) or (m.grade in ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11'])))
            rec.senior_sec_members_count = len(students.filtered(lambda m: (m.department_id and m.department_id.code in ['post_senior', 'SSEC', 'SEN']) or (m.grade in ['Grade 12', 'Grade 13', 'Year 12', 'Year 13'])))

            rec.eyfs_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['pre_grade', 'EYFS']) or (b.member_grade in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten']) or (b.borrow_grade in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten'])))
            rec.lower_primary_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['lower_primary', 'LPRIM', 'PRIM']) or (b.member_grade in ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3']) or (b.borrow_grade in ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3'])))
            rec.upper_primary_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['upper_primary', 'UPRIM']) or (b.member_grade in ['Grade 4', 'Grade 5', 'Year 4', 'Year 5']) or (b.borrow_grade in ['Grade 4', 'Grade 5', 'Year 4', 'Year 5'])))
            rec.middle_school_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['middle', 'MID']) or (b.member_grade in ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8']) or (b.borrow_grade in ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8'])))
            rec.upper_sec_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['senior', 'USEC']) or (b.member_grade in ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11']) or (b.borrow_grade in ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11'])))
            rec.senior_sec_loans_count = len(active_borrows.filtered(lambda b: (b.member_department_id and b.member_department_id.code in ['post_senior', 'SSEC', 'SEN']) or (b.member_grade in ['Grade 12', 'Grade 13', 'Year 12', 'Year 13']) or (b.borrow_grade in ['Grade 12', 'Grade 13', 'Year 12', 'Year 13'])))

            # ==========================================
            # UNIVERSITY SPECIFIC METRICS COMPUTATION
            # ==========================================
            uni_id_param = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            active_uni_id = int(uni_id_param) if (uni_id_param and uni_id_param.isdigit()) else False
            
            uni_domain = [('institution_type', '=', 'university')]
            if active_uni_id:
                uni_mems = Member.search(uni_domain + [('school_id', '=', active_uni_id)])
                uni_members = uni_mems if uni_mems else Member.search(uni_domain)
            else:
                uni_members = Member.search(uni_domain)

            uni_students = uni_members.filtered(lambda m: m.member_category == 'student')
            rec.uni_undergrads_count = len(uni_students)
            rec.uni_lecturers_count = len(uni_members.filtered(lambda m: m.member_category in ['lecturer', 'staff', 'researcher']))
            
            if active_uni_id:
                active_uni = self.env['library.school'].browse(active_uni_id)
                if active_uni.exists() and active_uni.allowed_degree_program_ids:
                    rec.uni_deg_prog_count = len(active_uni.allowed_degree_program_ids)
                else:
                    rec.uni_deg_prog_count = self.env['library.degree.program'].search_count([('university_id', '=', active_uni_id)])
            else:
                rec.uni_deg_prog_count = self.env['library.degree.program'].search_count([])

            rec.uni_faculties_count = self.env['library.department'].search_count([('institution_type', '=', 'university')])

            # Faculty Breakdown (Students & Active Loans)
            # 1. Computing
            rec.fac_computing_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code == 'FCT' or 'comput' in m.department_id.name.lower() or 'information' in m.department_id.name.lower()))))
            rec.fac_computing_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code == 'FCT' or 'comput' in b.member_department_id.name.lower() or 'information' in b.member_department_id.name.lower()))))

            # 2. Business & Management
            rec.fac_business_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code in ['BUS', 'FBM'] or 'business' in m.department_id.name.lower() or 'management' in m.department_id.name.lower() or 'commerce' in m.department_id.name.lower()))))
            rec.fac_business_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code in ['BUS', 'FBM'] or 'business' in b.member_department_id.name.lower() or 'management' in b.member_department_id.name.lower() or 'commerce' in b.member_department_id.name.lower()))))

            # 3. Engineering
            rec.fac_engineering_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code == 'FOE' or 'engineer' in m.department_id.name.lower()))))
            rec.fac_engineering_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code == 'FOE' or 'engineer' in b.member_department_id.name.lower()))))

            # 4. Applied Sciences
            rec.fac_science_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code == 'SCI' or 'science' in m.department_id.name.lower()))))
            rec.fac_science_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code == 'SCI' or 'science' in b.member_department_id.name.lower()))))

            # 5. Medicine & Health
            rec.fac_medicine_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code in ['MED', 'FMHS'] or 'med' in m.department_id.name.lower() or 'health' in m.department_id.name.lower()))))
            rec.fac_medicine_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code in ['MED', 'FMHS'] or 'med' in b.member_department_id.name.lower() or 'health' in b.member_department_id.name.lower()))))

            # 6. Humanities, Social Sciences & Law
            rec.fac_humanities_students = len(uni_students.filtered(lambda m: (m.department_id and (m.department_id.code in ['HSS', 'FOL', 'ARC'] or any(k in m.department_id.name.lower() for k in ['human', 'law', 'design', 'social', 'art'])))))
            rec.fac_humanities_loans = len(active_borrows.filtered(lambda b: (b.member_department_id and (b.member_department_id.code in ['HSS', 'FOL', 'ARC'] or any(k in b.member_department_id.name.lower() for k in ['human', 'law', 'design', 'social', 'art'])))))

            # University Units
            uni_books = phys_books.filtered(lambda b: b.library_unit in ['central', 'faculty', 'departmental', 'research'])
            # Central Campus Library
            central_b = uni_books.filtered(lambda b: b.library_unit == 'central')
            rec.uni_central_titles = len(central_b)
            rec.uni_central_copies = sum(central_b.mapped('total_qty'))
            rec.uni_central_loans = len(active_borrows.filtered(lambda b: b.borrow_school_library_unit == 'central' or (b.book_id and b.book_id.library_unit == 'central')))
            rec.uni_central_overdue = len(overdue_borrows.filtered(lambda b: b.borrow_school_library_unit == 'central' or (b.book_id and b.book_id.library_unit == 'central')))

            # Faculty Branch Library
            fac_b = uni_books.filtered(lambda b: b.library_unit in ['faculty', 'departmental'])
            rec.uni_faculty_titles = len(fac_b)
            rec.uni_faculty_copies = sum(fac_b.mapped('total_qty'))
            rec.uni_faculty_loans = len(active_borrows.filtered(lambda b: b.borrow_school_library_unit in ['faculty', 'departmental'] or (b.book_id and b.book_id.library_unit in ['faculty', 'departmental'])))
            rec.uni_faculty_overdue = len(overdue_borrows.filtered(lambda b: b.borrow_school_library_unit in ['faculty', 'departmental'] or (b.book_id and b.book_id.library_unit in ['faculty', 'departmental'])))

            # Research & Archive
            res_b = uni_books.filtered(lambda b: b.library_unit == 'research')
            rec.uni_research_titles = len(res_b)
            rec.uni_research_copies = sum(res_b.mapped('total_qty'))
            rec.uni_research_loans = len(active_borrows.filtered(lambda b: b.borrow_school_library_unit == 'research' or (b.book_id and b.book_id.library_unit == 'research')))
            rec.uni_research_overdue = len(overdue_borrows.filtered(lambda b: b.borrow_school_library_unit == 'research' or (b.book_id and b.book_id.library_unit == 'research')))

            # University Batches Breakdown
            rec.uni_batch_23_count = len(uni_students.filtered(lambda m: m.batch in ['23.1', '23.2']))
            rec.uni_batch_24_count = len(uni_students.filtered(lambda m: m.batch in ['24.1', '24.2']))
            rec.uni_batch_25_count = len(uni_students.filtered(lambda m: m.batch in ['25.1', '25.2']))
            rec.uni_batch_26_count = len(uni_students.filtered(lambda m: m.batch in ['26.1', '26.2']))

            # Total Fines & Penalties Separation
            all_borrows_fines = Borrow.search(['|', ('late_fee_amount', '>', 0), ('damage_fine_amount', '>', 0)])
            unpaid_fines_list = all_borrows_fines.filtered(lambda b: b.fine_state == 'unpaid')
            
            # Late Fees (due date pahu unama ganna fund eka witharai)
            rec.total_unpaid_late_fees = sum(unpaid_fines_list.mapped('late_fee_amount'))
            
            # Penalties (poth damaged hari lost hari unama ganna fund eka)
            rec.total_unpaid_penalties = sum(unpaid_fines_list.mapped('damage_fine_amount'))
            
            # Outstanding fines (kept for backward compatibility)
            rec.total_unpaid_fines = rec.total_unpaid_late_fees
            rec.total_paid_fines = sum(all_borrows_fines.filtered(lambda b: b.fine_state == 'paid').mapped('total_fine_amount'))
            rec.total_waived_fines = sum(all_borrows_fines.filtered(lambda b: b.fine_state == 'waived').mapped('total_fine_amount'))

    # ==========================================
    # ACTION SHORTCUTS (Opening target views)
    # ==========================================
    def action_open_eyfs(self):
        return self.env.ref('library.action_library_member_eyfs').read()[0]

    def action_open_lower_primary(self):
        return self.env.ref('library.action_library_member_lower_primary').read()[0]

    def action_open_upper_primary(self):
        return self.env.ref('library.action_library_member_upper_primary').read()[0]

    def action_open_middle_school(self):
        return self.env.ref('library.action_library_member_middle').read()[0]

    def action_open_upper_secondary(self):
        return self.env.ref('library.action_library_member_upper_secondary').read()[0]

    def action_open_senior_secondary(self):
        return self.env.ref('library.action_library_member_senior_secondary').read()[0]

    def action_open_faculty_computing(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'FCT'), ('name', 'ilike', 'Computing')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Computing Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_open_faculty_business(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', 'in', ['BUS', 'FBM']), ('name', 'ilike', 'Business')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Business & Management Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_open_faculty_engineering(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'FOE'), ('name', 'ilike', 'Engineering')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Engineering Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_open_faculty_science(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', '=', 'SCI'), ('name', 'ilike', 'Science')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Applied Sciences Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_open_faculty_medicine(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', 'in', ['MED', 'FMHS']), ('name', 'ilike', 'Medicine')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Medicine Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_open_faculty_humanities(self):
        fac = self.env['library.department'].search([('institution_type', '=', 'university'), '|', ('code', 'in', ['HSS', 'FOL', 'ARC']), ('name', 'ilike', 'Humanities')], limit=1)
        uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
        school_id = int(uid) if (uid and uid.isdigit()) else False
        domain = [('institution_type', '=', 'university')]
        if fac:
            domain.append(('department_id', '=', fac.id))
        if school_id:
            domain.append(('school_id', '=', school_id))
        return {
            'name': _('Faculty of Humanities & Law Undergraduates'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_institution_type': 'university',
                'default_member_category': 'student',
                'default_department_id': fac.id if fac else False,
                'default_school_id': school_id,
            },
        }

    def action_view_all_inventory(self):
        return self.env.ref('library.action_library_inventory_all').read()[0]

    def action_view_junior_books(self):
        return self.env.ref('library.action_library_inventory_junior').read()[0]

    def action_view_senior_books(self):
        return self.env.ref('library.action_library_inventory_senior').read()[0]

    def action_view_elibrary(self):
        return self.env.ref('library.action_library_inventory_elibrary').read()[0]

    def action_view_all_loans(self):
        return self.env.ref('library.action_library_borrow_active').read()[0]

    def action_view_overdue_loans(self):
        return self.env.ref('library.action_library_borrow_overdue').read()[0]

    def action_view_junior_loans(self):
        return self.env.ref('library.action_library_borrow_junior_unit').read()[0]

    def action_view_senior_loans(self):
        return self.env.ref('library.action_library_borrow_senior_unit').read()[0]

    def action_view_all_fines(self):
        return self.env.ref('library.action_library_fines_management').read()[0]

    def action_view_late_fees(self):
        action = self.env.ref('library.action_library_fines_management').read()[0]
        action['name'] = _('Late Fees (Overdue Loans)')
        action['domain'] = [('late_fee_amount', '>', 0)]
        action['context'] = {'search_default_group_library_unit': 1}
        return action

    def action_view_penalties(self):
        action = self.env.ref('library.action_library_fines_management').read()[0]
        action['name'] = _('Penalties (Damaged & Lost Books)')
        action['domain'] = ['|', ('damage_fine_amount', '>', 0), ('return_condition', 'in', ['damaged', 'lost'])]
        action['context'] = {'search_default_group_library_unit': 1}
        return action

    def action_view_junior_fines(self):
        return self.env.ref('library.action_library_fines_junior').read()[0]

    def action_view_senior_fines(self):
        return self.env.ref('library.action_library_fines_senior').read()[0]

    def action_view_central_books(self):
        return self.env.ref('library.action_library_inventory_central').read()[0]

    def action_view_central_loans(self):
        return self.env.ref('library.action_library_borrow_central_unit').read()[0]

    def action_view_faculty_books(self):
        return self.env.ref('library.action_library_inventory_faculty').read()[0]

    def action_view_faculty_loans(self):
        return self.env.ref('library.action_library_borrow_faculty_unit').read()[0]

    def action_view_research_books(self):
        return self.env.ref('library.action_library_inventory_research').read()[0]

    def action_view_research_loans(self):
        return self.env.ref('library.action_library_borrow_research_unit').read()[0]

    def action_view_central_fines(self):
        return self.env.ref('library.action_library_fines_central').read()[0]

    def action_view_faculty_fines(self):
        return self.env.ref('library.action_library_fines_faculty').read()[0]

    def action_view_all_students(self):
        itype = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')
        if itype == 'university':
            uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            school_id = int(uid) if (uid and uid.isdigit()) else False
            domain = [('institution_type', '=', 'university'), ('member_category', '=', 'student')]
            if school_id:
                domain.append(('school_id', '=', school_id))
            return {
                'name': _('University Undergraduates Directory'),
                'type': 'ir.actions.act_window',
                'res_model': 'library.member',
                'view_mode': 'kanban,list,form',
                'domain': domain,
                'context': {
                    'default_institution_type': 'university',
                    'default_member_category': 'student',
                    'default_school_id': school_id,
                },
            }
        elif itype == 'school':
            sch = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1)
            school_id = sch.id if sch else False
            domain = [('institution_type', '=', 'school'), ('member_category', '=', 'student')]
            if school_id:
                domain.append(('school_id', '=', school_id))
            return {
                'name': _('School Students Directory'),
                'type': 'ir.actions.act_window',
                'res_model': 'library.member',
                'view_mode': 'kanban,list,form',
                'domain': domain,
                'context': {
                    'default_institution_type': 'school',
                    'default_member_category': 'student',
                    'default_school_id': school_id,
                },
            }
        return self.env.ref('library.action_library_member').read()[0]

    def action_view_junior_students(self):
        return self.env.ref('library.action_library_member_junior').read()[0]

    def action_view_senior_students(self):
        return self.env.ref('library.action_library_member_senior').read()[0]

    def action_open_barcode_scanner(self):
        return self.env.ref('library.action_library_barcode_scan').read()[0]

    def action_quick_issue_book(self):
        return {
            'name': _('Issue Book to Student'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'form',
            'target': 'current',
            'context': {'default_state': 'borrowed'},
        }

    def action_quick_add_student(self):
        itype = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')
        if itype == 'university':
            uid = self.env['ir.config_parameter'].sudo().get_param('library.default_university_id')
            school_id = int(uid) if (uid and uid.isdigit()) else False
            return {
                'name': _('Register University Student / Undergrad'),
                'type': 'ir.actions.act_window',
                'res_model': 'library.member',
                'view_mode': 'form',
                'target': 'current',
                'context': {
                    'default_institution_type': 'university',
                    'default_member_category': 'student',
                    'default_school_id': school_id,
                },
            }
        return {
            'name': _('Register Student Member'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'form',
            'target': 'current',
            'context': {'default_institution_type': 'school', 'default_member_category': 'student'},
        }

    def action_quick_add_book(self):
        return {
            'name': _('Add Book to Catalog'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'form',
            'target': 'current',
            'context': {'default_collection_type': 'physical'},
        }

    def action_sync_school_members(self):
        return self.env['library.member'].action_force_sync_all_school_members()

    @api.model
    def default_get(self, fields_list):
        res = super(LibraryDashboard, self).default_get(fields_list)
        return res
