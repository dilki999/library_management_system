import sys
sys.path.insert(0, '.')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', 'odoo.conf'])
registry = Registry('DATABASE')
with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # 1. Categories requested by user for E-Library
    e_cats_data = [
        ('E-Books', 'EBOOK', 'electronic', 'Digital electronic books, PDF guides, and e-readers'),
        ('Audio Books', 'AUDIOBOOK', 'electronic', 'Narration and audio storybooks for students'),
        ('E-Journals', 'EJOURNAL', 'electronic', 'Peer-reviewed academic e-journals and research papers'),
        ('E-Magazines', 'EMAG', 'electronic', 'Digital periodicals, science, and nature magazines'),
        ('E-Newspapers', 'ENEWS', 'electronic', 'Digital daily newspapers and gazettes archive'),
        ('Digital Maps', 'DMAP', 'electronic', 'Geographical and topographical digital interactive maps'),
        ('Audio', 'AUDIO', 'electronic', 'Audio lessons, recitations, drama, and spoken language tracks'),
        ('Educational Videos', 'DOCVID', 'electronic', 'Science experiments and educational documentary videos'),
        ('Digital Past Papers', 'DPP', 'electronic', 'Digital PDF past papers and model exam papers'),
    ]
    
    cat_map = {}
    for name, code, col_type, desc in e_cats_data:
        cat = env['library.category'].search([('name', '=ilike', name)], limit=1)
        if not cat:
            cat = env['library.category'].create({
                'name': name,
                'code': code,
                'collection_type': col_type,
                'description': desc,
            })
            print('Created category:', cat.name)
        else:
            cat.write({
                'name': name,
                'code': code,
                'collection_type': col_type,
            })
            print('Updated category:', cat.name)
        cat_map[name] = cat

    # 2. Update existing electronic books to match their proper categories
    b_audio_cd1 = env['library.book'].search([('name', 'ilike', 'English Listening')], limit=1)
    if b_audio_cd1 and 'Audio' in cat_map:
        b_audio_cd1.write({'category_id': cat_map['Audio'].id, 'item_type': 'cd', 'collection_type': 'electronic'})
        
    b_audio_cd2 = env['library.book'].search([('name', 'ilike', 'Sinhala Literature Poetry')], limit=1)
    if b_audio_cd2 and 'Audio' in cat_map:
        b_audio_cd2.write({'category_id': cat_map['Audio'].id, 'item_type': 'cd', 'collection_type': 'electronic'})

    b_dvd1 = env['library.book'].search([('name', 'ilike', 'National Geographic')], limit=1)
    if b_dvd1 and 'Educational Videos' in cat_map:
        b_dvd1.write({'category_id': cat_map['Educational Videos'].id, 'item_type': 'dvd', 'collection_type': 'electronic'})

    b_dvd2 = env['library.book'].search([('name', 'ilike', 'Science Laboratory Practicals')], limit=1)
    if b_dvd2 and 'Educational Videos' in cat_map:
        b_dvd2.write({'category_id': cat_map['Educational Videos'].id, 'item_type': 'dvd', 'collection_type': 'electronic'})

    # 3. Create sample items for other E-Library categories if not existing
    sample_items = [
        {
            'name': 'Cambridge IGCSE Biology Digital E-Book (Full Edition)',
            'collection_type': 'electronic',
            'item_type': 'ebook',
            'category_id': cat_map['E-Books'].id,
            'isbn': 'EBK-BIO-IGCSE-01',
            'book_price': 1800.0,
            'total_qty': 15,
            'available_qty': 15,
            'language': 'english',
            'description': '<p>Comprehensive digital textbook covering the Cambridge IGCSE Biology syllabus.</p>',
        },
        {
            'name': 'Advanced Level Pure Mathematics Revision E-Book',
            'collection_type': 'electronic',
            'item_type': 'ebook',
            'category_id': cat_map['E-Books'].id,
            'isbn': 'EBK-AL-MATH-02',
            'book_price': 1500.0,
            'total_qty': 20,
            'available_qty': 20,
            'language': 'english',
            'description': '<p>Digital e-book for G.C.E. Advanced Level mathematics students with formula sheets.</p>',
        },
        {
            'name': 'Harry Potter and The Philosophers Stone - Narration Audiobook',
            'collection_type': 'electronic',
            'item_type': 'audiobook',
            'category_id': cat_map['Audio Books'].id,
            'isbn': 'ABK-HP-01',
            'book_price': 2200.0,
            'total_qty': 10,
            'available_qty': 10,
            'language': 'english',
            'description': '<p>Full unabridged audiobook narration of Harry Potter Book 1.</p>',
        },
        {
            'name': 'Sri Lanka Journal of Educational Research and Technology (Vol. 12)',
            'collection_type': 'electronic',
            'item_type': 'ejournal',
            'category_id': cat_map['E-Journals'].id,
            'isbn': 'EJRN-SL-EDU-12',
            'book_price': 1200.0,
            'total_qty': 25,
            'available_qty': 25,
            'language': 'english',
            'description': '<p>Peer-reviewed academic e-journal on pedagogy and educational innovation.</p>',
        },
        {
            'name': 'National Geographic World Discoveries E-Magazine (Sept 2026)',
            'collection_type': 'electronic',
            'item_type': 'emagazine',
            'category_id': cat_map['E-Magazines'].id,
            'isbn': 'EMAG-NATGEO-2026',
            'book_price': 850.0,
            'total_qty': 30,
            'available_qty': 30,
            'language': 'english',
            'description': '<p>High-resolution digital interactive magazine covering wildlife, geography, and astronomy.</p>',
        },
        {
            'name': 'Daily News and Observer Archive Digital Edition',
            'collection_type': 'electronic',
            'item_type': 'enewspaper',
            'category_id': cat_map['E-Newspapers'].id,
            'isbn': 'ENEWS-ARCHIVE-01',
            'book_price': 500.0,
            'total_qty': 50,
            'available_qty': 50,
            'language': 'english',
            'description': '<p>Digital searchable PDF newspaper editions.</p>',
        },
        {
            'name': 'Interactive Digital Topographical and Geological Map of Sri Lanka',
            'collection_type': 'electronic',
            'item_type': 'digital_map',
            'category_id': cat_map['Digital Maps'].id,
            'isbn': 'DMAP-SL-TOPO-01',
            'book_price': 1400.0,
            'total_qty': 20,
            'available_qty': 20,
            'language': 'english',
            'description': '<p>High-definition vector digital maps for geography and environmental studies.</p>',
        },
    ]

    for item in sample_items:
        existing = env['library.book'].search([('isbn', '=', item['isbn'])], limit=1)
        if not existing:
            created = env['library.book'].create(item)
            print('Created e-item:', created.name, '| Cat:', created.category_id.name)
        else:
            existing.write(item)
            print('Updated e-item:', existing.name, '| Cat:', existing.category_id.name)

    cr.commit()
    print('ALL E-LIBRARY CATEGORIES AND ITEMS CONFIGURED SUCCESSFULLY!')
