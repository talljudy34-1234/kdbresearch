"""Collect public headline metadata and daily Yahoo Finance history. No private notes."""
import json,datetime as dt,hashlib,re,concurrent.futures,urllib.parse,urllib.request,xml.etree.ElementTree as ET,email.utils,pathlib,math
ROOT=pathlib.Path(__file__).parent/'site'/'data'; ROOT.mkdir(parents=True,exist_ok=True); OUT=ROOT/'feed.json'
QUERIES={'산업은행':'산업은행 OR KDB OR 국민성장펀드','정책금융':'정책금융 OR 기업구조조정 OR 기업금융 OR 산업재편','은행·자본시장':'은행채 OR 회사채 OR 증권사 OR 생산적 금융 OR 금융위원회','증시·금리·환율':'코스피 OR 미국 증시 OR 기준금리 OR 원달러 환율','철강·비철':'철강 OR 철광석 OR 구리 가격 OR 강관','반도체·AI':'반도체 OR AI 데이터센터 OR 전력망','자동차·이차전지':'자동차 수출 OR 이차전지 OR 전기차','건설·부동산':'건설업 OR 부동산 PF OR 미분양','에너지':'국제유가 OR WTI OR 브렌트유 OR 천연가스','식품·농산물':'곡물 가격 OR 밀 가격 OR 식품 수출'}
# Daily closes: proxies explicitly named, no fabricated industry spot prices.
TICKERS={'^KS11':['KOSPI','증시','pt','증시·금리·환율'],'^KQ11':['KOSDAQ','증시','pt','증시·금리·환율'],'^GSPC':['S&P 500','증시','pt','증시·금리·환율'],'^IXIC':['NASDAQ','증시','pt','증시·금리·환율'],'^N225':['Nikkei 225','증시','pt','증시·금리·환율'],'KRW=X':['USD/KRW','금리·환율','KRW/USD','증시·금리·환율'],'^TNX':['미국 10년 국채금리','금리·환율','%','증시·금리·환율'],'DX-Y.NYB':['달러 인덱스','금리·환율','pt','증시·금리·환율'],'CL=F':['WTI 선물','원자재','USD/bbl','에너지'],'BZ=F':['Brent 선물','원자재','USD/bbl','에너지'],'NG=F':['천연가스 선물','원자재','USD/MMBtu','에너지'],'GC=F':['금 선물','원자재','USD/oz','증시·금리·환율'],'HG=F':['구리 선물 (COMEX)','원자재','USD/lb','철강·비철'],'ZW=F':['밀 선물','원자재','US cents/bu','식품·농산물'],'ZC=F':['옥수수 선물','원자재','US cents/bu','식품·농산물'],'ZS=F':['대두 선물','원자재','US cents/bu','식품·농산물'],'SLX':['철강 ETF (미국 상장)','산업 ETF','USD','철강·비철'],'SOXX':['반도체 ETF','산업 ETF','USD','반도체·AI'],'LIT':['리튬·배터리 ETF','산업 ETF','USD','자동차·이차전지'],'CARZ':['자동차 ETF','산업 ETF','USD','자동차·이차전지'],'XLF':['금융 ETF','산업 ETF','USD','은행·자본시장'],'KBE':['은행 ETF','산업 ETF','USD','은행·자본시장'],'ITB':['주택건설 ETF','산업 ETF','USD','건설·부동산'],'XLE':['에너지 ETF','산업 ETF','USD','에너지'],'XLP':['필수소비재 ETF','산업 ETF','USD','식품·농산물']}
# Title-only editorial rules: discard routine notices, retain substantive finance news.
NOTICE = re.compile(r'^[\s\[【(]*(?:부고|인사|동정|화촉|결혼|訃告|인사발령)(?=[\s\]】):·]|$)|(?:장인상|장모상|부친상|모친상|빙부상|빙모상|시부상|시모상|조부상|조모상|별세|발인|부음|부고)(?=[\s,·)\]】:\-]|$)')
SUBSTANTIVE = re.compile(r'금융지원|자금지원|대출|투자|출자|보증|펀드|구조조정|사업재편|인수합병|M&A|매각|수주|공급계약|정책|규제|실적|영업이익|신용등급|자금조달|채권|유동성|건전성|상환|부실|관세|수출|설비|생산성|공급망|금리|환율|물가|수급|전망|전략|리스크|위험|자본확충|배당|자사주|공시|상장|증자|감자|합병|회생|파산|원자재|원유|재고|금융협약|지원금|\d+\s*(?:억|조)\s*원', re.I)
CEREMONY = re.compile(r'봉사활동|사회공헌|성금 전달|연탄 나눔|김장 나눔|헌혈|기념식|창립기념|체육대회|수상 영예|시상식|캠페인|홍보대사|이웃돕기|임직원.*(?:봉사|기부)|개소식|기념 행사|업무협약|협약식|MOU', re.I)
PERSONNEL = re.compile(r'승진|인사발령|인사이동|보직인사|전보 인사|신임.*(?:지점장|부서장)|임원 인사')
PRICE_ONLY = re.compile(r'\[특징주\]|\[마감시황\]|52주 신고가|장중.*(?:급등|급락)|오늘의 상한가|시간외 상한가|주가.*(?:급등|급락|상승|하락)')
def useful_title(title):
 title=title.strip()
 if not title or NOTICE.search(title):return False
 # Policy leadership changes and consequential agreements should remain visible.
 if re.search(r'총재|금융위원장|산업은행\s*(?:회장|행장)|산은\s*(?:회장|행장)',title) and re.search(r'선임|임명|내정|취임|사임|사퇴',title):return True
 if (CEREMONY.search(title) or PERSONNEL.search(title) or PRICE_ONLY.search(title)) and not SUBSTANTIVE.search(title):return False
 return True

def title_key(article):
 # Merge only identical normalized headlines, not loosely related stories.
 title=article.get('title',''); source=article.get('source','')
 if source and title.endswith(' - '+source):title=title[:-len(source)-3]
 return re.sub(r'[^\w]','',title.casefold()) or article['id']

def deduplicate(rows):
 seen={}; result=[]
 for a in rows:
  k=title_key(a)
  if k in seen:
   old=seen[k];old['categories']=sorted(set(old.get('categories',[])+a.get('categories',[])))
  else:
   seen[k]=a;result.append(a)
 return result

def get(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 KDB-Study/1.0'})
 with urllib.request.urlopen(req,timeout=25) as r:return r.read()
def news(cat,q):
 url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':'('+q+') when:7d','hl':'ko','gl':'KR','ceid':'KR:ko'})
 root=ET.fromstring(get(url)); out=[]
 for x in root.findall('./channel/item'):
  title=x.findtext('title','').strip(); link=x.findtext('link',''); source=x.findtext('source',''); guid=x.findtext('guid') or link
  if not useful_title(title) or not link.startswith('https://'):continue
  try: published=email.utils.parsedate_to_datetime(x.findtext('pubDate')).astimezone(dt.timezone.utc).isoformat()
  except Exception: continue
  # Normalize title + source for duplicate syndications within search groups.
  clean=re.sub(r'\s+',' ',title).strip(); ident=hashlib.sha256(guid.encode()).hexdigest()[:24]
  out.append(dict(id=ident,title=clean,url=link,source=source,published=published,categories=[cat]))
 return out
def market(symbol,meta):
 import yfinance as yf
 h=yf.Ticker(symbol).history(period='1y',interval='1d',auto_adjust=False,timeout=20)
 points=[[str(d.date()),round(float(v),5)] for d,v in h['Close'].items() if math.isfinite(float(v))]
 if len(points)<2:raise ValueError('no history')
 return dict(symbol=symbol,name=meta[0],group=meta[1],unit=meta[2],category=meta[3],points=points,updated=dt.datetime.now(dt.timezone.utc).isoformat())
def main():
 try: old=json.loads(OUT.read_text())
 except Exception:old={}
 articles={x['id']:x for x in old.get('articles',[])}; series=old.get('series',{}); errors=[]; ok=0; now=dt.datetime.now(dt.timezone.utc)
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
  futures={ex.submit(news,k,v):('news',k) for k,v in QUERIES.items()}
  futures.update({ex.submit(market,k,v):('market',k) for k,v in TICKERS.items()})
  for f in concurrent.futures.as_completed(futures):
   typ,k=futures[f]
   try:
    result=f.result();ok+=1
    if typ=='market':series[k]=result
    else:
     for a in result:
      existing=articles.get(a['id']);a['categories']=sorted(set(a['categories']+(existing or {}).get('categories',[])));articles[a['id']]=a
   except Exception as e:errors.append(f'{typ}: {k}: {type(e).__name__}')
 # retain 180 days; personal saved articles independently retained locally.
 recent=[a for a in articles.values() if useful_title(a.get('title','')) and a['published']>=(now-dt.timedelta(days=180)).isoformat()];recent.sort(key=lambda a:a['published'],reverse=True)
 recent=deduplicate(recent)
 out=dict(updated=now.isoformat(),last_success=now.isoformat() if ok else old.get('last_success'),articles=recent[:18000],series=series,errors=errors,success=ok,total=len(QUERIES)+len(TICKERS))
 tmp=OUT.with_suffix('.tmp');tmp.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(OUT);print(f'{ok}/{out["total"]} feeds; {len(recent)} articles; {len(errors)} errors')
if __name__=='__main__':main()
