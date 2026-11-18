# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryDegreeProgram(models.Model):
    _name = 'library.degree.program'
    _description = 'University Degree Program'
    _order = 'university_id asc, department_id asc, name asc'

    name = fields.Char(string='Degree Program Name', required=True, index=True)
    code = fields.Char(string='Code', index=True)
    university_id = fields.Many2one(
        'library.school',
        string='University',
        domain="[('institution_type', 'in', ('university', 'institute'))]",
        required=True,
        ondelete='cascade',
        index=True
    )
    department_id = fields.Many2one(
        'library.department',
        string='Faculty',
        domain="[('institution_type', '=', 'university')]",
        ondelete='set null',
        index=True
    )
    degree_level = fields.Selection([
        ('undergraduate', 'Undergraduate (BSc / BBA / BEng / LLB / MBBS)'),
        ('postgraduate', 'Postgraduate (MSc / MBA / MPhil)'),
        ('doctorate', 'Doctorate (PhD / DBA)'),
        ('diploma', 'Higher Diploma / Foundation'),
    ], string='Degree Level', default='undergraduate', required=True)
    duration_years = fields.Float(string='Duration (Years)', default=4.0)
    description = fields.Text(string='Description / Specialization Tracks')
    active = fields.Boolean(string='Active', default=True)

    def name_get(self):
        result = []
        for rec in self:
            name = rec.name
            if rec.code:
                name = f"[{rec.code}] {name}"
            result.append((rec.id, name))
        return result
