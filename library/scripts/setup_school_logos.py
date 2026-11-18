import sys
import base64
import os
sys.path.insert(0, '.')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', 'odoo.conf'])
registry = Registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    img_dir = os.path.join('odoo', 'custom_adons', 'my_custom_module', 'library', 'static', 'src', 'img')
    
    # Mapping of university/school search queries to logo file names
    logo_map = [
        # 1. NSBM Green University
        (['NSBM', 'Green University'], 'nsbm_logo.png', 'NSBM Green University', 'NSBM', 'university'),
        # 2. University of Peradeniya
        (['Peradeniya', 'UOP'], 'peradeniya_logo.png', 'University of Peradeniya', 'UOP', 'university'),
        # 3. SLIIT
        (['SLIIT', 'Sri Lanka Institute of Information Technology'], 'sliit_logo.png', 'SLIIT (Sri Lanka Institute of Information Technology)', 'SLIIT', 'university'),
        # 4. NIBM - The City University
        (['NIBM', 'National Institute of Business Management', 'City University'], 'nibm_logo.png', 'NIBM - The City University', 'NIBM', 'university'),
        # 5. CINEC Campus
        (['CINEC', 'Colombo International Nautical'], 'cinec_logo.png', 'CINEC Campus', 'CINEC', 'university'),
        # 6. Informatics Institute of Technology (IIT Campus)
        (['Informatics Institute of Technology', 'Informatics Institute'], 'iit_logo.png', 'Informatics Institute of Technology (IIT Campus)', 'IIT', 'university'),
        # 7. Horizon Campus
        (['Horizon', 'Knowledge City Malabe'], 'horizon_logo.png', 'Horizon Campus', 'HORIZON', 'university'),
        # 8. ILMA International Girls' School
        (['ILMA'], 'ilma_logo.png', "ILMA International Girls' School", 'ILMA', 'private_school'),
        # 9. Polymath College / Campus
        (['Polymath'], 'polymath_logo.png', 'Polymath College', 'POLY', 'private_school'),
        # 10. Lyceum International School
        (['Lyceum'], 'lyceum_logo.png', 'Lyceum International School', 'LIS', 'private_school'),
        # 11. Gateway College
        (['Gateway'], 'gateway_logo.png', 'Gateway College', 'GC', 'private_school'),
        # 12. Sussex College Network
        (['Sussex'], 'sussex_logo.png', 'Sussex College Network', 'SUS', 'private_school'),
        # 13. Leeds International School
        (['Leeds'], 'leeds_logo.png', 'Leeds International School', 'LEEDS', 'private_school'),
        # 14. Visakha Vidyalaya Colombo
        (['Visakha'], 'visakha_logo.png', 'Visakha Vidyalaya Colombo', 'VV', 'school'),
        # 15. Ananda College Colombo
        (['Ananda'], 'ananda_logo.png', 'Ananda College Colombo', 'AC', 'school'),
        # 16. University of Colombo
        (['University of Colombo'], 'uoc_logo.png', 'University of Colombo', 'UOC', 'university'),
        # 17. Royal College
        (['Royal College'], 'royal_logo.png', 'Royal College', 'RC', 'school'),
        # 18. Musaeus College
        (['Musaeus College'], 'musaeus_logo.png', 'Musaeus College', 'MC', 'private_school'),
    ]
    
    for search_terms, filename, default_name, code, inst_type in logo_map:
        filepath = os.path.join(img_dir, filename)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            continue
            
        with open(filepath, 'rb') as f:
            img_data = base64.b64encode(f.read())
            
        domain = ['|'] * (len(search_terms) - 1)
        for term in search_terms:
            domain.append(('name', 'ilike', term))
            
        schools = env['library.school'].search(domain)
        if not schools:
            # Create if doesn't exist
            new_sch = env['library.school'].create({
                'name': default_name,
                'code': code,
                'institution_type': inst_type,
                'image': img_data,
            })
            print(f"Created & set logo for: {new_sch.name} (ID: {new_sch.id})")
        else:
            for sch in schools:
                sch.write({
                    'image': img_data,
                    'institution_type': inst_type,
                })
                print(f"Updated logo for: {sch.name} (ID: {sch.id})")
                
    cr.commit()
    print("All university and school logos updated successfully!")
