import sys
sys.path.insert(0, r'C:\Odoo\odoo-19')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', r'C:\Odoo\odoo-19\odoo.conf'])
registry = Registry('ilma_dev')

# The 6 ILMA School Sections:
ILMA_SECTIONS = [
    {
        'xml_id': 'dept_school_early_years',
        'name': 'Early Years',
        'code': 'pre_grade',
        'old_codes': ['EYFS', 'pre_grade'],
        'access': 'junior_only',
        'unit': 'junior',
        'head': 'Early Childhood Coordinator',
        'desc': 'Early Years Section: Nursery, Pre-Grade (Ages 3 - 4). Early childhood development, play-based learning, and foundational social skills.',
        'grades': ['Playgroup', 'Nursery', 'Pre-Grade', 'LKG', 'UKG', 'Kindergarten']
    },
    {
        'xml_id': 'dept_school_primary',
        'name': 'Lower Primary',
        'code': 'lower_primary',
        'old_codes': ['LPRIM', 'PRIM', 'lower_primary'],
        'access': 'junior_only',
        'unit': 'junior',
        'head': 'Lower Primary Section Head',
        'desc': 'Lower Primary Section: Year 1, Year 2, and Year 3 (Ages 5 - 7). Foundational literacy and numeracy.',
        'grades': ['Grade 1', 'Grade 2', 'Grade 3', 'Year 1', 'Year 2', 'Year 3']
    },
    {
        'xml_id': 'dept_school_upper_primary',
        'name': 'Upper Primary',
        'code': 'upper_primary',
        'old_codes': ['UPRIM', 'upper_primary'],
        'access': 'junior_only',
        'unit': 'junior',
        'head': 'Upper Primary Section Head',
        'desc': 'Upper Primary Section: Year 4 and Year 5 (Ages 8 - 9). Subject introduction and independent study skills.',
        'grades': ['Grade 4', 'Grade 5', 'Year 4', 'Year 5']
    },
    {
        'xml_id': 'dept_school_middle',
        'name': 'Middle School',
        'code': 'middle',
        'old_codes': ['MID', 'middle'],
        'access': 'both',
        'unit': 'senior',
        'head': 'Middle School Section Head',
        'desc': 'Middle School Section: Year 6, Year 7, and Year 8 (Ages 10 - 12). Secondary curriculum preparation and broad subject exploration.',
        'grades': ['Grade 6', 'Grade 7', 'Grade 8', 'Year 6', 'Year 7', 'Year 8']
    },
    {
        'xml_id': 'dept_school_upper_secondary',
        'name': 'Senior',
        'code': 'senior',
        'old_codes': ['USEC', 'senior'],
        'access': 'both',
        'unit': 'senior',
        'head': 'Senior Section Head',
        'desc': 'Senior Section: Year 9, Year 10, and Year 11 / O/L Section (Ages 13 - 15). Ordinary Level examination preparation.',
        'grades': ['Grade 9', 'Grade 10', 'Grade 11', 'Year 9', 'Year 10', 'Year 11']
    },
    {
        'xml_id': 'dept_school_senior',
        'name': 'Post Senior',
        'code': 'post_senior',
        'old_codes': ['SSEC', 'post_senior'],
        'access': 'both',
        'unit': 'senior',
        'head': 'Post Senior Section Head',
        'desc': 'Post Senior Section: Year 12 and Year 13 / A/L Section (Ages 16 - 18). Advanced Level specialized academic streams.',
        'grades': ['Grade 12', 'Grade 13', 'Year 12', 'Year 13']
    },
]

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    Dept = env['library.department']
    Grade = env['library.grade']
    ModelData = env['ir.model.data']
    
    print("=== Syncing ILMA School Sections to Library ===")
    
    for s in ILMA_SECTIONS:
        # Search by xml_id or code or name
        dept = False
        data_rec = ModelData.search([('module', '=', 'library'), ('name', '=', s['xml_id'])], limit=1)
        if data_rec and data_rec.res_id:
            dept = Dept.browse(data_rec.res_id).exists()
            
        if not dept:
            dept = Dept.search([
                ('institution_type', '=', 'school'),
                '|', ('code', 'in', s['old_codes']),
                ('name', 'ilike', s['name'])
            ], limit=1)
            
        vals = {
            'name': s['name'],
            'code': s['code'],
            'institution_type': 'school',
            'library_unit_access': s['access'],
            'library_unit': s['unit'],
            'head_person': s['head'],
            'description': s['desc'],
            'active': True,
        }
        
        if dept:
            dept.write(vals)
            print(f"Updated Section: {dept.name} [Code: {dept.code}] (id={dept.id})")
        else:
            dept = Dept.create(vals)
            print(f"Created Section: {dept.name} [Code: {dept.code}] (id={dept.id})")
            
        # Ensure ir.model.data entry
        if not data_rec:
            ModelData.create({
                'module': 'library',
                'name': s['xml_id'],
                'model': 'library.department',
                'res_id': dept.id,
                'noupdate': True,
            })
            
        # Link grades
        for g_name in s['grades']:
            gr = Grade.search([('name', '=', g_name)], limit=1)
            if gr:
                gr.write({'section_id': dept.id})
                print(f"  Linked Grade '{gr.name}' -> Section '{dept.name}'")

    cr.commit()
    print("\nILMA School Sections synced successfully!")
