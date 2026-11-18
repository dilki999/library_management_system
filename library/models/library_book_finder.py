# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryBookFinder(models.TransientModel):
    _name = 'library.book.finder'
    _description = 'Interactive Grade, Ambition & Interest Book Finder'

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
    ]

    grade = fields.Selection(
        GRADE_SELECTION,
        string='1. Select Grade',
        required=True,
        default='Grade 1',
    )
    
    class_section = fields.Selection([
        ('A', 'Class A'),
        ('B', 'Class B'),
        ('C', 'Class C'),
        ('D', 'Class D'),
    ], string='Class Section', default=False)
    
    member_id = fields.Many2one(
        'library.member',
        string='2. Select Student ID / Student',
        help='Select student by Student ID (e.g. GRA-1-A-001), Card No or Name'
    )
    
    student_id_number = fields.Char(related='member_id.student_id_number', string='Student ID', readonly=True)
    member_card_no = fields.Char(related='member_id.member_number', string='Library Card', readonly=True)
    member_ambition_name = fields.Char(related='member_id.ambition_id.name', string='Career Ambition', readonly=True)
    member_state = fields.Selection(related='member_id.state', string='Student Status', readonly=True)
    
    ambition_id = fields.Many2one(
        'library.ambition',
        string='3. Career Ambition / Goal (e.g. Influencer, Player, Doctor...)',
        help='Filter books inspiring this career path or dream goal'
    )
    
    interest_id = fields.Many2one(
        'library.interest',
        string='4. Hobby / Reading Interest Area',
        help='Filter books matching student hobby, sport, vlogging, art, science or fiction'
    )
    
    category_id = fields.Many2one(
        'library.category',
        string='Library Category (Optional)',
        help='Optionally filter by standard library inventory category'
    )
    
    only_available = fields.Boolean(string='Only In-Stock Books', default=True)
    search_keyword = fields.Char(string='Search Keyword / Title / ISBN')
    
    matching_book_ids = fields.Many2many(
        'library.book',
        'library_book_finder_rel',
        'finder_id',
        'book_id',
        string='Matching Books',
        compute='_compute_matching_books',
        readonly=False
    )
    
    selected_book_id = fields.Many2one(
        'library.book',
        string='Selected Book to Issue'
    )
    
    result_count = fields.Integer(string='Found Books', compute='_compute_result_count')

    @api.onchange('grade', 'class_section')
    def _onchange_grade_section(self):
        domain = []
        if self.grade:
            domain.append(('grade', '=', self.grade))
        if self.class_section:
            domain.append(('class_section', '=', self.class_section))
        
        if self.member_id and self.member_id.grade != self.grade:
            self.member_id = False
            
        return {'domain': {'member_id': domain}}

    @api.onchange('member_id')
    def _onchange_member(self):
        if self.member_id:
            if not self.grade or self.grade != self.member_id.grade:
                self.grade = self.member_id.grade
            if self.member_id.class_section:
                self.class_section = self.member_id.class_section
            if self.member_id.ambition_id:
                self.ambition_id = self.member_id.ambition_id.id
            if self.member_id.interest_ids:
                self.interest_id = self.member_id.interest_ids[0].id

    @api.depends('grade', 'ambition_id', 'interest_id', 'category_id', 'only_available', 'search_keyword')
    def _compute_matching_books(self):
        for rec in self:
            domain = []
            if rec.only_available:
                domain.append(('available_qty', '>', 0))
            if rec.category_id:
                domain.append(('category_id', '=', rec.category_id.id))
            
            # Match Ambition (direct book tag or linked category)
            if rec.ambition_id:
                amb_cat_ids = rec.ambition_id.category_ids.ids
                amb_book_ids = rec.ambition_id.book_ids.ids
                amb_domain = []
                if amb_cat_ids and amb_book_ids:
                    amb_domain = ['|', ('id', 'in', amb_book_ids), ('category_id', 'in', amb_cat_ids)]
                elif amb_cat_ids:
                    amb_domain = [('category_id', 'in', amb_cat_ids)]
                elif amb_book_ids:
                    amb_domain = [('id', 'in', amb_book_ids)]
                if amb_domain:
                    domain.extend(amb_domain)
                    
            # Match Interest (direct book tag or linked category)
            if rec.interest_id:
                int_cat_ids = rec.interest_id.category_ids.ids
                int_book_ids = rec.interest_id.book_ids.ids
                int_domain = []
                if int_cat_ids and int_book_ids:
                    int_domain = ['|', ('id', 'in', int_book_ids), ('category_id', 'in', int_cat_ids)]
                elif int_cat_ids:
                    int_domain = [('category_id', 'in', int_cat_ids)]
                elif int_book_ids:
                    int_domain = [('id', 'in', int_book_ids)]
                if int_domain:
                    domain.extend(int_domain)
                    
            if rec.search_keyword:
                domain.extend(['|', '|',
                               ('name', 'ilike', rec.search_keyword),
                               ('isbn', 'ilike', rec.search_keyword),
                               ('author_display', 'ilike', rec.search_keyword)])
            
            books = self.env['library.book'].search(domain, limit=50)
            rec.matching_book_ids = [(6, 0, books.ids)]

    @api.depends('matching_book_ids')
    def _compute_result_count(self):
        for rec in self:
            rec.result_count = len(rec.matching_book_ids)

    def action_issue_book(self):
        self.ensure_one()
        book_id = self.selected_book_id.id if self.selected_book_id else (self.matching_book_ids[0].id if self.matching_book_ids else False)
        return {
            'name': 'Issue Book (Circulation)',
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_member_id': self.member_id.id if self.member_id else False,
                'default_borrow_grade': self.grade if self.grade else False,
                'default_borrow_class_section': self.class_section if self.class_section else False,
                'default_book_id': book_id,
                'default_filter_interest_id': self.interest_id.id if self.interest_id else False,
            }
        }
