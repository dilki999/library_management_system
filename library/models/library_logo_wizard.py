# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class LibraryLogoWizard(models.TransientModel):
    _name = 'library.logo.wizard'
    _description = 'Upload / Change Institution Logo'

    school_id = fields.Many2one('library.school', string='Target Institution')
    institution_name = fields.Char(string='Institution / School Name', required=True)
    institution_logo = fields.Image(string='Institution Logo / Crest', max_width=1024, max_height=1024)
    update_company_logo = fields.Boolean(
        string='Also update main Odoo Company Logo',
        default=True,
        help='If checked, this logo will also be set as your main Odoo Company Logo so it appears in standard reports and navigation.'
    )

    def action_save_logo(self):
        self.ensure_one()
        sch = self.school_id
        if not sch or not sch.exists():
            default_sch_id = self.env['ir.config_parameter'].sudo().get_param('library.default_school_id')
            if default_sch_id and default_sch_id.isdigit():
                sch = self.env['library.school'].browse(int(default_sch_id))
            if not sch or not sch.exists():
                sch = self.env['library.school'].search([('name', 'ilike', 'ILMA')], limit=1) or self.env['library.school'].search([], limit=1)

        if not sch:
            sch = self.env['library.school'].create({
                'name': self.institution_name or "ILMA International Girls' School",
                'image': self.institution_logo or False,
                'institution_type': 'private_school',
                'active': True,
            })
        else:
            vals = {'image': self.institution_logo or False}
            if self.institution_name:
                vals['name'] = self.institution_name
            sch.sudo().write(vals)

        # Update system configuration parameters
        ICP = self.env['ir.config_parameter'].sudo()
        ICP.set_param('library.default_school_id', str(sch.id))
        if self.institution_name:
            ICP.set_param('library.school_name', self.institution_name)

        # Synchronize main company logo if requested
        if self.update_company_logo:
            self.env.company.sudo().write({
                'logo': self.institution_logo or False,
            })

        # Reload client so changes reflect immediately on dashboard
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }
