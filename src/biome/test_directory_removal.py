import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import data_store as store


class DirectoryRemovalTests(unittest.TestCase):
    def setUp(self):
        scratch=Path(__file__).parent/'test-tmp';scratch.mkdir(exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.tmp.cleanup)
        self.initial=Path(self.tmp.name)/'.catalog-anchor'
        self.project=store.create_project(self.initial,{'title':'Example','contact':'Old contact','group':'Old lab','email':'old@example.org','request':'Original request'})
        self.root=store.project_catalog(self.initial)[self.project['key']]

    def item(self,kind,name):
        return next(x for x in store.directory(self.initial)[kind] if x['name']==name)

    def payload(self,kind,name,replacement=None):
        data={'kind':kind,'id':self.item(kind,name)['id']}
        if replacement:data['replacement_id']=self.item(kind,replacement)['id']
        data['revision']=store.directory_removal_preview(self.initial,data)['revision']
        return data

    def test_unused_deletion_and_used_requires_replacement(self):
        store.add_directory_item(self.initial,{'kind':'groups','name':'Unused'})
        store.remove_directory_item(self.initial,self.payload('groups','Unused'))
        self.assertNotIn('Unused',[x['name'] for x in store.directory(self.initial)['groups']])
        with self.assertRaisesRegex(ValueError,'remplacement'):
            store.remove_directory_item(self.initial,self.payload('contacts','Old contact'))
        with self.assertRaises(ValueError):
            self.payload('groups','Old lab','Old lab')

    def test_merge_updates_email_and_preserves_history_and_notes(self):
        store.add_directory_item(self.initial,{'kind':'contacts','name':'New contact','email':'new@example.org','group_id':self.item('groups','Old lab')['id']})
        before={p.relative_to(self.root):p.read_bytes() for p in (self.root/'journal').glob('*') if p.is_file()}
        store.remove_directory_item(self.initial,self.payload('contacts','Old contact','New contact'))
        project=store.load(self.root/'biome.json')
        self.assertEqual(project['contact'],'New contact')
        self.assertEqual(project['contact_email'],'new@example.org')
        self.assertEqual(project['contact_id'],self.item('contacts','New contact')['id'])
        self.assertNotIn('Old contact',[x['name'] for x in store.directory(self.initial)['contacts']])
        histories=[store.load(p) for p in (self.root/'records/project-history').glob('*.json')]
        self.assertTrue(any(h['previous']['contact']=='Old contact' for h in histories))
        for relative,raw in before.items():self.assertEqual((self.root/relative).read_bytes(),raw)

    def test_stale_preview_rejected_without_mutation(self):
        store.add_directory_item(self.initial,{'kind':'groups','name':'New lab'})
        data=self.payload('groups','Old lab','New lab')
        store.create_project(self.initial,{'title':'Another','contact':'Other','group':'Old lab','request':'Request'})
        with self.assertRaisesRegex(ValueError,'changé'):store.remove_directory_item(self.initial,data)
        self.assertEqual(store.load(self.root/'biome.json')['group'],'Old lab')

    def test_moves_between_groups_without_changing_project_group(self):
        contact=self.item('contacts','Old contact')
        old=self.item('groups','Old lab')
        new=store.add_directory_item(self.initial,{'kind':'groups','name':'Another lab'})['groups'][-1]
        payload={'kind':'groups','edit_id':new['id'],'name':new['name'],'member_id':contact['id'],
                 'base_member_group_id':old['id']}
        store.add_directory_item(self.initial,payload)
        self.assertEqual(self.item('contacts','Old contact')['group_id'],new['id'])
        self.assertEqual(store.load(self.root/'biome.json')['group_id'],old['id'])
        with self.assertRaisesRegex(ValueError,'a changé'):
            store.add_directory_item(self.initial,payload)
        store.remove_directory_item(self.initial,self.payload('groups','Another lab'))
        self.assertIsNone(self.item('contacts','Old contact')['group_id'])

    def test_legacy_projects_and_previous_memberships_migrate_without_guessing(self):
        record=store.create_project(self.initial,{'title':'Second project','contact':'Old contact','group':'Other lab','request':'Request'})
        store.create_project(self.initial,{'title':'Third project','contact':'Second person','group':'Other lab','request':'Request'})
        store.create_project(self.initial,{'title':'Unknown group','contact':'Second person','group':'[Non renseigné]','request':'Request'})
        records=store.directory(self.initial)
        groups={row['name']:row['id'] for row in records['groups']}
        for person in records['contacts']:
            person.pop('group_id',None)
        directory_file=self.initial.parent/'.biome-directory.json'
        store.write_json(directory_file,records)
        snapshots={key:(root/'biome.json').read_bytes() for key,root in store.project_catalog(self.initial).items()}
        contact=self.item('contacts','Old contact')
        self.assertIsNone(contact['group_id'])
        self.assertEqual(set(contact['group_candidates']),{groups['Old lab'],groups['Other lab']})
        self.assertEqual(self.item('contacts','Second person')['group_id'],groups['Other lab'])
        for key,root in store.project_catalog(self.initial).items():
            self.assertEqual((root/'biome.json').read_bytes(),snapshots[key])
        records=store.directory(self.initial)
        for person in records['contacts']:
            if person['name']=='Old contact':
                person.pop('group_id')
                person['group_ids']=[groups['Other lab']]
        store.write_json(directory_file,records)
        self.assertEqual(self.item('contacts','Old contact')['group_id'],groups['Other lab'])
        self.assertEqual(record['group'],'Other lab')

    def test_group_required_for_new_contact_and_replacement_keeps_primary(self):
        with self.assertRaisesRegex(ValueError,'Choisissez un groupe'):
            store.add_directory_item(self.initial,{'kind':'contacts','name':'New contact'})
        group=self.item('groups','Old lab')
        replacement=store.add_directory_item(self.initial,{'kind':'groups','name':'New lab'})['groups'][-1]
        payload=self.payload('groups','Old lab','New lab')
        store.add_directory_item(self.initial,{'kind':'contacts','name':'New contact','group_id':group['id']})
        with self.assertRaisesRegex(ValueError,'changé'):
            store.remove_directory_item(self.initial,payload)
        store.remove_directory_item(self.initial,self.payload('groups','Old lab','New lab'))
        self.assertEqual(self.item('contacts','Old contact')['group_id'],replacement['id'])
        self.assertEqual(self.item('contacts','New contact')['group_id'],replacement['id'])
        store.remove_directory_item(self.initial,self.payload('contacts','Old contact','New contact'))
        self.assertEqual(self.item('contacts','New contact')['group_id'],replacement['id'])

    def test_project_uses_primary_affiliation_and_preserves_other_users(self):
        old=self.item('contacts','Old contact')
        new_group=store.add_directory_item(self.initial,{'kind':'groups','name':'Other lab'})['groups'][-1]
        new=store.add_directory_item(self.initial,{'kind':'contacts','name':'Other user',
                                     'group_id':new_group['id']})['contacts'][-1]
        item=store.create_project(self.initial,{'title':'Joint project','contact':old['name'],
                                  'group':'Other lab','request':'Request','use_primary_group':True,
                                  'participant_ids':[old['id'],new['id'],new['id']]})
        path=store.project_catalog(self.initial)[item['key']]
        self.assertEqual(item['group'],'Old lab')
        self.assertEqual(item['participants'],[{'id':new['id'],'name':new['name']}])
        store.add_directory_item(self.initial,{'kind':'contacts','name':'Renamed user','edit_id':new['id']})
        saved=store.load(path/'biome.json')
        self.assertEqual(saved['participants'][0]['name'],'Renamed user')
        store.remove_directory_item(self.initial,self.payload('contacts','Renamed user','Old contact'))
        saved=store.load(path/'biome.json')
        self.assertEqual(saved['contact'],'Old contact')
        self.assertEqual(saved['group'],'Old lab')
        self.assertEqual(saved['participants'],[])

    def test_legacy_name_matching_and_interrupted_operation_recovery(self):
        project=store.load(self.root/'biome.json');project.pop('group_id',None);store.write_json(self.root/'biome.json',project)
        store.add_directory_item(self.initial,{'kind':'groups','name':'New lab'})
        data=self.payload('groups','Old lab','New lab')
        with patch('data_store.update_project_info',side_effect=OSError('Interrupted')):
            with self.assertRaises(OSError):store.remove_directory_item(self.initial,data)
        store.recover_directory(self.initial);store.recover_directory(self.initial)
        self.assertEqual(store.load(self.root/'biome.json')['group'],'New lab')
        self.assertNotIn('Old lab',[x['name'] for x in store.directory(self.initial)['groups']])
        self.assertEqual(len(store.directory(self.initial)['history']),1)


if __name__=='__main__':unittest.main()
