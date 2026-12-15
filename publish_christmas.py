"""Publish a fixed Christmas Movies row in the existing Home Favorites addon."""
import argparse, os, math, tempfile
from pathlib import Path
from publish_home import read, write, fetch_movie, needs, PAGE

CHRISTMAS = [
  [
    "771",
    "Home Alone",
    "1990"
  ],
  [
    "772",
    "Home Alone 2: Lost in New York",
    "1992"
  ],
  [
    "5825",
    "National Lampoon's Christmas Vacation",
    "1989"
  ],
  [
    "8871",
    "How the Grinch Stole Christmas",
    "2000"
  ],
  [
    "10719",
    "Elf",
    "2003"
  ],
  [
    "11395",
    "The Santa Clause",
    "1994"
  ],
  [
    "9279",
    "Jingle All the Way",
    "1996"
  ],
  [
    "850",
    "A Christmas Story",
    "1983"
  ],
  [
    "5255",
    "The Polar Express",
    "2004"
  ],
  [
    "1585",
    "It's a Wonderful Life",
    "1946"
  ],
  [
    "360920",
    "The Grinch",
    "2018"
  ],
  [
    "10437",
    "The Muppet Christmas Carol",
    "1992"
  ],
  [
    "9479",
    "The Nightmare Before Christmas",
    "1993"
  ],
  [
    "508965",
    "Klaus",
    "2019"
  ],
  [
    "527435",
    "The Christmas Chronicles",
    "2018"
  ],
  [
    "9647",
    "Scrooged",
    "1988"
  ],
  [
    "9021",
    "The Santa Clause 2",
    "2002"
  ],
  [
    "562",
    "Die Hard",
    "1988"
  ],
  [
    "10147",
    "Bad Santa",
    "2003"
  ],
  [
    "11881",
    "Miracle on 34th Street",
    "1947"
  ],
  [
    "10510",
    "Miracle on 34th Street",
    "1994"
  ],
  [
    "9745",
    "Jack Frost",
    "1998"
  ],
  [
    "1581",
    "The Holiday",
    "2006"
  ],
  [
    "296100",
    "The Night Before",
    "2015"
  ],
  [
    "508",
    "Love Actually",
    "2003"
  ],
  [
    "12193",
    "Four Christmases",
    "2008"
  ],
  [
    "51052",
    "Arthur Christmas",
    "2011"
  ],
  [
    "899112",
    "Violent Night",
    "2022"
  ],
  [
    "632856",
    "Spirited",
    "2022"
  ],
  [
    "654028",
    "The Christmas Chronicles: Part Two",
    "2020"
  ],
  [
    "384682",
    "Office Christmas Party",
    "2016"
  ],
  [
    "9714",
    "Home Alone 3",
    "1997"
  ],
  [
    "13767",
    "The Santa Clause 3: The Escape Clause",
    "2006"
  ],
  [
    "5994",
    "The Family Man",
    "2000"
  ],
  [
    "927",
    "Gremlins",
    "1984"
  ],
  [
    "845781",
    "Red One",
    "2024"
  ],
  [
    "17979",
    "A Christmas Carol",
    "2009"
  ],
  [
    "26386",
    "Ernest Saves Christmas",
    "1988"
  ],
  [
    "17379",
    "Last Holiday",
    "2006"
  ],
  [
    "454467",
    "Noelle",
    "2019"
  ],
  [
    "802217",
    "8-Bit Christmas",
    "2021"
  ],
  [
    "645757",
    "That Christmas",
    "2024"
  ],
  [
    "622855",
    "Jingle Jangle: A Christmas Journey",
    "2020"
  ],
  [
    "615666",
    "A Boy Called Christmas",
    "2021"
  ],
  [
    "13368",
    "White Christmas",
    "1954"
  ],
  [
    "9043",
    "The Family Stone",
    "2005"
  ],
  [
    "431530",
    "A Bad Moms Christmas",
    "2017"
  ],
  [
    "549053",
    "Last Christmas",
    "2019"
  ],
  [
    "520172",
    "Happiest Season",
    "2020"
  ],
  [
    "840430",
    "The Holdovers",
    "2023"
  ]
]
CATALOG = {'id':'christmas-movies','type':'movie','name':'Christmas Movies','pageSize':PAGE,'extra':[{'name':'skip','isRequired':False}]}

def identity(i,title,year,m):
    # Normalize typographical apostrophes and punctuation for title comparison.
    import re
    norm=lambda s: re.sub(r'[^a-z0-9]+','',s.casefold())
    assert norm(m['name'])==norm(title) and m['releaseInfo']==year,(i,title,year,m.get('name'),m.get('releaseInfo'))
    assert m['type']=='movie' and not needs(m),i
    if i=='771':
        assert m['id']=='tt0099785','Home Alone must resolve to the original 1990 film'

def publish(out,cache_path,fetch=fetch_movie):
    out=Path(out);cache_path=Path(cache_path)
    cache=read(cache_path) if cache_path.exists() else {}
    ids=[x[0] for x in CHRISTMAS]
    assert len(ids)==len(set(ids))==50 and ids[:2]==['771','772']
    items=[]
    for i,title,year in CHRISTMAS:
        m=cache.get(i)
        if m is None or needs(m):
            key=os.environ.get('TMDB_API_KEY')
            if not key:raise RuntimeError('TMDB_API_KEY required to resolve Christmas movies')
            m=fetch(i,key)
            identity(i,title,year,m)
            cache[i]=m
            write(cache_path,cache)
        identity(i,title,year,m)
        items.append(m)
    assert len({m['id'] for m in items})==len(items)
    p=out/'catalog/movie/christmas-movies'
    write(p.with_suffix('.json'),{'metas':items[:PAGE]})
    for start in range(0,(math.ceil(len(items)/PAGE)+1)*PAGE,PAGE):
        write(p/f'skip={start}.json',{'metas':items[start:start+PAGE]})
    assert read(p.with_suffix('.json'))['metas'][0]['id']=='tt0099785'
    assert sum((read(p/f'skip={start}.json')['metas'] for start in range(0,len(items),PAGE)),[])==items
    assert not read(p/f'skip={math.ceil(len(items)/PAGE)*PAGE}.json')['metas']
    manifest=read(out/'manifest.json')
    assert manifest['id']=='com.kevin.nuviohome'
    manifest['catalogs']=[CATALOG]+[c for c in manifest['catalogs'] if c['id']!=CATALOG['id']]
    manifest['version']='1.1.0'
    write(out/'manifest.json',manifest)
    report=read(out/'build-report.json')
    report['rows']={'Christmas Movies':{'pool':50,'displayed':50,'rotation_days':None,'first':'Home Alone (1990)'},**report['rows']}
    write(out/'build-report.json',report)
    print('PASS: 50 Christmas movies; original Home Alone first; existing Home rows preserved')

def self_test():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        existing={'id':'background-shows','type':'series','name':'Background Shows'}
        write(p/'manifest.json',{'id':'com.kevin.nuviohome','version':'1.0.0','catalogs':[existing]})
        write(p/'build-report.json',{'rows':{'Background Shows':{'displayed':60}}})
        cache={i:{'name':title,'releaseInfo':year,'id':'tt0099785' if i=='771' else 'tt'+i,'type':'movie','poster':'fixture','description':'fixture'} for i,title,year in CHRISTMAS}
        write(p/'cache.json',cache)
        publish(p,p/'cache.json')
        assert read(p/'manifest.json')['catalogs']==[CATALOG,existing]
        assert read(p/'build-report.json')['rows']['Background Shows']=={'displayed':60}
        assert len(read(p/'catalog/movie/christmas-movies.json')['metas'])==50

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--output',default='site')
    p.add_argument('--cache',default='.home-cache/christmas.json')
    a=p.parse_args()
    if a.self_test:self_test()
    else:publish(a.output,a.cache)
