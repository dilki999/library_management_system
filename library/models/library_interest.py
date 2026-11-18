# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryInterest(models.Model):
    _name = 'library.interest'
    _description = 'Student Reading Interest & Hobby'
    _order = 'name asc'

    name = fields.Char(string='Interest / Hobby Name', required=True, translate=True)
    code = fields.Char(string='Code', copy=False)
    icon = fields.Char(string='Icon / Emoji', default='', help='Icon or Emoji representing this interest (e.g. , , , )')
    description = fields.Text(string='Description & Overview')
    
    grade_level = fields.Selection([
        ('all', 'All Grades (Grade 1 - 13)'),
        ('primary', 'Primary (Grade 1 - 5)'),
        ('junior', 'Junior Secondary (Grade 6 - 9)'),
        ('senior', 'Senior Secondary (Grade 10 - 13)'),
    ], string='Target Grade Level', default='all', help='Recommended age/grade group for this interest area')
    
    category_ids = fields.Many2many(
        'library.category',
        'library_interest_category_rel',
        'interest_id',
        'category_id',
        string='Linked Book Categories',
        help='Existing library categories matching this hobby/interest'
    )
    
    book_ids = fields.Many2many(
        'library.book',
        'library_book_interest_rel',
        'interest_id',
        'book_id',
        string='Tagged Books'
    )
    
    member_ids = fields.Many2many(
        'library.member',
        'library_member_interest_rel',
        'interest_id',
        'member_id',
        string='Interested Students'
    )
    
    book_count = fields.Integer(string='Matching Books', compute='_compute_stats')
    student_count = fields.Integer(string='Interested Students Count', compute='_compute_stats')
    
    @api.depends('category_ids', 'book_ids', 'member_ids')
    def _compute_stats(self):
        for rec in self:
            rec.student_count = len(rec.member_ids)
            # Find books directly tagged OR books in linked categories
            cat_ids = rec.category_ids.ids
            direct_book_ids = rec.book_ids.ids
            domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else [('id', '=', False)]
            rec.book_count = self.env['library.book'].search_count(domain)

    def action_view_matching_books(self):
        self.ensure_one()
        cat_ids = self.category_ids.ids
        direct_book_ids = self.book_ids.ids
        domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else [('id', '=', False)]
        return {
            'name': f"Books for {self.icon or ''} {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {
                'default_category_id': cat_ids[0] if cat_ids else False,
                'search_default_available': 1,
            }
        }

    def action_view_students(self):
        self.ensure_one()
        return {
            'name': f"Students Interested in {self.icon or ''} {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': [('id', 'in', self.member_ids.ids)],
        }
