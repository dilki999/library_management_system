# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryClass(models.Model):
    _name = 'library.class'
    _description = 'School Class'
    _order = 'grade_id, name'

    name = fields.Char(string='Class Name', required=True)
    grade_id = fields.Many2one(
        'library.grade',
        string='Grade',
        required=True,
        ondelete='cascade',
    )
    section_id = fields.Many2one(
        'library.department',
        string='School Section',
        related='grade_id.section_id',
        store=True,
        readonly=True,
    )
    stream = fields.Selection([
        ('cambridge', 'Cambridge'),
        ('national', 'National'),
        ('pregrade', 'Early Years'),
    ], string='Curriculum', default='cambridge')
    class_teacher_id = fields.Many2one('hr.employee', string='Class Teacher')
    active = fields.Boolean(string='Active', default=True)

    _sql_constraints = [
        ('name_grade_uniq', 'unique(name, grade_id)', 'Class name must be unique per grade!'),
    ]
