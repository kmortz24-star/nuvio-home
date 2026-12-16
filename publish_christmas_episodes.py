"""Experimental Christmas episode collections; catalog and metadata only.
Canonical IMDb series video IDs are preserved. No stream resource is provided.
"""
import json, tempfile, time
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from publish_home import read,write

PREFIX='nuvioxmas:'
SHOWS=[
 ('tt0096697','The Simpsons',[(1,1),(7,11),(9,10),(11,9),(12,8),(13,6),(15,7),(17,9),(18,9),(20,9),(22,8),(23,9),(25,8),(26,9),(28,10),(30,10),(31,10)]),
 ('tt0182576','Family Guy',[(3,16),(9,7),(11,8),(12,8),(13,6),(15,9),(16,9),(18,9),(19,9),(20,10),(22,9)]),
 ('tt0121955','South Park',[(1,9),(2,16),(3,15),(4,17),(6,17),(7,15),(8,14),(18,10),(22,10),(23,10)])
]
CAT={'id':'christmas-episodes','type':'series','name':'Christmas Episodes (Test)','pageSize':50,'extra':[{'name':'skip','isRequired':False}]}
def fetch(imdb):
    for n in range(3):
        try:
            with urlopen('https://v3-cinemeta.strem.io/meta/series/'+imdb+'.json',timeout=25) as r:
                return json.load(r)['meta']
        except (OSError,ValueError,KeyError):
            time.sleep(2**n)
    raise RuntimeError('Unable to retrieve series metadata for '+imdb)
def select(imdb,title,episodes,meta):
    if meta.get('id')!=imdb or meta.get('type')!='series':raise ValueError('Series ID mismatch')
    source={v.get('id'):v for v in meta.get('videos',[])}
    videos=[]
    for season,episode in episodes:
        vid=f'{imdb}:{season}:{episode}'
        v=source.get(vid)
        if not v:raise ValueError('Episode not found: '+vid)
        if v.get('season')!=season or v.get('episode')!=episode:raise ValueError('Episode identity mismatch: '+vid)
        videos.append(dict(v))
    result={k:meta[k] for k in ('poster','background','logo','genres','imdbRating','posterShape') if k in meta}
    result.update(id=PREFIX+imdb,type='series',name=title+' — Christmas Episodes',
      description=f'{len(videos)} selected Christmas episodes, in broadcast order. Experimental episode-only collection.',
      videos=videos)
    return result
def publish(out,loader=fetch):
    out=Path(out); manifest=read(out/'manifest.json')
    cards=[];report={}
    # Build/validate every collection before modifying the existing manifest.
    for imdb,title,episodes in SHOWS:
        m=select(imdb,title,episodes,loader(imdb))
        report[title]={'count':len(m['videos']),'episodes':[{'id':v['id'],'title':v.get('title') or v.get('name')} for v in m['videos']]}
        for name in (m['id']+'.json',m['id'].replace(':','%3A')+'.json'):
            write(out/'meta'/'series'/name,{'meta':m})
        cards.append({k:v for k,v in m.items() if k!='videos'})
    p=out/'catalog'/'series'/'christmas-episodes'
    write(p.with_suffix('.json'),{'metas':cards});write(p/'skip=0.json',{'metas':cards});write(p/'skip=50.json',{'metas':[]})
    manifest['catalogs']=[c for c in manifest['catalogs'] if c['id']!=CAT['id']]+[CAT]
    manifest['resources']=[r for r in manifest['resources'] if not (isinstance(r,dict) and r.get('name')=='meta')]+[{'name':'meta','types':['series'],'idPrefixes':[PREFIX]}]
    audit=read(out/'build-report.json');audit['christmas_episode_test']=report
    write(out/'build-report.json',audit);write(out/'manifest.json',manifest)
    print('Experimental Christmas episode metadata published:',json.dumps(report,ensure_ascii=False))
def self_test():
    def fixture(imdb):
        _,title,eps=next(x for x in SHOWS if x[0]==imdb)
        return {'id':imdb,'type':'series','name':title,'videos':[{'id':f'{imdb}:{s}:{e}','season':s,'episode':e,'title':'Episode'} for s,e in eps]+[{'id':imdb+':99:99','season':99,'episode':99}]}
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);write(p/'manifest.json',{'catalogs':[{'id':'christmas-movies','type':'movie'}],'resources':['catalog']});write(p/'build-report.json',{'rows':{'Christmas Movies':{'displayed':80}}})
        publish(p,fixture)
        assert len(read(p/'catalog/series/christmas-episodes.json')['metas'])==3
        for imdb,title,eps in SHOWS:
            m=read(p/'meta'/'series'/(PREFIX+imdb+'.json'))['meta']
            assert [v['id'] for v in m['videos']]==[f'{imdb}:{s}:{e}' for s,e in eps]
        assert read(p/'manifest.json')['catalogs'][0]['id']=='christmas-movies'
        assert read(p/'build-report.json')['rows']['Christmas Movies']['displayed']==80
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--output',default='site');a=p.parse_args()
    if a.self_test:self_test()
    else:publish(a.output)
