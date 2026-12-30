"""Offline checks for the locked study and its read-only browser."""
import json
import unittest
from collections import defaultdict, Counter
from app import app
from .analysis import official_replay, scores
from .selector import choose
from .experiment import DIR, POLICIES, cases, library, load, prepare, schedule


class Paired(unittest.TestCase):
    def test_selector_boundaries(self):
        for q in ['Compare', 'format', 'input', 'prepare and apply selected bytes']:
            self.assertEqual(choose(q,library(),'context'),(None,[]))
        self.assertEqual(choose('prepare and apply',[{'lesson':'unknown'}],'context'),(None,[]))
        self.assertEqual(choose('selected bytes',library(),'context')[0],library()[1])
        with self.assertRaises(ValueError):
            choose('input',library(),'unknown')

    def test_crossover(self):
        blocks=defaultdict(list)
        for key,row,docs,system,raw,info in schedule():
            q,repeat,method=key.split('_')
            payload=json.loads(raw)
            self.assertIn(set(payload),[{'question','documents'},{'question','documents','lesson'}])
            self.assertEqual(prepare(dict(row,answer='hidden',target='hidden'),docs,method),(system,raw,info))
            payload.pop('lesson',None)
            blocks[q,repeat].append((method,system,payload,info['skill']))
        self.assertEqual(len(blocks),24)
        orders=Counter()
        for (q,n),group in blocks.items():
            self.assertEqual(sorted(x[0] for x in group),sorted(POLICIES))
            self.assertTrue(all(g[1:]==group[0][1:] for g in group))
            self.assertEqual(group,blocks[q,'1' if n=='2' else '2'][::-1])
            orders[tuple(g[0] for g in group)]+=1
        self.assertEqual(sorted(orders.values()),[4]*6)

    def test_historical_prompts(self):
        rows=official_replay()
        self.assertEqual(sum(r['input_delta'] for r in rows),75)
        self.assertEqual(sum(r['extra'] for r in rows),69)
        self.assertEqual([r['id'] for r in rows if r['same_input']],['H02'])
        self.assertTrue(all(not r['context'] and r['same_text']==r['original'] for r in rows))

    def test_summary(self):
        d=scores()
        self.assertEqual(d,load(DIR/'summary.json'))
        self.assertEqual([d['selection'][k]['counts']['exact'] for k in POLICIES],[5,4,11])
        self.assertEqual(d['selection']['context']['rows'][9]['got'],'scope')

    def test_external_coverage(self):
        d=load(DIR/'summary.json')['exploratory']
        self.assertEqual([row['id'] for row in d['dev']['hits']['context']],['B02','B36'])
        self.assertEqual(d['independent']['hits']['context'],[])
        self.assertEqual([len(d[k]['hits']['legacy']) for k in ('dev','independent')],[17,9])

    def test_complete_experiment(self):
        from .experiment import audit
        from .review import details
        import csv
        log=audit()
        grades=load(DIR/'grades.json')
        summary=load(DIR/'summary.json')
        derived=details(log,grades)
        self.assertEqual(derived,load(DIR/'diagnostics.json'))
        self.assertEqual(derived['total_attempts'],72)
        self.assertEqual(sum(x['nanousd'] for x in log),541756800)
        self.assertEqual(sum(x['usage']['total'] for x in log),115864)
        with (DIR/'A1125525.csv').open() as f:
            sheet=list(csv.DictReader(f))
        self.assertEqual(len(sheet),72)
        self.assertTrue(all(not row[key] for row in sheet for key in row if key.startswith('human_') or key=='reviewer'))
        self.assertEqual({r['case']+'_'+r['round']+'_'+r['policy']:r['answer'] for r in sheet},
                         {r['key']:r['text'] for r in log})
        self.assertEqual({k[:3] for k,g in grades.items() if not g['correct']},set(derived['failures']))
        for m in POLICIES:
            stat=summary['answers'][m]
            self.assertEqual((stat['correct'],stat['grounded'],stat['both'],stat['tie']),(16,12,6,20))
            self.assertEqual(derived['methods'][m]['correct_rejections'],4)

    def test_compare(self):
        # The paired report is verified offline. It is not a route in the final product.
        self.assertEqual(app.test_client().get('/ask/results/compare').status_code,303)
        from flask import Flask
        from .views import compare
        from study.web import qa
        import reading
        from lab_views import cited_segments
        archive=Flask('app')
        archive.register_blueprint(qa)
        archive.add_template_filter(cited_segments)
        archive.jinja_env.globals["source_link"]=reading.source_link
        archive.add_url_rule('/', 'home', app.view_functions['home'])
        archive.add_url_rule('/documents/<int:doc_id>','document',app.view_functions['document'])
        archive.add_url_rule('/ask/results/compare','compare',compare)
        client=archive.test_client()
        url='/ask/results/compare?'
        for q in [f'{s}0{i}' for s in 'AH' for i in range(1,5)]+[r['id'] for r in cases()]:
            r=client.get(url+'q='+q)
            self.assertEqual(r.status_code,200)
            page=r.get_data(as_text=True)
            self.assertEqual(page.count('<article>'),3)
            self.assertIn('aria-current="page" title=',page)
            if q.startswith('P') and 'answers' not in load(DIR/'summary.json'):
                self.assertNotIn('class="bill"',page)
            else:
                self.assertEqual(page.count('class="bill"'),3)
        for arg in ['source=unknown','q=P99','round=0','q=../../']:
            self.assertEqual(client.get(url+arg).status_code,404)
        self.assertEqual(client.post(url).status_code,405)


if __name__=='__main__':
    unittest.main()
