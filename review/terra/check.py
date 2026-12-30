import json
from app import app
from study.explore import prepare,verify
def run():
    c=app.test_client()
    assert c.get('/').status_code==200
    assert c.post('/ask/recommend').status_code==400
    assert prepare([dict(kind='query',words=['private'],pages=[-2,9999])]) is None
    events=[dict(kind='query',words=['private@example.org','packet','diagram','secret'],pages=[280,78,168],raw='secret',source='PRIVATE')]
    data=prepare(events)
    body=json.dumps(data)
    assert 'secret' not in body.lower() and 'private@example.org' not in body and 'PRIVATE' not in body
    assert data['recent_first'][0]['topics']==['diagram','packet']
    assert data['documents'][0]['id']=='D280'
    quote=3
    candidate=dict(title='封包圖能看到哪些欄位？',question='Which fields are shown in the Wireshark Packet Diagram pane?',quote=quote,id='D280')
    with app.test_request_context('/'):
        assert verify(json.dumps([candidate]),data)[0]['page']==280
        for bad in [dict(quote='not a verbatim quotation of the source'),dict(id='D999'),dict(question='What is the history of Zenmap in German?')]:
            assert not verify(json.dumps([{**candidate,**bad}]),data)
    print('OK: protected route, safe topics, valid source, invalid quote, mismatched ranking and unknown page')
if __name__=='__main__':run()
