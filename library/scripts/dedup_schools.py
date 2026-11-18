import sys, base64, os
sys.path.insert(0, '.')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', 'odoo.conf'])
registry = Registry('DATABASE')
img_dir = os.path.join('odoo', 'custom_adons', 'my_custom_module', 'library', 'static', 'src', 'img')

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # 1. Handle NIBM duplicates: merge ID 22 into ID 23
    nibm_old = env['library.school'].search([('name', '=', 'National institute of business management')])
    nibm_new = env['library.school'].search([('name', '=', 'NIBM - The City University')])
    if nibm_old and nibm_new:
        env['library.member'].search([('school_id', 'in', nibm_old.ids)]).write({'school_id': nibm_new[0].id})
        env['library.borrow'].search([('borrow_school_id', 'in', nibm_old.ids)]).write({'borrow_school_id': nibm_new[0].id})
        nibm_old.unlink()
        print('Merged and deleted duplicate NIBM')
        
    # 2. Handle XML vs manual duplicate cleanup:
    all_schools = env['library.school'].search([])
    grouped = {}
    for s in all_schools:
        norm_name = s.name.strip().lower()
        grouped.setdefault(norm_name, []).append(s)
        
    for norm_name, records in grouped.items():
        if len(records) > 1:
            print(f'Duplicate found for {norm_name}: {[r.id for r in records]}')
            with_img = [r for r in records if r.image]
            if with_img:
                canonical = with_img[0]
                duplicates = [r for r in records if r.id != canonical.id]
            else:
                canonical = records[0]
                duplicates = records[1:]
                
            for dup in duplicates:
                imd = env['ir.model.data'].search([('model', '=', 'library.school'), ('res_id', '=', dup.id)])
                if imd:
                    canon_imd = env['ir.model.data'].search([('model', '=', 'library.school'), ('res_id', '=', canonical.id)])
                    if not canon_imd:
                        imd.write({'res_id': canonical.id})
                        print(f'Transferred XML ID {imd.name} to canonical {canonical.id}')
                    else:
                        imd.unlink()
                env['library.member'].search([('school_id', '=', dup.id)]).write({'school_id': canonical.id})
                env['library.borrow'].search([('borrow_school_id', '=', dup.id)]).write({'borrow_school_id': canonical.id})
                dup_id = dup.id
                dup.unlink()
                print(f'Deleted duplicate school record ID: {dup_id}')

    # 3. Ensure all logos are accurately applied to canonical records
    logo_map = [
        # Universities
        ('NSBM Green University', 'nsbm_logo.png', 'NSBM', 'university'),
        ('University of Peradeniya', 'peradeniya_logo.png', 'UOP', 'university'),
        ('SLIIT (Sri Lanka Institute of Information Technology)', 'sliit_logo.png', 'SLIIT', 'university'),
        ('NIBM - The City University', 'nibm_logo.png', 'NIBM', 'university'),
        ('CINEC Campus', 'cinec_logo.png', 'CINEC', 'university'),
        ('Informatics Institute of Technology (IIT Campus)', 'iit_logo.png', 'IIT', 'university'),
        ('Horizon Campus', 'horizon_logo.png', 'HORIZON', 'university'),
        ('University of Colombo', 'uoc_logo.png', 'UOC', 'university'),
        # Schools
        ("ILMA International Girls' School", 'ilma_logo.png', 'ILMA', 'private_school'),
        ('Polymath College', 'polymath_logo.png', 'POLY', 'private_school'),
        ('Lyceum International School', 'lyceum_logo.png', 'LIS', 'private_school'),
        ('Gateway College', 'gateway_logo.png', 'GC', 'private_school'),
        ('Sussex College Network', 'sussex_logo.png', 'SUS', 'private_school'),
        ('Leeds International School', 'leeds_logo.png', 'LEEDS', 'private_school'),
        ('Visakha Vidyalaya Colombo', 'visakha_logo.png', 'VV', 'school'),
        ('Ananda College Colombo', 'ananda_logo.png', 'AC', 'school'),
        ('Royal College', 'royal_logo.png', 'RC', 'school'),
        ('Musaeus College', 'musaeus_logo.png', 'MC', 'private_school'),
    ]

    for name, filename, code, inst_type in logo_map:
        sch = env['library.school'].search([('name', '=', name)], limit=1)
        filepath = os.path.join(img_dir, filename)
        img_b64 = False
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                img_b64 = base64.b64encode(f.read())
        if not sch:
            sch = env['library.school'].create({
                'name': name,
                'code': code,
                'institution_type': inst_type,
                'image': img_b64,
            })
            print(f'Created: {sch.name}')
        else:
            vals = {'institution_type': inst_type, 'code': code}
            if img_b64:
                vals['image'] = img_b64
            sch.write(vals)
            print(f'Verified: {sch.name} (ID: {sch.id}, Has Image: {bool(sch.image)})')

    cr.commit()

# Final list
with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    print('\n--- ALL CURRENT SCHOOLS (NO DUPLICATES) ---')
    for s in env['library.school'].search([], order='institution_type, name'):
        print(f'[{s.institution_type}] {s.name} (ID: {s.id}, Has Logo: {bool(s.image)})')
