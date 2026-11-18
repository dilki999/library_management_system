# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryAmbition(models.Model):
    _name = 'library.ambition'
    _description = 'Student Career Ambition / Goal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    name = fields.Char(string='Career Ambition / Field', required=True, tracking=True)
    code = fields.Char(string='Ambition Code')
    icon = fields.Char(string='Icon / Emoji', default='')
    description = fields.Text(string='Career Guidance & Description')
    
    category_ids = fields.Many2many(
        'library.category',
        'library_ambition_category_rel',
        'ambition_id',
        'category_id',
        string='Recommended Book Categories',
        tracking=True,
    )
    
    book_ids = fields.Many2many(
        'library.book',
        'library_book_ambition_rel',
        'ambition_id',
        'book_id',
        string='Directly Tagged Books'
    )
    member_ids = fields.One2many('library.member', 'ambition_id', string='Students with this Ambition')
    student_count = fields.Integer(string='Students Count', compute='_compute_stats')
    book_count = fields.Integer(string='Recommended Books Count', compute='_compute_stats')

    @api.depends('member_ids', 'category_ids', 'category_ids.book_ids', 'book_ids')
    def _compute_stats(self):
        for record in self:
            record.student_count = len(record.member_ids)
            cat_ids = record.category_ids.ids
            direct_book_ids = record.book_ids.ids
            domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else [('id', '=', False)]
            record.book_count = self.env['library.book'].search_count(domain)

    def action_view_ambition_books(self):
        self.ensure_one()
        cat_ids = self.category_ids.ids
        direct_book_ids = self.book_ids.ids
        domain = ['|', ('id', 'in', direct_book_ids), ('category_id', 'in', cat_ids)] if (cat_ids or direct_book_ids) else []
        return {
            'name': f"Recommended Books for {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': domain,
            'context': {'default_category_id': cat_ids[0] if cat_ids else False},
        }

    def action_view_ambition_students(self):
        self.ensure_one()
        return {
            'name': f"Students Aspiring: {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.member',
            'view_mode': 'kanban,list,form',
            'domain': [('ambition_id', '=', self.id)],
            'context': {'default_ambition_id': self.id},
        }
