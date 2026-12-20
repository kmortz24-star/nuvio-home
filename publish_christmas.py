"""Publish a fixed Christmas Movies row in the existing Home Favorites addon."""
import argparse, os, math, tempfile, json, re, time, unicodedata
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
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

# Original approved Saturday Recess family Christmas import, excluding the TV series.
RECESS = [
  [
    "tt0099785",
    "Home Alone",
    "1990"
  ],
  [
    "tt0104431",
    "Home Alone 2: Lost in New York",
    "1992"
  ],
  [
    "tt0097958",
    "National Lampoon's Christmas Vacation",
    "1989"
  ],
  [
    "tt0170016",
    "How the Grinch Stole Christmas",
    "2000"
  ],
  [
    "tt0319343",
    "Elf",
    "2003"
  ],
  [
    "tt0085334",
    "A Christmas Story",
    "1983"
  ],
  [
    "tt0060345",
    "How the Grinch Stole Christmas!",
    "1966"
  ],
  [
    "tt2709692",
    "The Grinch",
    "2018"
  ],
  [
    "tt0058536",
    "Rudolph the Red-Nosed Reindeer",
    "1964"
  ],
  [
    "tt0111070",
    "The Santa Clause",
    "1994"
  ],
  [
    "tt0304669",
    "The Santa Clause 2",
    "2002"
  ],
  [
    "tt0452681",
    "The Santa Clause 3",
    "2006"
  ],
  [
    "tt0064349",
    "Frosty the Snowman",
    "1969"
  ],
  [
    "tt0134661",
    "Frosty's Winter Wonderland",
    "1976"
  ],
  [
    "tt0106973",
    "Frosty Returns",
    "1992"
  ],
  [
    "tt0059026",
    "A Charlie Brown Christmas",
    "1965"
  ],
  [
    "tt0302596",
    "A Garfield Christmas",
    "1987"
  ],
  [
    "tt1146433",
    "A Chipmunk Christmas",
    "1981"
  ],
  [
    "tt0338348",
    "The Polar Express",
    "2004"
  ],
  [
    "tt0038650",
    "It's a Wonderful Life",
    "1946"
  ],
  [
    "tt0116705",
    "Jingle All the Way",
    "1996"
  ],
  [
    "tt0107688",
    "The Nightmare Before Christmas",
    "1993"
  ],
  [
    "tt14948432",
    "Red One",
    "2024"
  ],
  [
    "tt0066327",
    "Santa Claus Is Comin' to Town",
    "1970"
  ],
  [
    "tt0072424",
    "The Year Without a Santa Claus",
    "1974"
  ],
  [
    "tt0141109",
    "Jack Frost",
    "1998"
  ],
  [
    "tt0098115",
    "Prancer",
    "1989"
  ],
  [
    "tt0208654",
    "'Twas the Night Before Christmas",
    "1974"
  ],
  [
    "tt0104940",
    "The Muppet Christmas Carol",
    "1992"
  ],
  [
    "tt0110527",
    "Miracle on 34th Street",
    "1994"
  ],
  [
    "tt2990140",
    "The Christmas Chronicles",
    "2018"
  ],
  [
    "tt11057644",
    "The Christmas Chronicles 2",
    "2020"
  ],
  [
    "tt0095107",
    "Ernest Saves Christmas",
    "1988"
  ],
  [
    "tt4729430",
    "Klaus",
    "2019"
  ],
  [
    "tt0085936",
    "Mickey's Christmas Carol",
    "1983"
  ],
  [
    "tt0123179",
    "Mister Magoo's Christmas Carol",
    "1962"
  ],
  [
    "tt1430607",
    "Arthur Christmas",
    "2011"
  ],
  [
    "tt1067106",
    "A Christmas Carol",
    "2009"
  ],
  [
    "tt0047673",
    "White Christmas",
    "1954"
  ],
  [
    "tt0096061",
    "Scrooged",
    "1988"
  ],
  [
    "tt0897387",
    "Shrek the Halls",
    "2007"
  ],
  [
    "tt0251282",
    "A Muppet Family Christmas",
    "1987"
  ],
  [
    "tt0075988",
    "Emmet Otter's Jug-Band Christmas",
    "1977"
  ],
  [
    "tt0099263",
    "The Christmas Toy",
    "1986"
  ],
  [
    "tt0486583",
    "Fred Claus",
    "2007"
  ],
  [
    "tt0089961",
    "Santa Claus: The Movie",
    "1985"
  ],
  [
    "tt0388419",
    "Christmas with the Kranks",
    "2004"
  ],
  [
    "tt0790604",
    "Deck the Halls",
    "2006"
  ],
  [
    "tt0101301",
    "All I Want for Christmas",
    "1991"
  ],
  [
    "tt0238414",
    "Mickey's Once Upon a Christmas",
    "1999"
  ],
  [
    "tt0220159",
    "Winnie the Pooh and Christmas Too",
    "1991"
  ],
  [
    "tt0424279",
    "Mickey's Twice Upon a Christmas",
    "2004"
  ],
  [
    "tt0193163",
    "A Flintstone Christmas",
    "1977"
  ],
  [
    "tt1474311",
    "Prep & Landing",
    "2009"
  ],
  [
    "tt2069885",
    "Prep & Landing: Naughty vs. Nice",
    "2011"
  ],
  [
    "tt0199161",
    "Yogi's First Christmas",
    "1980"
  ],
  [
    "tt5097410",
    "Noelle",
    "2019"
  ],
  [
    "tt7736496",
    "Jingle Jangle: A Christmas Journey",
    "2020"
  ],
  [
    "tt0155753",
    "I'll Be Home for Christmas",
    "1998"
  ],
  [
    "tt0079828",
    "Rudolph and Frosty's Christmas in July",
    "1979"
  ],
  [
    "tt0063230",
    "The Little Drummer Boy",
    "1968"
  ],
  [
    "tt11540284",
    "8-Bit Christmas",
    "2021"
  ],
  [
    "tt10187208",
    "A Boy Called Christmas",
    "2021"
  ],
  [
    "tt14855468",
    "That Christmas",
    "2024"
  ],
  [
    "tt2347285",
    "The Best Christmas Pageant Ever",
    "2024"
  ],
  [
    "tt0089731",
    "One Magic Christmas",
    "1985"
  ],
  [
    "tt5452780",
    "Olaf's Frozen Adventure",
    "2017"
  ],
  [
    "tt2100546",
    "Ice Age: A Mammoth Christmas",
    "2011"
  ],
  [
    "tt1702433",
    "Kung Fu Panda Holiday",
    "2010"
  ],
  [
    "tt1526300",
    "Merry Madagascar",
    "2009"
  ],
  [
    "tt0084701",
    "The Snowman",
    "1982"
  ],
  [
    "tt0227173",
    "Olive, the Other Reindeer",
    "1999"
  ],
  [
    "tt0488147",
    "The Legend of Frosty the Snowman",
    "2005"
  ],
  [
    "tt4587656",
    "The Star",
    "2017"
  ],
  [
    "tt5523010",
    "The Nutcracker and the Four Realms",
    "2018"
  ],
  [
    "tt13623136",
    "The Guardians of the Galaxy Holiday Special",
    "2022"
  ]
]
# Exact aliases for TV specials and shortened source titles.
ALIASES = {
 "tt0302596":["A Garfield Christmas Special"],
 "tt1146433":["Alvin and the Chipmunks: A Chipmunk Christmas"],
 "tt0089961":["Santa Claus"],
 "tt0452681":["The Santa Clause 3: The Escape Clause"],
 "tt11057644":["The Christmas Chronicles: Part Two"],
 "tt0208654":["Twas the Night Before Christmas"],
 "tt13623136":["The Guardians of the Galaxy Holiday Special"],
}
# Extra adult Christmas candidates recovered from the earlier discussion.
EXTRAS = [
 ("Bad Santa 2","2016"),("A Very Harold & Kumar Christmas","2011"),
 ("The Ref","1994"),("Trapped in Paradise","1994"),("Trading Places","1983"),
 ("Fatman","2020"),
 ("The Naughty Nine","2023"),
 ("Serendipity","2001"),("The Man Who Invented Christmas","2017"),
 ("A Pink Christmas","1978"),("A Very Special Family Guy Freakin\' Christmas","2001")
]
# Horror titles are deliberately kept at the end of the shared Christmas row.
HORROR = [
    ("Krampus", "2015"),
    ("Better Watch Out", "2016"),
    ("Terrifier 3", "2024"),
    ("Black Christmas", "1974"),
    ("Gremlins", "1984"),
    ("A Christmas Horror Story", "2015"),
    ("Rare Exports: A Christmas Tale", "2010"),
    ("Dead End", "2003"),
    ("The Advent Calendar", "2021"),
    ("The Sacrifice Game", "2023"),
    ("Christmas Bloody Christmas", "2022"),
    ("It's a Wonderful Knife", "2023"),
    ("The Lodge", "2019"),
    ("The Children", "2008"),
    ("Anna and the Apocalypse", "2017"),
    ("Red Snow", "2021"),
    ("Inside", "2007"),
    ("Silent Night", "2012"),
    ("P2", "2007"),
    ("I Trapped the Devil", "2019"),
]

def norm(s):
    return re.sub(r'[^a-z0-9]+','',unicodedata.normalize('NFKD',s.casefold()).encode('ascii','ignore').decode())
def year_ok(expected,actual,imdb):
    return actual==expected or (imdb=='tt0106973' and actual in ('1992','1993'))
def title_ok(title,actual,imdb):
    return norm(actual) in {norm(x) for x in [title]+ALIASES.get(imdb,[])}
def request(path,key,**params):
    url='https://api.themoviedb.org/3/'+path+'?'+urlencode({'api_key':key,'language':'en-US',**params})
    for n in range(3):
        try:
            with urlopen(url,timeout=25) as resp:return json.load(resp)
        except HTTPError as e:
            if e.code in (401,403):raise RuntimeError('TMDB authentication failed') from None
            if e.code==404:return {}
            time.sleep(min(30,int(e.headers.get('Retry-After','2'))) if e.headers.get('Retry-After','2').isdigit() else 2**n)
        except (OSError,ValueError):time.sleep(2**n)
    raise RuntimeError('TMDB lookup failed: '+path)
def resolve_special(imdb,title,year,key):
    candidates=[]
    if imdb:
        candidates=request('find/'+imdb,key,external_source='imdb_id').get('movie_results',[])
    def matches(m):
        return title_ok(title,m.get('title',''),imdb) and year_ok(year,(m.get('release_date') or '')[:4],imdb)
    choices=[m for m in candidates if matches(m)]
    if not choices:
        for name in [title]+ALIASES.get(imdb,[]):
            q=request('search/movie',key,query=name,year=year).get('results',[])
            choices.extend(m for m in q if matches(m))
    unique={str(m['id']):m for m in choices}
    if len(unique)!=1:return None,'no unique title/year match'
    i=next(iter(unique))
    try:m=fetch_movie(i,key)
    except RuntimeError as e:
        if '401' in str(e) or '403' in str(e):raise
        return None,'incomplete movie metadata'
    if not title_ok(title,m.get('name',''),imdb) or not year_ok(year,m.get('releaseInfo',''),imdb):
        return None,'metadata identity mismatch'
    return m,None

def expand(items,cache,cache_path,resolve=resolve_special):
    seen={m['id'] for m in items}
    seen_names={(norm(m['name']),m['releaseInfo']) for m in items}
    restored=[]; unresolved=[]
    for imdb,title,year in RECESS+[(None,t,y) for t,y in EXTRAS+HORROR]:
        if imdb in seen or (norm(title),year) in seen_names:continue
        ck='special:'+str(imdb or norm(title)+year)
        m=cache.get(ck)
        if m is None or needs(m):
            key=os.environ.get('TMDB_API_KEY','')
            if not key:raise RuntimeError('TMDB_API_KEY required for Christmas expansion')
            m,reason=resolve(imdb,title,year,key)
            if m is None:
                unresolved.append({'title':title,'year':year,'imdb':imdb,'reason':reason});continue
            cache[ck]=m;write(cache_path,cache)
        if needs(m) or not title_ok(title,m.get('name',''),imdb) or not year_ok(year,m.get('releaseInfo',''),imdb):
            unresolved.append({'title':title,'year':year,'imdb':imdb,'reason':'cached identity mismatch'});continue
        if m['id'] in seen or (norm(m['name']),m['releaseInfo']) in seen_names:continue
        seen.add(m['id']);seen_names.add((norm(m['name']),m['releaseInfo']));restored.append(m)
    # Restore the approved nostalgic classics near the front, without a display cap.
    # Every resolved movie appears in pagination, including beyond the first 50.
    combined=items+restored
    priorities=['tt0099785','tt0104431','tt0097958','tt0170016','tt0319343',
                'tt0060345','tt0058536','tt0064349','tt0059026','tt0085334',
                'tt0066327','tt0072424','tt0302596','tt1146433']
    # Group all three Santa Clause films at the first film's original position.
    santa=['tt0111070','tt0304669','tt0452681']
    priorities += santa
    byid={m['id']:m for m in combined}
    front=[byid[i] for i in priorities if i in byid]
    used={m['id'] for m in front}
    ordered=front+[m for m in combined if m['id'] not in used]
    horror_rank={(norm(title),year):i for i,(title,year) in enumerate(HORROR)}
    def horror_key(m):return (norm(m['name']),m['releaseInfo'])
    regular=[m for m in ordered if horror_key(m) not in horror_rank]
    horror=sorted((m for m in ordered if horror_key(m) in horror_rank),key=lambda m:horror_rank[horror_key(m)])
    return regular+horror,restored,unresolved

def publish(out,cache_path,fetch=fetch_movie,resolve=resolve_special):
    out=Path(out);cache_path=Path(cache_path)
    cache=read(cache_path) if cache_path.exists() else {}
    ids=[x[0] for x in CHRISTMAS]
    assert len(ids)==len(set(ids)) and ids[:2]==['771','772']  # Original seed, not a catalog size cap.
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
    items,restored,unresolved=expand(items,cache,cache_path,resolve)
    assert len({m['id'] for m in items})==len(items)
    assert len(items)==len(CHRISTMAS)+len(restored)
    ranks={(norm(t),y):i for i,(t,y) in enumerate(HORROR)}
    horror_positions=[i for i,m in enumerate(items) if (norm(m['name']),m['releaseInfo']) in ranks]
    assert horror_positions==list(range(len(items)-len(horror_positions),len(items))), 'Horror titles must form the final block'
    assert [ranks[(norm(items[i]['name']),items[i]['releaseInfo'])] for i in horror_positions]==sorted(ranks[(norm(items[i]['name']),items[i]['releaseInfo'])] for i in horror_positions)
    santa=['tt0111070','tt0304669','tt0452681']
    pos=[m['id'] for m in items].index(santa[0])
    assert [m['id'] for m in items[pos:pos+3]]==santa,'Santa Clause trilogy must be consecutive'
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
    manifest['version']='1.2.4'
    write(out/'manifest.json',manifest)
    report=read(out/'build-report.json')
    report['rows']={'Christmas Movies':{'pool':len(items),'displayed':len(items),'rotation_days':None,'first':'Home Alone (1990)','restored':[m['name'] for m in restored],'unresolved':unresolved},**report['rows']}
    write(out/'build-report.json',report)
    print(f'PASS: {len(items)} Christmas movies; {len(restored)} restored; {len(unresolved)} unresolved; original Home Alone first')
    print(json.dumps(report['rows']['Christmas Movies'],ensure_ascii=False,indent=2))

def self_test():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        existing={'id':'background-shows','type':'series','name':'Background Shows'}
        write(p/'manifest.json',{'id':'com.kevin.nuviohome','version':'1.0.0','catalogs':[existing]})
        write(p/'build-report.json',{'rows':{'Background Shows':{'displayed':60}}})
        cache={i:{'name':title,'releaseInfo':year,'id':{'771':'tt0099785','11395':'tt0111070','9021':'tt0304669','13767':'tt0452681'}.get(i,'tt'+i),'type':'movie','poster':'fixture','description':'fixture'} for i,title,year in CHRISTMAS}
        write(p/'cache.json',cache)
        # Fixture expansion without network access; exercise duplicates and unresolved entries.
        def fake_resolve(imdb,title,year,key):
            if (title,year)==('Krampus','2015'):return {'name':title,'releaseInfo':year,'id':'tt3850590','type':'movie','poster':'fixture','description':'fixture'},None
            if imdb=='tt0060345':return {'name':title,'releaseInfo':year,'id':imdb,'type':'movie','poster':'fixture','description':'fixture'},None
            return None,'fixture unresolved'
        previous=os.environ.get('TMDB_API_KEY')
        os.environ['TMDB_API_KEY']='fixture'
        try:publish(p,p/'cache.json',resolve=fake_resolve)
        finally:
            if previous is None:os.environ.pop('TMDB_API_KEY',None)
            else:os.environ['TMDB_API_KEY']=previous
        assert read(p/'build-report.json')['rows']['Christmas Movies']['displayed']==52
        assert 'tt0060345' in [m['id'] for m in read(p/'catalog/movie/christmas-movies.json')['metas']]
        assert read(p/'manifest.json')['catalogs']==[CATALOG,existing]
        assert read(p/'build-report.json')['rows']['Background Shows']=={'displayed':60}
        assert len(read(p/'catalog/movie/christmas-movies.json')['metas'])==PAGE
        tail=read(p/'catalog/movie/christmas-movies/skip=50.json')['metas']
        assert [m['name'] for m in tail]==['Krampus','Gremlins']
        assert not read(p/'catalog/movie/christmas-movies/skip=100.json')['metas']

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--output',default='site')
    p.add_argument('--cache',default='.home-cache/christmas.json')
    a=p.parse_args()
    if a.self_test:self_test()
    else:publish(a.output,a.cache)
