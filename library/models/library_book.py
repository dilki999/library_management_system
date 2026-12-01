from odoo import models, fields, api, _
import urllib.request
import json
import base64
import re
from odoo.exceptions import UserError

class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'barcodes.barcode_events_mixin']
    _order = 'name asc'

    name = fields.Char(string='Title', required=True, tracking=True)
    isbn = fields.Char(string='ISBN', tracking=True)
    barcode = fields.Char(string='Barcode', compute='_compute_barcode', inverse='_inverse_barcode', store=True, tracking=True, help='Barcode or ISBN of the book for scanning')
    author = fields.Char(string='Author (Legacy)', tracking=True)
    author_ids = fields.Many2many(
        'library.author',
        'library_book_author_rel',
        'book_id',
        'author_id',
        string='Authors',
        tracking=True
    )
    author_display = fields.Char(string='Authors Display', compute='_compute_author_display', store=True)
    category_id = fields.Many2one('library.category', string='Category', tracking=True)
    shelf_number = fields.Char(string='Shelf Number', compute='_compute_shelf_number', store=True, readonly=False, tracking=True, help='Physical shelf, rack or cupboard location code in the library (e.g. Shelf 1, Shelf 2...)')
    ambition_ids = fields.Many2many(
        'library.ambition',
        'library_book_ambition_rel',
        'book_id',
        'ambition_id',
        string='Career Ambitions & Goals',
        tracking=True,
        help='Career ambitions, life goals, or professions this book is recommended for'
    )
    interest_ids = fields.Many2many(
        'library.interest',
        'library_book_interest_rel',
        'book_id',
        'interest_id',
        string='Interests & Hobbies',
        tracking=True,
        help='Hobbies, subject interests, or themes this book matches'
    )
    target_grade_level = fields.Selection([
        ('all', 'All Grades (Grade 1 - 13)'),
        ('primary', 'Primary (Grade 1 - 5)'),
        ('junior', 'Junior Secondary (Grade 6 - 9)'),
        ('senior', 'Senior Secondary (Grade 10 - 13)'),
    ], string='Target Grade Level', default='all', tracking=True)
    language = fields.Selection([
        ('english', 'English'),
        ('sinhala', 'Sinhala'),
        ('tamil', 'Tamil'),
        ('french', 'French'),
        ('german', 'German'),
        ('japanese', 'Japanese'),
        ('chinese', 'Chinese'),
        ('hindi', 'Hindi'),
        ('arabic', 'Arabic'),
        ('russian', 'Russian'),
        ('other', 'Other Languages'),
    ], string='Language (Legacy)', default='english', tracking=True, help='Language in which the book is written')
    language_id = fields.Many2one(
        'library.language',
        string='Language',
        tracking=True,
        index=True,
        ondelete='restrict',
        default=lambda self: self._default_language_id()
    )
    material_type_id = fields.Many2one(
        'library.material.type',
        string='Material Type',
        tracking=True,
        index=True,
        ondelete='restrict',
        default=lambda self: self._default_material_type_id()
    )
    library_type_id = fields.Many2one(
        'library.type',
        string='Library',
        tracking=True,
        index=True,
        ondelete='restrict',
        default=lambda self: self._default_library_type_id()
    )

    @api.model
    def _default_library_type_id(self):
        ctx_unit = self._context.get('default_library_unit') or self._context.get('library_unit')
        col_type = self._context.get('default_collection_type') or 'physical'
        if col_type == 'electronic' or ctx_unit == 'elibrary':
            rec = self.env['library.type'].search([('code', '=', 'elibrary')], limit=1)
            if rec:
                return rec.id
        if ctx_unit:
            rec = self.env['library.type'].search([('code', '=', ctx_unit)], limit=1)
            if rec:
                return rec.id
        rec = self.env['library.type'].search([('code', '=', 'junior')], limit=1)
        return rec.id if rec else False

    @api.model
    def _default_material_type_id(self):
        col_type = self._context.get('default_collection_type') or 'physical'
        if col_type == 'electronic':
            rec = self.env['library.material.type'].search([('code', '=', 'ebook')], limit=1)
            if not rec:
                rec = self.env['library.material.type'].search([('collection_type', 'in', ['electronic', 'both'])], limit=1)
            return rec.id if rec else False
        else:
            rec = self.env['library.material.type'].search([('code', '=', 'text_book')], limit=1)
            if not rec:
                rec = self.env['library.material.type'].search([('collection_type', 'in', ['physical', 'both'])], limit=1)
            return rec.id if rec else False

    @api.model
    def _default_language_id(self):
        rec = self.env['library.language'].search(['|', ('code', '=', 'en'), ('name', 'ilike', 'English')], limit=1)
        return rec.id if rec else False
    PHYSICAL_ITEM_TYPES = [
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
        ('magazine', 'Magazines and Periodicals'),
        ('gazette', 'Gazettes'),
        ('teacher_guide', 'Teacher Guides'),
        ('marking_scheme', 'Marking Schemes'),
        ('lesson_plan', 'Lesson Plans'),
        ('book', 'Book (General)'),
    ]

    ELECTRONIC_ITEM_TYPES = [
        ('ebook', 'E-Books'),
        ('audiobook', 'Audio Books'),
        ('online_database', 'Online Databases'),
        ('ejournal', 'E-Journals'),
        ('educational_video', 'Documents and Educational Videos'),
        ('digital_past_paper', 'Digital Past Papers and Answer Sheets'),
        ('emagazine', 'E-Magazines'),
        ('enewspaper', 'E-Newspapers'),
        ('digital_map', 'Digital Maps'),
        ('digital_teacher_guide', 'Digital Teacher Guides'),
        ('digital_marking_scheme', 'Digital Marking Schemes'),
        ('digital_lesson_plan', 'Digital Lesson Plans'),
        ('cd', 'CD'),
        ('dvd', 'DVD'),
    ]

    TEACHER_ITEM_TYPES = [
        ('teacher_guide', 'Teacher Guides'),
        ('marking_scheme', 'Marking Schemes'),
        ('lesson_plan', 'Lesson Plans'),
        ('digital_teacher_guide', 'Digital Teacher Guides'),
        ('digital_marking_scheme', 'Digital Marking Schemes'),
        ('digital_lesson_plan', 'Digital Lesson Plans'),
    ]

    ITEM_TYPE_SELECTION = PHYSICAL_ITEM_TYPES + ELECTRONIC_ITEM_TYPES

    LIBRARY_UNIT_SELECTION = [
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
        ('elibrary', 'E-Library'),
        ('central', 'Central University Library'),
        ('faculty', 'Faculty Branch Library'),
        ('departmental', 'Departmental Unit'),
        ('research', 'Research Archives & Special Collections'),
        ('general_public', 'General Public Lending'),
        ('national_archive', 'National Archives & Reference'),
    ]

    collection_type = fields.Selection([
        ('physical', 'Library (Physical)'),
        ('electronic', 'E-Library (Digital)'),
    ], string='Library Section', default='physical', required=True, tracking=True)

    library_unit = fields.Selection(
        LIBRARY_UNIT_SELECTION,
        string='Library',
        default='junior',
        required=False,
        tracking=True,
        help='Specifies whether this book belongs to the Junior Library, Senior Library, Central, Faculty, or Departmental Unit (Physical Library only).'
    )

    allowed_department_ids = fields.Many2many(
        'library.department',
        'library_book_department_rel',
        'book_id',
        'department_id',
        string='Authorized Departments',
        help='When set, only members of these departments or faculties are authorized to borrow this material.'
    )

    item_type = fields.Selection(
        ITEM_TYPE_SELECTION,
        string='Material Type',
        default='text_book',
        required=True,
        tracking=True,
        help='Type of library media material (Text books, Novels, Past papers, E-books, Teacher Guides, etc.)'
    )

    is_teacher_material = fields.Boolean(
        string='Teacher Material',
        compute='_compute_is_teacher_material',
        store=True,
        index=True,
    )
    target_audience = fields.Selection([
        ('all', 'All Readers'),
        ('students', 'Students Only'),
        ('educators', 'Teachers & Lecturers Only'),
    ], string='Target Audience', default='all', tracking=True)

    physical_item_type = fields.Selection(
        PHYSICAL_ITEM_TYPES,
        string='Material Type',
        compute='_compute_section_item_types',
        inverse='_inverse_physical_item_type',
        store=True,
        tracking=True,
    )

    electronic_item_type = fields.Selection(
        ELECTRONIC_ITEM_TYPES,
        string='Material Type',
        compute='_compute_section_item_types',
        inverse='_inverse_electronic_item_type',
        store=True,
        tracking=True,
    )

    @api.depends('item_type', 'material_type_id', 'material_type_id.is_teacher_material', 'target_audience')
    def _compute_is_teacher_material(self):
        teacher_type_keys = [k for k, _ in self.TEACHER_ITEM_TYPES]
        for record in self:
            record.is_teacher_material = (
                (record.material_type_id and record.material_type_id.is_teacher_material) or
                (record.item_type and record.item_type in teacher_type_keys) or
                (record.material_type_id and record.material_type_id.code in teacher_type_keys) or
                record.target_audience == 'educators'
            )

    @api.depends('item_type', 'collection_type', 'material_type_id')
    def _compute_section_item_types(self):
        for record in self:
            code = record.material_type_id.code if (record.material_type_id and record.material_type_id.code) else record.item_type
            if record.collection_type == 'electronic':
                record.electronic_item_type = code if code in [k for k, _ in self.ELECTRONIC_ITEM_TYPES] else 'ebook'
                record.physical_item_type = False
            else:
                record.physical_item_type = code if code in [k for k, _ in self.PHYSICAL_ITEM_TYPES] else 'text_book'
                record.electronic_item_type = False

    def _inverse_physical_item_type(self):
        for record in self:
            if record.collection_type == 'physical' and record.physical_item_type:
                record.item_type = record.physical_item_type

    def _inverse_electronic_item_type(self):
        for record in self:
            if record.collection_type == 'electronic' and record.electronic_item_type:
                record.item_type = record.electronic_item_type

    @api.onchange('material_type_id')
    def _onchange_material_type_id(self):
        if self.material_type_id:
            if self.material_type_id.code and self.material_type_id.code in [k for k, _ in self.ITEM_TYPE_SELECTION]:
                self.item_type = self.material_type_id.code
            if self.material_type_id.is_teacher_material:
                self.is_teacher_material = True

    @api.onchange('language_id')
    def _onchange_language_id(self):
        if self.language_id:
            if self.language_id.code and self.language_id.code in [k for k, _ in self._fields['language'].selection]:
                self.language = self.language_id.code
            else:
                name_key = (self.language_id.name or '').lower().strip()
                self.language = name_key if name_key in [k for k, _ in self._fields['language'].selection] else 'other'

    @api.onchange('library_type_id')
    def _onchange_library_type_id(self):
        if self.library_type_id:
            if self.library_type_id.code and self.library_type_id.code in [k for k, _ in self.LIBRARY_UNIT_SELECTION]:
                self.library_unit = self.library_type_id.code
            elif self.library_type_id.code == 'elibrary':
                self.library_unit = 'elibrary'

    @api.onchange('library_unit')
    def _onchange_library_unit(self):
        if self.library_unit:
            ltype = self.env['library.type'].search([('code', '=', self.library_unit)], limit=1)
            if ltype:
                self.library_type_id = ltype.id

    @api.onchange('collection_type')
    def _onchange_collection_type(self):
        if self.collection_type == 'physical':
            if self.material_type_id and self.material_type_id.collection_type == 'electronic':
                default_mat = self.env['library.material.type'].search([('code', '=', 'text_book')], limit=1)
                self.material_type_id = default_mat.id if default_mat else False
            if self.item_type not in [k for k, _ in self.PHYSICAL_ITEM_TYPES]:
                self.item_type = 'text_book'
            self.physical_item_type = self.item_type
            self.electronic_item_type = False
            if not self.library_unit or self.library_unit == 'elibrary':
                self.library_unit = 'junior'
            if not self.library_type_id or (self.library_type_id.code == 'elibrary'):
                j_rec = self.env['library.type'].search([('code', '=', 'junior')], limit=1)
                if j_rec:
                    self.library_type_id = j_rec.id
        elif self.collection_type == 'electronic':
            if self.material_type_id and self.material_type_id.collection_type == 'physical':
                default_mat = self.env['library.material.type'].search([('code', '=', 'ebook')], limit=1)
                self.material_type_id = default_mat.id if default_mat else False
            if self.item_type not in [k for k, _ in self.ELECTRONIC_ITEM_TYPES]:
                self.item_type = 'ebook'
            self.electronic_item_type = self.item_type
            self.physical_item_type = False
            self.library_unit = 'elibrary'
            e_rec = self.env['library.type'].search([('code', '=', 'elibrary')], limit=1)
            if e_rec:
                self.library_type_id = e_rec.id

    @api.model
    def _find_existing_physical_book(self, isbn='', name='', unit='junior', exclude_id=False):
        """Find an existing physical book by normalized ISBN or by title within the same library unit."""
        clean_isbn = re.sub(r'[^0-9X]', '', str(isbn or '').upper())
        if clean_isbn and len(clean_isbn) >= 8:
            domain = [('collection_type', '=', 'physical'), ('isbn', '!=', False)]
            if exclude_id:
                domain.append(('id', '!=', exclude_id))
            match = self.search(
                domain + ['|', ('isbn', '=ilike', str(isbn).strip()), ('isbn', '=ilike', clean_isbn)],
                limit=1,
            )
            if match:
                return match
            for book in self.search(domain):
                if re.sub(r'[^0-9X]', '', str(book.isbn or '').upper()) == clean_isbn:
                    return book

        clean_name = (name or '').strip()
        if clean_name and len(clean_name) >= 3:
            domain = [
                ('collection_type', '=', 'physical'),
                ('name', '=ilike', clean_name),
            ]
            if unit:
                domain.append(('library_unit', '=', unit))
            if exclude_id:
                domain.append(('id', '!=', exclude_id))
            match = self.search(domain, limit=1)
            if match:
                return match
        return False

    @api.model_create_multi
    def create(self, vals_list):
        records_to_create = []
        merged_records = self.env['library.book']

        for vals in vals_list:
            if vals.get('category_id') and not vals.get('shelf_number'):
                cat = self.env['library.category'].browse(vals['category_id'])
                if cat and cat.shelf_number:
                    vals['shelf_number'] = cat.shelf_number

            # Sync library_type_id and library_unit
            if vals.get('library_type_id') and not vals.get('library_unit'):
                ltype = self.env['library.type'].browse(vals['library_type_id'])
                if ltype.code and ltype.code in [k for k, _ in self.LIBRARY_UNIT_SELECTION]:
                    vals['library_unit'] = ltype.code
                elif ltype.code == 'elibrary':
                    vals['library_unit'] = 'elibrary'
                else:
                    vals['library_unit'] = 'junior' if vals.get('collection_type') == 'physical' else 'elibrary'
            elif vals.get('library_unit') and not vals.get('library_type_id'):
                ltype = self.env['library.type'].search([('code', '=', vals['library_unit'])], limit=1)
                if ltype:
                    vals['library_type_id'] = ltype.id
            elif not vals.get('library_type_id') and not vals.get('library_unit'):
                default_code = 'elibrary' if vals.get('collection_type') == 'electronic' else 'junior'
                vals['library_unit'] = default_code
                ltype = self.env['library.type'].search([('code', '=', default_code)], limit=1)
                if ltype:
                    vals['library_type_id'] = ltype.id

            # Sync material_type_id and item_type
            if vals.get('material_type_id') and not vals.get('item_type'):
                mtype = self.env['library.material.type'].browse(vals['material_type_id'])
                if mtype.code and mtype.code in [k for k, _ in self.ITEM_TYPE_SELECTION]:
                    vals['item_type'] = mtype.code
                else:
                    vals['item_type'] = 'book' if vals.get('collection_type') == 'physical' else 'ebook'
            elif vals.get('item_type') and not vals.get('material_type_id'):
                mtype = self.env['library.material.type'].search([('code', '=', vals['item_type'])], limit=1)
                if mtype:
                    vals['material_type_id'] = mtype.id

            # Sync language_id and language
            if vals.get('language_id') and not vals.get('language'):
                lang = self.env['library.language'].browse(vals['language_id'])
                if lang.code and lang.code in [k for k, _ in self._fields['language'].selection]:
                    vals['language'] = lang.code
                else:
                    name_key = (lang.name or '').lower().strip()
                    vals['language'] = name_key if name_key in [k for k, _ in self._fields['language'].selection] else 'other'
            elif vals.get('language') and not vals.get('language_id'):
                lang = self.env['library.language'].search(['|', ('code', '=', vals['language']), ('name', 'ilike', vals['language'])], limit=1)
                if lang:
                    vals['language_id'] = lang.id

            # Check for existing duplicate book in physical collection to combine copies instead of creating duplicate card
            col_type = vals.get('collection_type') or 'physical'
            isbn = (vals.get('isbn') or '').strip()
            name = (vals.get('name') or '').strip()
            unit = vals.get('library_unit') or 'junior'

            existing = False
            if col_type == 'physical':
                existing = self._find_existing_physical_book(isbn=isbn, name=name, unit=unit)

            if existing:
                add_qty = int(vals.get('total_qty', 1) or 1)
                if add_qty < 1:
                    add_qty = 1
                base_qty = int(existing.total_qty or 0)
                if base_qty <= 0 and not existing.borrow_ids:
                    base_qty = 1
                existing.total_qty = base_qty + add_qty
                up_vals = {}
                if vals.get('cover_image') and not existing.cover_image:
                    up_vals['cover_image'] = vals['cover_image']
                if vals.get('author_ids') and not existing.author_ids:
                    up_vals['author_ids'] = vals['author_ids']
                if up_vals:
                    existing.write(up_vals)
                existing._compute_quantities()
                existing._compute_state()
                merged_records |= existing
            else:
                if 'total_qty' not in vals or int(vals.get('total_qty') or 0) <= 0:
                    vals['total_qty'] = 1
                vals.pop('available_qty', None)
                records_to_create.append(vals)

        created_records = super().create(records_to_create) if records_to_create else self.env['library.book']
        return merged_records | created_records

    def write(self, vals):
        if vals.get('category_id') and 'shelf_number' not in vals:
            cat = self.env['library.category'].browse(vals['category_id'])
            if cat and cat.shelf_number:
                vals['shelf_number'] = cat.shelf_number

        if vals.get('library_type_id'):
            ltype = self.env['library.type'].browse(vals['library_type_id'])
            if ltype.code and ltype.code in [k for k, _ in self.LIBRARY_UNIT_SELECTION]:
                vals['library_unit'] = ltype.code
            elif ltype.code == 'elibrary':
                vals['library_unit'] = 'elibrary'
        elif vals.get('library_unit') and 'library_type_id' not in vals:
            ltype = self.env['library.type'].search([('code', '=', vals['library_unit'])], limit=1)
            if ltype:
                vals['library_type_id'] = ltype.id

        if vals.get('material_type_id'):
            mtype = self.env['library.material.type'].browse(vals['material_type_id'])
            if mtype.code and mtype.code in [k for k, _ in self.ITEM_TYPE_SELECTION]:
                vals['item_type'] = mtype.code
            elif 'item_type' not in vals:
                vals['item_type'] = 'book'
        elif vals.get('item_type') and 'material_type_id' not in vals:
            mtype = self.env['library.material.type'].search([('code', '=', vals['item_type'])], limit=1)
            if mtype:
                vals['material_type_id'] = mtype.id

        if vals.get('language_id'):
            lang = self.env['library.language'].browse(vals['language_id'])
            if lang.code and lang.code in [k for k, _ in self._fields['language'].selection]:
                vals['language'] = lang.code
            else:
                name_key = (lang.name or '').lower().strip()
                vals['language'] = name_key if name_key in [k for k, _ in self._fields['language'].selection] else 'other'
        elif vals.get('language') and 'language_id' not in vals:
            lang = self.env['library.language'].search(['|', ('code', '=', vals['language']), ('name', 'ilike', vals['language'])], limit=1)
            if lang:
                vals['language_id'] = lang.id

        return super().write(vals)

    @api.model
    def _backfill_material_types_and_languages(self):
        """ Ensure all existing books have material_type_id, language_id, and library_type_id populated """
        books = self.search(['|', '|', ('material_type_id', '=', False), ('language_id', '=', False), ('library_type_id', '=', False)])
        for book in books:
            vals = {}
            if not book.material_type_id:
                mtype = False
                if book.item_type:
                    mtype = self.env['library.material.type'].search([('code', '=', book.item_type)], limit=1)
                if not mtype:
                    mtype = self.env['library.material.type'].search([('code', '=', 'ebook' if book.collection_type == 'electronic' else 'text_book')], limit=1)
                if mtype:
                    vals['material_type_id'] = mtype.id

            if not book.language_id:
                lang = False
                if book.language:
                    lang = self.env['library.language'].search(['|', ('code', '=', book.language), ('name', 'ilike', book.language)], limit=1)
                if not lang:
                    lang = self.env['library.language'].search(['|', ('code', '=', 'en'), ('name', 'ilike', 'English')], limit=1)
                if lang:
                    vals['language_id'] = lang.id

            if not book.library_type_id:
                target_code = book.library_unit or ('elibrary' if book.collection_type == 'electronic' else 'junior')
                ltype = self.env['library.type'].search([('code', '=', target_code)], limit=1)
                if not ltype and book.collection_type == 'electronic':
                    ltype = self.env['library.type'].search([('code', '=', 'elibrary')], limit=1)
                if not ltype:
                    ltype = self.env['library.type'].search([('code', '=', 'junior')], limit=1)
                if ltype:
                    vals['library_type_id'] = ltype.id
                    if not book.library_unit and ltype.code in [k for k, _ in self.LIBRARY_UNIT_SELECTION]:
                        vals['library_unit'] = ltype.code

            if vals:
                book.write(vals)

    @api.model
    def _ensure_lkr_currency_and_zero_copies(self):
        """ Ensure company and library records use LKR (Rs.) """
        lkr = self.env.ref('base.LKR', raise_if_not_found=False)
        if not lkr:
            lkr = self.env['res.currency'].search([('name', '=', 'LKR')], limit=1)
        if lkr:
            if not lkr.active or lkr.symbol != 'Rs.' or lkr.position != 'before':
                lkr.sudo().write({'active': True, 'symbol': 'Rs.', 'position': 'before'})
            companies = self.env['res.company'].sudo().search([('currency_id', '!=', lkr.id)])
            if companies:
                companies.write({'currency_id': lkr.id})

    def _register_hook(self):
        super()._register_hook()
        try:
            self.sudo()._ensure_lkr_currency_and_zero_copies()
            self.sudo()._backfill_material_types_and_languages()
            self.env['library.school'].sudo()._ensure_only_ilma_school_active()
        except Exception:
            pass

    @api.onchange('physical_item_type')
    def _onchange_physical_item_type(self):
        if self.physical_item_type:
            self.item_type = self.physical_item_type

    @api.onchange('electronic_item_type')
    def _onchange_electronic_item_type(self):
        if self.electronic_item_type:
            self.item_type = self.electronic_item_type

    @api.depends('category_id', 'category_id.shelf_number')
    def _compute_shelf_number(self):
        for record in self:
            if record.category_id and record.category_id.shelf_number:
                record.shelf_number = record.category_id.shelf_number
            else:
                record.shelf_number = False

    @api.onchange('category_id')
    def _onchange_category_id_set_shelf(self):
        if self.category_id and self.category_id.shelf_number:
            self.shelf_number = self.category_id.shelf_number
        elif not self.category_id:
            self.shelf_number = False

    @api.depends('isbn')
    def _compute_barcode(self):
        for record in self:
            record.barcode = record.isbn or False

    def _inverse_barcode(self):
        for record in self:
            if record.barcode:
                record.isbn = record.barcode

    def on_barcode_scanned(self, barcode):
        """Standard Odoo Barcode event listener (called by barcodes.barcode_events_mixin)."""
        if barcode:
            clean = barcode.strip()
            self.isbn = clean
            self.barcode = clean
            return self.action_fetch_metadata()

    def check_member_borrow_access(self, member):
        """Verify if a member (student/educator) is authorized to borrow this book based on library unit and settings."""
        self.ensure_one()
        if not member:
            return True, ""

        # Educators have universal academic access to all materials
        if getattr(member, 'is_educator', False) or member.member_category in ['teacher', 'lecturer']:
            return True, ""

        institution_type = member.institution_type or 'school'

        # Check E-Library (Electronic Collection) Access Rules - Open to all Junior & Senior students
        if self.collection_type == 'electronic':
            return True, ""

        if institution_type == 'school':
            IrConfig = self.env['ir.config_parameter'].sudo()
            dept = member.department_id
            grade_str = member.grade_id.name or member.grade or ''
            is_educator = getattr(member, 'is_educator', False) or (member.member_category in ['teacher', 'lecturer'])
            
            if not is_educator:
                code = str(dept.code if dept else '').strip().upper()
                name = str(dept.name if dept else '').strip().lower()
                grade = str(grade_str).strip()
                if code in ['PRE_GRADE', 'EYFS'] or 'early' in name or any(g in grade for g in ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten']):
                    sec_key = 'eyfs'
                elif code in ['LOWER_PRIMARY', 'LPRIM', 'PRIM'] or 'lower primary' in name or any(g in grade for g in ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3']):
                    sec_key = 'lprim'
                elif code in ['UPPER_PRIMARY', 'UPRIM'] or 'upper primary' in name or any(g in grade for g in ['Grade 4', 'Grade 5', 'Year 4', 'Year 5']):
                    sec_key = 'uprim'
                elif code in ['MIDDLE', 'MID'] or 'middle' in name or any(g in grade for g in ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8']):
                    sec_key = 'mid'
                elif code in ['SENIOR', 'USEC', 'SEC'] or ('senior' in name and 'post' not in name) or any(g in grade for g in ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11']):
                    sec_key = 'usec'
                elif code in ['POST_SENIOR', 'SSEC', 'SEN', 'COL'] or 'post senior' in name or any(g in grade for g in ['Grade 12', 'Grade 13', 'Year 12', 'Year 13']):
                    sec_key = 'ssec'
                else:
                    sec_key = 'eyfs'

                if self.collection_type == 'electronic':
                    if IrConfig.get_param(f'library.elibrary_access_{sec_key}', 'True') != 'True':
                        return False, f"E-Library Access Denied: Students from '{dept.name if dept else 'Selected Section'}' are not permitted to access E-Library materials under General Settings."
                elif self.library_unit == 'junior':
                    if IrConfig.get_param(f'library.junior_access_{sec_key}', 'True') != 'True':
                        return False, f"Junior Library Access Denied: Students from '{dept.name if dept else 'Selected Section'}' are not permitted to borrow books from Junior Library under General Settings."
                elif self.library_unit == 'senior':
                    if IrConfig.get_param(f'library.senior_access_{sec_key}', 'True') != 'True':
                        return False, f"Senior Library Access Denied: Students from '{dept.name if dept else 'Selected Section'}' are not permitted to borrow books from Senior Library under General Settings."
        elif institution_type == 'university':
            enforce_dept = self.env['ir.config_parameter'].sudo().get_param('library.uni_enforce_dept_access', 'True') == 'True'
            if enforce_dept and self.library_unit in ['faculty', 'departmental'] and self.allowed_department_ids:
                if member.department_id and member.department_id not in self.allowed_department_ids:
                    allowed_names = ", ".join(self.allowed_department_ids.mapped('name'))
                    return False, (
                        f"Departmental Access Restriction: The material '{self.name}' is restricted to members of {allowed_names}.\n"
                        f"Member '{member.name}' belongs to {member.department_id.name}."
                    )
            restrict_research = self.env['ir.config_parameter'].sudo().get_param('library.uni_research_staff_only', 'False') == 'True'
            if restrict_research and self.library_unit == 'research':
                if member.member_category not in ['researcher', 'teacher', 'lecturer']:
                    return False, (
                        f"Research Archive Restriction: '{self.name}' is archived for Research & Faculty only.\n"
                        f"Student '{member.name}' is not authorized to borrow Research Archive materials."
                    )

        return True, ""

    @api.onchange('isbn')
    def _onchange_isbn_auto_fetch(self):
        if self.isbn:
            clean_isbn = re.sub(r'[^0-9X]', '', str(self.isbn).upper())
            # Check if this book already exists in catalog
            existing = self.env['library.book']._find_existing_physical_book(
                isbn=self.isbn,
                name=self.name,
                unit=self.library_unit or 'junior',
                exclude_id=self._origin.id if self._origin else False,
            )
            if existing:
                if not self.name:
                    self.name = existing.name
                if not self.cover_image and existing.cover_image:
                    self.cover_image = existing.cover_image
                if not self.author_ids and existing.author_ids:
                    self.author_ids = existing.author_ids
                return {
                    'warning': {
                        'title': _("Book Already Exists in Catalog!"),
                        'message': _("'%s' is already registered with %s total copies (%s in stock). Saving will add to the existing book's copies instead of creating a duplicate card.") % (existing.name, existing.total_qty, existing.available_qty),
                    }
                }
            if len(clean_isbn) in (10, 13) or str(self.isbn).strip().startswith(('978', '979')):
                try:
                    self.action_fetch_metadata(is_onchange=True)
                except Exception:
                    pass

    def action_fetch_metadata(self, is_onchange=False):
        """Fetches metadata (Title, Author, Publisher, Pages, Description, Cover Image) from OpenLibrary / Google Books API based on ISBN."""
        for book in self:
            if not book.isbn:
                if is_onchange:
                    return
                raise UserError(_("Please enter or scan an ISBN first to fetch book metadata."))

            clean_isbn = re.sub(r'[^0-9X]', '', str(book.isbn).upper())
            if not clean_isbn:
                if is_onchange:
                    return
                raise UserError(_("Invalid ISBN format: '%s'. Please enter a valid 10 or 13 digit ISBN.") % book.isbn)

            found_data = None

            # 1. Try OpenLibrary API
            try:
                ol_url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{clean_isbn}&format=json&jscmd=data"
                req = urllib.request.Request(ol_url, headers={'User-Agent': 'OdooLibraryApp/1.0 (contact: admin@library.local)'})
                with urllib.request.urlopen(req, timeout=8) as response:
                    res_json = json.loads(response.read().decode('utf-8'))
                    key = f"ISBN:{clean_isbn}"
                    if key in res_json:
                        ol_info = res_json[key]
                        desc = ol_info.get('notes')
                        if not desc and ol_info.get('description'):
                            desc = ol_info.get('description', {}).get('value') if isinstance(ol_info.get('description'), dict) else ol_info.get('description')
                        found_data = {
                            'title': ol_info.get('title'),
                            'subtitle': ol_info.get('subtitle'),
                            'authors': [a.get('name') for a in ol_info.get('authors', []) if a.get('name')],
                            'publishers': [p.get('name') for p in ol_info.get('publishers', []) if p.get('name')],
                            'publish_date': ol_info.get('publish_date'),
                            'pages': ol_info.get('number_of_pages'),
                            'language': (ol_info.get('languages') or [{}])[0].get('key', '').split('/')[-1] if ol_info.get('languages') else '',
                            'description': desc,
                            'cover_url': ol_info.get('cover', {}).get('large') or ol_info.get('cover', {}).get('medium'),
                            'subjects': [s.get('name') for s in ol_info.get('subjects', []) if s.get('name')] if isinstance(ol_info.get('subjects'), list) else []
                        }
            except Exception:
                pass

            # 2. Try Google Books API fallback if needed or missing fields
            if not found_data or not found_data.get('title'):
                try:
                    gb_url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{clean_isbn}"
                    req = urllib.request.Request(gb_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                    with urllib.request.urlopen(req, timeout=8) as response:
                        gb_json = json.loads(response.read().decode('utf-8'))
                        if gb_json.get('totalItems', 0) > 0:
                            vinfo = gb_json['items'][0].get('volumeInfo', {})
                            img_links = vinfo.get('imageLinks', {})
                            cover_url = img_links.get('thumbnail') or img_links.get('smallThumbnail')
                            if cover_url and cover_url.startswith('http://'):
                                cover_url = cover_url.replace('http://', 'https://')
                            found_data = {
                                'title': vinfo.get('title'),
                                'subtitle': vinfo.get('subtitle'),
                                'authors': vinfo.get('authors', []),
                                'publishers': [vinfo.get('publisher')] if vinfo.get('publisher') else [],
                                'publish_date': vinfo.get('publishedDate'),
                                'pages': vinfo.get('pageCount'),
                                'language': vinfo.get('language', ''),
                                'description': vinfo.get('description'),
                                'cover_url': cover_url,
                                'subjects': vinfo.get('categories', [])
                            }
                except Exception:
                    pass

            if not found_data or not found_data.get('title'):
                if is_onchange:
                    return
                raise UserError(
                    _("No metadata found online for ISBN: %s.\n"
                      "Please verify the ISBN number or enter the book details manually.") % book.isbn
                )

            # Apply metadata to book
            vals = {}
            title = found_data.get('title')
            if found_data.get('subtitle'):
                title = f"{title}: {found_data.get('subtitle')}"
            vals['name'] = title

            author_names = found_data.get('authors', [])
            if author_names:
                author_ids = []
                for a_name in author_names:
                    a_name_clean = a_name.strip()
                    author_rec = self.env['library.author'].search([('name', '=ilike', a_name_clean)], limit=1)
                    if not author_rec:
                        author_rec = self.env['library.author'].create({'name': a_name_clean})
                    author_ids.append(author_rec.id)
                vals['author_ids'] = [(6, 0, author_ids)]
                vals['author'] = ", ".join(author_names)

            publishers = found_data.get('publishers', [])
            if publishers and publishers[0]:
                pub_name = publishers[0].strip()
                pub_rec = self.env['library.publisher'].search([('name', '=ilike', pub_name)], limit=1)
                if not pub_rec:
                    pub_rec = self.env['library.publisher'].create({'name': pub_name})
                vals['publisher_id'] = pub_rec.id
                vals['publisher'] = pub_name

            if found_data.get('pages'):
                try:
                    vals['pages'] = int(found_data['pages'])
                except (ValueError, TypeError):
                    pass

            if found_data.get('description'):
                vals['description'] = f"<p>{found_data['description']}</p>"

            if found_data.get('publish_date'):
                pub_str = str(found_data['publish_date']).strip()
                year_match = re.search(r'\b(19\d\d|20\d\d)\b', pub_str)
                if year_match:
                    vals['publication_date'] = f"{year_match.group(1)}-01-01"

            # Auto-assign or create category if subjects found
            subjects = found_data.get('subjects', [])
            if subjects and not book.category_id:
                cat_name = subjects[0].strip()
                cat_rec = self.env['library.category'].search([('name', '=ilike', cat_name)], limit=1)
                if not cat_rec:
                    cat_code = cat_name[:6].upper()
                    cat_rec = self.env['library.category'].create({'name': cat_name, 'code': cat_code})
                vals['category_id'] = cat_rec.id

            raw_lang = (found_data.get('language') or '').lower().strip()
            lang_map = {
                'en': 'english', 'eng': 'english', 'english': 'english',
                'si': 'sinhala', 'sin': 'sinhala', 'sinhala': 'sinhala',
                'ta': 'tamil', 'tam': 'tamil', 'tamil': 'tamil',
                'fr': 'french', 'fre': 'french', 'fra': 'french', 'french': 'french',
                'de': 'german', 'ger': 'german', 'deu': 'german', 'german': 'german',
                'ja': 'japanese', 'jpn': 'japanese', 'japanese': 'japanese',
                'zh': 'chinese', 'chi': 'chinese', 'zho': 'chinese', 'chinese': 'chinese',
                'hi': 'hindi', 'hin': 'hindi', 'hindi': 'hindi',
                'ar': 'arabic', 'ara': 'arabic', 'arabic': 'arabic',
                'ru': 'russian', 'rus': 'russian', 'russian': 'russian',
            }
            if raw_lang in lang_map:
                lang_code = lang_map[raw_lang]
                vals['language'] = lang_code
                lang_rec = self.env['library.language'].search(['|', ('code', '=', raw_lang), ('code', '=', lang_code)], limit=1)
                if not lang_rec:
                    lang_rec = self.env['library.language'].search([('name', 'ilike', lang_code)], limit=1)
                if lang_rec:
                    vals['language_id'] = lang_rec.id

            cover_url = found_data.get('cover_url')
            if cover_url:
                try:
                    img_req = urllib.request.Request(cover_url, headers={'User-Agent': 'OdooLibraryApp/1.0'})
                    with urllib.request.urlopen(img_req, timeout=8) as img_resp:
                        img_bytes = img_resp.read()
                        if img_bytes:
                            vals['cover_image'] = base64.b64encode(img_bytes)
                except Exception:
                    pass

            # Apply fields directly for onchange / Virtual records, or write to DB if saved
            for k, v in vals.items():
                try:
                    setattr(book, k, v)
                except Exception:
                    pass

            if book.id and not isinstance(book.id, models.NewId):
                try:
                    book.write(vals)
                except Exception:
                    pass

            if not is_onchange:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _("Metadata Loaded Successfully!"),
                        'message': _("Book details & cover image retrieved for: '%s'") % vals.get('name', ''),
                        'type': 'success',
                        'sticky': False,
                    }
                }

    # Specific fields for Past Papers
    exam_year = fields.Char(string='Exam Year', tracking=True, help='e.g. 2023, 2024')
    exam_term = fields.Selection([
        ('term1', '1st Term Examination'),
        ('term2', '2nd Term Examination'),
        ('term3', '3rd Term / Year End Examination'),
        ('ol', 'G.C.E. O/L Examination'),
        ('al', 'G.C.E. A/L Examination'),
        ('scholarship', 'Grade 5 Scholarship'),
        ('model', 'Model Examination Paper'),
        ('other', 'Other Exam'),
    ], string='Exam Term / Level', tracking=True)
    subject = fields.Char(string='Subject', tracking=True, help='e.g. Mathematics, Science, English, Sinhala, ICT, History')
    medium = fields.Selection([
        ('english', 'English Medium'),
        ('sinhala', 'Sinhala Medium'),
        ('tamil', 'Tamil Medium'),
        ('bilingual', 'Bilingual'),
    ], string='Medium', default='english', tracking=True)

    # Specific fields for CD / DVD
    media_duration = fields.Char(string='Duration', help='e.g. 45 mins, 120 mins')
    disc_count = fields.Integer(string='Disc Count', default=1)
    media_format = fields.Selection([
        ('audio_cd', 'Audio CD'),
        ('dvd_video', 'DVD Video'),
        ('data_cd', 'Data CD / Software'),
        ('mp3_mp4', 'MP3 / MP4 Media'),
        ('other', 'Other Format'),
    ], string='Media Format')

    publisher = fields.Char(string='Publisher (Legacy)')
    publisher_id = fields.Many2one('library.publisher', string='Publisher', tracking=True)
    publication_date = fields.Date(string='Publication Date')
    pages = fields.Integer(string='Number of Pages')
    cover_image = fields.Image(string='Cover Image', max_width=1024, max_height=1024)
    description = fields.Html(string='Description')
    
    total_qty = fields.Integer(string='Total Copies', default=1)
    issued_qty = fields.Integer(string='Issued Copies', compute='_compute_quantities', store=True)
    damaged_qty = fields.Integer(string='Damaged Copies', compute='_compute_quantities', store=True)
    lost_qty = fields.Integer(string='Lost Copies', compute='_compute_quantities', store=True)
    available_qty = fields.Integer(string='Available in Stock', compute='_compute_quantities', store=True, default=1)
    on_hand_qty_display = fields.Char(string='Stock Status', compute='_compute_on_hand_display')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    rental_fee = fields.Monetary(string='Rental Fee (Rs.)', currency_field='currency_id', default=0.0)
    book_price = fields.Monetary(
        string='Book Price (Rs.)',
        currency_field='currency_id',
        default=1000.0,
        tracking=True,
        help="Official retail price of the book. Incurred if the book is lost or damaged."
    )

    borrow_ids = fields.One2many('library.borrow', 'book_id', string='Borrowing History')
    active_borrow_ids = fields.One2many(
        'library.borrow',
        'book_id',
        string='Active Loans',
        domain=[('state', 'in', ['issued', 'expired'])],
    )
    
    state = fields.Selection([
        ('available', 'Available'),
        ('borrowed', 'Fully Borrowed'),
        ('maintenance', 'Maintenance'),
        ('lost', 'Lost'),
    ], string='Status', default='available', tracking=True, compute='_compute_state', store=True)

    @api.model
    def _name_search(self, name='', args=None, operator='ilike', limit=100, order=None):
        from odoo.osv import expression
        args = list(args or [])
        ctx = self.env.context
        member_id = ctx.get('borrow_member_id')
        unit_choice = ctx.get('borrow_school_library_unit') or ctx.get('default_borrow_school_library_unit')
        item_type = ctx.get('borrow_item_type') or ctx.get('default_borrow_item_type')
        category_id = ctx.get('borrow_category_id') or ctx.get('filter_category_id') or ctx.get('default_borrow_category_id')

        if unit_choice == 'elibrary':
            args.append(('collection_type', '=', 'electronic'))
        elif unit_choice == 'junior':
            args.append(('collection_type', '=', 'physical'))
            args.append(('library_unit', 'in', ['junior', 'both_school']))
        elif unit_choice == 'senior':
            args.append(('collection_type', '=', 'physical'))
            args.append(('library_unit', 'in', ['junior', 'senior', 'both_school']))
        elif member_id:
            member = self.env['library.member'].browse(member_id)
            if member.exists() and member.institution_type == 'school':
                is_educator = getattr(member, 'is_educator', False) or member.member_category in ['teacher', 'lecturer']
                if not is_educator:
                    dept = member.department_id
                    grade_str = member.grade_id.name or member.grade or ''
                    import re
                    match = re.search(r'\d+', str(grade_str))
                    grade_num = int(match.group()) if match else 0
                    dept_code = str(getattr(member, 'department_code', '') or (dept.code if dept else '')).upper()
                    dept_name = (dept.name if dept else '').lower()
                    is_junior = (0 < grade_num <= 5) or dept_code in ['PRE_GRADE', 'LOWER_PRIMARY', 'UPPER_PRIMARY', 'EYFS', 'PRIM', 'LP', 'UP', 'EARLY'] or any(k in dept_name for k in ['early', 'lower primary', 'upper primary', 'primary'])
                    if getattr(dept, 'library_unit_access', '') == 'junior_only':
                        is_junior = True

                    if is_junior:
                        args.append(('collection_type', '=', 'physical'))
                        args.append(('library_unit', 'in', ['junior', 'both_school']))
                    else:
                        args.append(('collection_type', '=', 'physical'))
                        args.append(('library_unit', 'in', ['junior', 'senior', 'both_school']))

        if item_type and item_type != 'all':
            args.append(('item_type', '=', item_type))

        if category_id:
            args.append(('category_id', '=', category_id))

        if name:
            domain = ['|', '|', '|', '|', '|',
                      ('name', operator, name),
                      ('isbn', operator, name),
                      ('author_display', operator, name),
                      ('category_id.name', operator, name),
                      ('subject', operator, name),
                      ('exam_year', operator, name)]
            return self._search(expression.AND([domain, args]), limit=limit, order=order)
        return self._search(args, limit=limit, order=order)
    
    color = fields.Integer(string='Color Index')
    active = fields.Boolean(string='Active', default=True)

    @api.depends('author_ids', 'author')
    def _compute_author_display(self):
        for record in self:
            if record.author_ids:
                record.author_display = ", ".join(record.author_ids.mapped('name'))
            elif record.author:
                record.author_display = record.author
            else:
                record.author_display = ''

    @api.depends('available_qty', 'total_qty', 'issued_qty', 'damaged_qty', 'lost_qty')
    def _compute_on_hand_display(self):
        for record in self:
            avail = int(record.available_qty or 0)
            total = int(record.total_qty or 0)
            issued = int(record.issued_qty or 0)
            damaged = int(record.damaged_qty or 0)
            lost = int(record.lost_qty or 0)
            details = [f"{issued} Issued"]
            if damaged > 0:
                details.append(f"{damaged} Damaged")
            if lost > 0:
                details.append(f"{lost} Lost")
            detail_str = ", ".join(details)
            record.on_hand_qty_display = f"{avail} Available, {total} Total ({detail_str})"

    @api.depends('total_qty', 'borrow_ids', 'borrow_ids.state', 'borrow_ids.return_condition')
    def _compute_quantities(self):
        for record in self:
            active_borrows = len(record.borrow_ids.filtered(lambda b: b.state in ['borrowed', 'issued', 'overdue', 'expired']))
            damaged_borrows = len(record.borrow_ids.filtered(lambda b: b.return_condition == 'damaged'))
            lost_borrows = len(record.borrow_ids.filtered(lambda b: b.return_condition == 'lost'))
            
            record.issued_qty = int(active_borrows)
            record.damaged_qty = int(damaged_borrows)
            record.lost_qty = int(lost_borrows)
            record.available_qty = max(0, int((record.total_qty or 0) - active_borrows - damaged_borrows - lost_borrows))

    @api.onchange('total_qty')
    def _onchange_total_qty(self):
        for record in self:
            if (record.total_qty or 0) < 0:
                record.total_qty = 0
            record._compute_quantities()
            record._compute_state()

    @api.depends('available_qty', 'total_qty')
    def _compute_state(self):
        for record in self:
            if record.available_qty <= 0 and (record.total_qty or 0) > 0:
                record.state = 'borrowed'
            elif record.available_qty > 0:
                record.state = 'available'

    def action_borrow(self):
        for record in self:
            record._compute_quantities()
            record._compute_state()

    def action_return(self):
        for record in self:
            record._compute_quantities()
            record._compute_state()

    def action_view_active_borrows(self):
        self.ensure_one()
        return {
            'name': f"Active Issues - {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'kanban,list,form',
            'domain': [('book_id', '=', self.id), ('state', 'in', ['issued', 'expired'])],
            'context': {'default_book_id': self.id},
        }

    def action_librarian_issue_book(self):
        """Allows borrowing/issuing this book to a student by selecting their Student ID."""
        self.ensure_one()
        from datetime import timedelta
        calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
        days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
        today = fields.Date.today()
        unit = 'elibrary' if self.collection_type == 'electronic' else (self.library_unit if self.library_unit in ['junior', 'senior'] else False)
        
        ctx = {
            'default_book_id': self.id,
            'default_scan_isbn': self.barcode or self.isbn or False,
            'default_borrow_item_type': self.item_type,
            'default_borrow_category_id': self.category_id.id if self.category_id else False,
            'default_borrow_school_library_unit': unit,
            'default_library_unit_filter': unit or self.library_unit,
            'default_borrow_date': today,
            'default_return_due_date': today + timedelta(days=days),
            'default_borrow_member_category': 'student',
            'default_borrow_institution_type': 'school',
        }
        if unit == 'junior':
            ctx['default_library_unit_school_junior'] = 'junior'
        elif unit == 'senior':
            ctx['default_library_unit_school_senior'] = 'senior'

        return {
            'name': f"Issue Material: {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'form',
            'target': 'current',
            'context': ctx,
        }

    def action_add_stock(self):
        """Quickly increments total stock quantity copies by 1."""
        for record in self:
            record.total_qty += 1
        return True

    def action_student_borrow_book(self):
        """Allows a student / member to borrow this book immediately."""
        from datetime import timedelta
        from odoo.exceptions import UserError

        self.ensure_one()
        user = self.env.user

        # 1. Stock availability validation
        if self.available_qty <= 0:
            raise UserError(f"Sorry, '{self.name}' is currently out of stock. Please check back when copies are returned.")

        # 2. Find or match student / member profile
        member = self.env['library.member'].sudo().search([
            '|', ('user_id', '=', user.id), ('email', '=', user.login)
        ], limit=1)

        if not member:
            member_name = user.name or user.login.split('@')[0].capitalize()
            member = self.env['library.member'].sudo().create({
                'name': member_name,
                'email': user.login or user.email,
                'user_id': user.id,
                'state': 'active',
                'joined_date': fields.Date.today(),
                'expiry_date': fields.Date.today() + timedelta(days=365),
            })

        # 3. Check membership status
        today = fields.Date.today()
        if member.state == 'blocked':
            block_msg = member.block_reason or f"Unpaid late fines of Rs. {member.unpaid_fines_total:,.2f} LKR."
            raise UserError(
                f"Borrowing Not Allowed: Your student account is BLOCKED by the Librarian.\n"
                f"Reason: {block_msg}\n"
                "Please settle your outstanding fines at the library counter to restore borrowing privileges."
            )
        if member.unpaid_fines_total > 0:
            raise UserError(
                f"Borrowing Not Allowed: You have outstanding unpaid late fines totaling Rs. {member.unpaid_fines_total:,.2f} LKR.\n"
                "Library policy requires all fines to be settled before borrowing new books."
            )
        if member.state == 'expired' or (member.expiry_date and member.expiry_date < today):
            raise UserError(f"Borrowing Not Allowed: Your library membership expired on {member.expiry_date}. Please contact the librarian to renew your membership.")
        if member.state == 'draft':
            raise UserError("Borrowing Not Allowed: Your membership has not yet been activated by the librarian.")

        # 4. Check active loan limit (respect member.max_borrow_limit, default 20, 0 for unlimited)
        active_loans = self.env['library.borrow'].sudo().search([
            ('member_id', '=', member.id),
            ('state', 'in', ['issued', 'expired'])
        ])
        max_limit = member.max_borrow_limit if (member.max_borrow_limit is not None and member.max_borrow_limit > 0) else 3
        if max_limit > 0 and len(active_loans) >= max_limit:
            loan_names = ", ".join(active_loans.mapped('book_id.name'))
            raise UserError(
                f"Borrow Limit Reached: Student '{member.name}' currently has {len(active_loans)} active borrowed book(s) ('{loan_names}').\n"
                f"Maximum allowed borrow limit is {max_limit} books at a time. Please return a book to borrow another."
            )

        # 5. Check library unit & collection access rules (Senior Library / E-Library policy)
        can_access, access_reason = self.check_member_borrow_access(member)
        if not can_access:
            raise UserError(access_reason)

        # 6. Calculate return due date from settings
        calc_enabled = self.env['ir.config_parameter'].sudo().get_param('library.calculate_return_date', 'True') == 'True'
        days = int(self.env['ir.config_parameter'].sudo().get_param('library.return_days', '10')) if calc_enabled else 10
        due_date = today + timedelta(days=days)

        # 7. Create borrow record
        borrow_record = self.env['library.borrow'].sudo().create({
            'book_id': self.id,
            'member_id': member.id,
            'user_id': user.id,
            'borrow_date': today,
            'return_due_date': due_date,
            'state': 'issued',
        })

        # 8. Recompute book inventory
        self.sudo().action_borrow()

        # 9. Return window action opening the borrowed book record
        return {
            'name': f"Successfully Borrowed: {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'res_id': borrow_record.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.model
    def search_panel_select_range(self, field_name, **kwargs):
        res = super().search_panel_select_range(field_name, **kwargs)
        if field_name == 'library_unit':
            inst_type = self.env['ir.config_parameter'].sudo().get_param('library.institution_type', 'school')
            cat_domain = kwargs.get('category_domain', [])
            search_dom = kwargs.get('search_domain', [])
            all_dom = (cat_domain or []) + (search_dom or [])
            is_electronic = any(
                isinstance(leaf, (list, tuple)) and len(leaf) == 3 and leaf[0] == 'collection_type' and leaf[2] == 'electronic'
                for leaf in all_dom
            )
            if is_electronic:
                res['values'] = []
            elif inst_type == 'university':
                allowed = ['central', 'faculty', 'departmental', 'research', 'junior', 'senior']
                res['values'] = [v for v in res.get('values', []) if v.get('id') in allowed]
            elif inst_type == 'public':
                allowed = ['general_public', 'national_archive', 'junior', 'senior']
                res['values'] = [v for v in res.get('values', []) if v.get('id') in allowed]
            else:
                res['values'] = [v for v in res.get('values', []) if v.get('id') in ['junior', 'senior']]
        return res

    @api.model
    def _auto_merge_duplicate_books(self):
        """Finds any duplicate physical books (same ISBN or title in same library unit)
        and merges them into a single book card with combined copies."""
        all_books = self.search([('collection_type', '=', 'physical')], order='id asc')
        grouped = {}
        for b in all_books:
            clean_isbn = re.sub(r'[^0-9X]', '', str(b.isbn or '').upper())
            if clean_isbn and len(clean_isbn) >= 8:
                key = ('isbn', clean_isbn, b.library_unit or 'junior')
            else:
                key = ('name', (b.name or '').strip().lower(), b.library_unit or 'junior')
            grouped.setdefault(key, []).append(b)

        for key, book_list in grouped.items():
            if len(book_list) > 1:
                # Primary book: pick the one with cover image or earliest ID
                primary = next((b for b in book_list if b.cover_image), book_list[0])
                duplicates = [b for b in book_list if b.id != primary.id]

                # Combined total copies:
                # Each record represents copies entered. If any was 0, count as at least 1.
                calc_total = sum(max(1, b.total_qty) for b in book_list)
                primary.total_qty = max(calc_total, len(book_list))

                for dup in duplicates:
                    # Move any borrows from dup to primary
                    borrows = self.env['library.borrow'].search([('book_id', '=', dup.id)])
                    if borrows:
                        borrows.write({'book_id': primary.id})
                    # Re-link scan lines if model exists
                    if 'library.barcode.scan.line' in self.env:
                        try:
                            lines = self.env['library.barcode.scan.line'].search([('book_id', '=', dup.id)])
                            if lines:
                                lines.write({'book_id': primary.id})
                        except Exception:
                            pass
                    # If primary is missing authors or cover, borrow from dup
                    if not primary.cover_image and dup.cover_image:
                        primary.cover_image = dup.cover_image
                    if not primary.author_ids and dup.author_ids:
                        primary.author_ids = dup.author_ids

                    try:
                        dup.unlink()
                    except Exception:
                        pass

                primary._compute_quantities()
                primary._compute_state()

    @api.model
    def action_merge_all_duplicate_books(self):
        self._auto_merge_duplicate_books()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Book Copies Consolidated'),
                'message': _('All duplicate book cards have been successfully merged into single catalog cards with combined copies.'),
                'type': 'success',
                'sticky': False,
            }
        }


