from pathlib import Path
import json,re,html
P=Path('/home/user/shobdokosh-android/app/src/main/assets/index.html')
s=P.read_text()
a=s.index('const SYNONYMS = ');z=s.index('/*==================== APP')
payload={}
for line in s[a:z].splitlines():
 m=re.match(r'\s*(?:const )?(\w+) = (.*)[,;]$',line)
 if m:payload[m[1]]=json.loads(m[2])
D=json.load(open('/home/user/build/exams_db.json'))
qs=[]
for num,rows in D.items():
 if not num.isdigit():continue
 for row in rows:
  if row['s']!='Bangla' or not row['a'] or len(row['o'])!=4:continue
  if not re.search('সমার্থক|বিপরীত|পরিভাষা|পারিভাষিক|এক কথায়|এককথায়',row['q']):continue
  if num=='44' and 'অগ্নি' not in row['q']:continue
  cat='বিবিধ'
  for word in ['সমার্থক','বিপরীত','পরিভাষা','এক কথায়','এককথায়']:
   if word in row['q']:cat=word;break
  qs.append(dict(num=int(num),q=row['q'],o=row['o'],a=row['a'],cat=cat,source='পূর্বে সংরক্ষিত বিসিএস প্রশ্নসংকলন',sourceUrl='',status='সংরক্ষিত উৎস; মূল প্রশ্নপত্র দিয়ে পুনঃযাচাই প্রস্তাবিত'))
primary=json.load(open('/home/user/build/primary-parsed.json'))
# Only reviewed vocabulary/grammar items, excluding faulty or ambiguous solutions on source page.
for idx in [1,6,12,14,16,17,19,22,28,31,32,38,42,50,51,56,58,60,67]:
 row=primary[idx];o=[f'{"কখগঘ"[i]}) {v}' for i,v in enumerate(row['o'])]
 qs.append(dict(num='primary2023',q=row['q'],o=o,a=o[row['idx']],cat='শব্দ ও ব্যাকরণ',source='W3classroom · ২০২৩ প্রথম ধাপ; তারিখ: The Daily Campus',sourceUrl='https://www.w3classroom.com/2025/11/primary-assistant-teacher-2023-1st-phase.html',status='প্রকাশিত সমাধান মিলিয়ে নির্বাচিত; সরকারি answer key নয়'))
url='https://dailyshikkha.com/17th-ntrca-exam-question-solution/'
for q,ans,cat in [
 ('‘প্রথিত’ শব্দের অর্থ কী?','বিখ্যাত','শব্দার্থ'),
 ('কোন বানানটি শুদ্ধ?','উপর্যুক্ত','শুদ্ধ বানান'),
 ('‘Invoice’ এর বাংলা পরিভাষা কী?','চালান','পরিভাষা'),
 ('‘প্রত্যাবর্তন’ শব্দের সন্ধি-বিচ্ছেদ কী?','প্রতি + আবর্তন','সন্ধি'),
 ('পৃথিবীর সমার্থক শব্দ কী?','অবনী','সমার্থক'),
 ('‘কর্মে অতিশয় তৎপর’ এক কথায় কী হবে?','ত্বরিৎকর্মা','এককথায়'),
 ('‘যা বলা হবে’ এর বাক্য সংকোচন কী?','বক্তব্য','এককথায়'),
 ('‘রজক’ এর স্ত্রীবাচক শব্দ কী?','রজকিনী','ব্যাকরণ')]:
 qs.append(dict(num='ntrca17',q=q,o=[],a=ans,cat=cat,source='Daily Shikkha · ১৭তম নিবন্ধন স্কুল পর্যায়',sourceUrl=url,status='প্রকাশিত উত্তর; মূল বিকল্প অনুপস্থিত বলে Q&A, MCQ নয়'))
# Clearly separate archived items from freshly source-checked items.
archived=[q for q in qs if isinstance(q['num'],int)]
qs=[q for q in qs if not isinstance(q['num'],int)]
# Keep archived bank as a separate source file, not advertised as verified in this release.
Path('/home/user/build/archived-bcs-review-needed.json').write_text(json.dumps(archived,ensure_ascii=False,indent=2))
# A small mcqsir source-supported BCS vocabulary item; all 4 options and marker were previously parsed.
for q in archived:
 if q['num']==44 and 'অগ্নি' in q['q']:
  q.update(source='MCQsir · ৪৪তম বিসিএস প্রশ্ন সমাধান',sourceUrl='https://www.mcqsir.com/2023/09/44th-bcs-preli-solve.html',status='প্রকাশিত সমাধান মিলিয়ে নির্বাচিত; সরকারি answer key নয়')
  qs.append(q)
payload['REAL_QS']=qs
# Remove dubious synonym pairs found during review.
bad={'বায়ুসখা','খর','দীর্ঘিকা','রেণু','পতঙ্গ','ইভোর','জনা','প্রসূতি','প্রাবৃট','শীতল','শ্রুত','সূত','গ্রাম্য','লোকালয়','জীর্ণ','তিতিক্ষা','হৃৎকম্প','ঘর্ম','শৈত্য','ক্ষেত্র'}
for row in payload['SYNONYMS']:
 row[2]=[pair for pair in row[2] if pair[0] not in bad]
 if row[0]=='হাতি':row[2].append(['করী','হাতি'])
 if row[0]=='দিন':row[2]=[['দিবা','দিন'],['দিবস','দিন'],['অহঃ','দিন']]
 if row[0]=='বৃষ্টি':row[2]=[['বর্ষণ','বৃষ্টি'],['বৃষ্টিপাত','বৃষ্টি']]
 if row[0]=='পৃথিবী':row[2].append(['অবনী','পৃথিবী'])
 if row[0]=='কঠিন':row[1]='কঠোর/দুরূহ'
payload['ANTONYMS']=[x for x in payload['ANTONYMS'] if x[0] not in {'আকাশ','মধ্যাহ্ন','সুপ্রভাত','প্রশ্ন','পালন','সচ্ছলতা','বিলম্ব'}]
for x in payload['ANTONYMS']:
 if x[0]=='গভীর':x[1]='অগভীর'
 if x[0]=='শ্বেত':x[1]='কৃষ্ণ'
 if x[0]=='উচু':x[0]='উঁচু'
# Conservative replacement of inaccurate one-word entries in previous draft.
one='''যার কোনো উপায় নেই|নিরুপায়
যা কষ্টে লাভ করা যায়|দুর্লভ
যা নিবারণ করা যায় না|অনিবার্য
যা অনুমান করা যায়|অনুমেয়
যা চোখে দেখা যায়|দৃশ্য
যার মৃত্যু নেই|অমর
যার সীমা নেই|অসীম
যা আগে দেখা যায়নি|অদৃষ্টপূর্ব
যার বংশপরিচয় জানা নেই|অজ্ঞাতকুলশীল
যার স্বামী মারা গেছে|বিধবা
যার স্ত্রী মারা গেছে|বিপত্নীক
যে নারীর স্বামী প্রবাসে থাকে|প্রোষিতভর্তৃকা
যে নারী পুনরায় বিবাহ করেছে|পুনর্ভূ
যে নারী বীর|বীরাঙ্গনা
যে নারীর তুলনা নেই|অনুপমা
যে উপকারীর উপকার স্বীকার করে|কৃতজ্ঞ
যে উপকারীর উপকার স্বীকার করে না|অকৃতজ্ঞ
উপকার করার ইচ্ছা|উপচিকীর্ষা
যে অন্যের মঙ্গল কামনা করে|পরহিতৈষী
যে নিজের ওপর নির্ভর করে|আত্মনির্ভরশীল
যে অন্যের ওপর নির্ভর করে|পরনির্ভরশীল
যে মিথ্যা কথা বলে|মিথ্যাবাদী
যে সত্য কথা বলে|সত্যবাদী
যে অল্প কথা বলে|মিতভাষী
যে বেশি কথা বলে|বাচাল
যে কম খায়|মিতাহারী
যে বেশি খায়|বহুভোজী
যার কিছুই নেই|নিঃস্ব
যে ভয় পায় না|নির্ভীক
যে রাতে বিচরণ করে|নিশাচর
যে জলে চরে|জলচর
যে স্থলে চরে|স্থলচর
যে জলে ও স্থলে চরে|উভচর
যে বুকে ভর দিয়ে চলে|সরীসৃপ
যে যুদ্ধ করে|যোদ্ধা
যে জয়লাভ করেছে|বিজয়ী
যে পরাজিত হয়নি|অপরাজিত
যে দূরের বিষয় চিন্তা করে|দূরদর্শী
যে অনেক জানে|বহুজ্ঞ
যে সব জানে|সর্বজ্ঞ
যে ইতিহাস জানে|ইতিহাসজ্ঞ
যে ব্যাকরণ জানে|বৈয়াকরণ
যে ন্যায়শাস্ত্র জানে|নৈয়ায়িক
যে বেদ জানে|বৈদিক
যে আগে জন্মেছে|অগ্রজ
যে পরে জন্মেছে|অনুজ
যে একসঙ্গে জন্মেছে|সহোদর
যে পথ দেখায়|পথপ্রদর্শক
যে পথ দিয়ে চলেছে|পথিক
যে বিদেশে বাস করে|প্রবাসী
যার কোনো শত্রু নেই|অজাতশত্রু
যার আকার নেই|নিরাকার
যার কোনো অবলম্বন নেই|নিরালম্ব
যা চিন্তা করা যায় না|অচিন্ত্য
যা কল্পনা করা যায় না|অকল্পনীয়
যা পরিমাপ করা যায় না|অপরিমেয়
যা গণনা করা যায় না|অগণ্য
যা বর্ণনা করা যায় না|অবর্ণনীয়
যা বলা হবে|বক্তব্য
যা বলা হয়েছে|উক্ত
যা আগে বলা হয়েছে|পূর্বোক্ত
যা সহজে লাভ করা যায়|সুলভ
যা অনুকরণ করা উচিত|অনুকরণীয়
যা অনুসরণ করা উচিত|অনুসরণীয়
যা পান করার যোগ্য|পেয়
যা খাওয়ার যোগ্য|খাদ্য
কর্মে অতিশয় তৎপর|ত্বরিৎকর্মা
দিনের আলো ও সন্ধ্যার আলোর মিলন|গোধূলি'''
payload['ONE_WORD']=[line.split('|') for line in one.splitlines()]
# Use only familiar, unambiguous abbreviation expansions from existing curated dictionary.
keep=set('MOU GDP GNP NNP CPI FDI VAT NBR BB BCS PSC NTRCA NCTB SSC HSC JSC BBA MBA BA MA BSc MSc PhD MBBS BDS BEd MEd GPA CGPA ICT IT CPU GPU RAM ROM HDD SSD USB UPS LAN WAN MAN WLAN WWW HTTP HTTPS URL HTML CSS IP TCP DNS ISP PDF JPEG PNG GIF SMS MMS SIM GSM GPS GIS ATM PIN OTP NGO UN UNO UNESCO UNICEF WHO FAO ILO UNDP UNEP UNHCR WTO IMF WB ADB IDB SAARC ASEAN EU OIC NATO OPEC OECD AIDS HIV DNA RNA ECG EEG ICU CCU MRI CT SDG MDG BBS BTRC BTV BGB RAB ACC EC'.split())
payload['ABBR']=[r for r in payload['ABBR'] if r[0] in keep]
# NCTB actual spelling (source option uses Text Book).
for r in payload['ABBR']:
 if r[0]=='NCTB':r[1]='National Curriculum and Textbook Board'
payload['SYN_CITES']={'অগ্নি':[44],'পৃথিবী':['ntrca17']}
payload['ONE_WORD_CITES']={'বক্তব্য':['ntrca17'],'ত্বরিৎকর্মা':['ntrca17'],'গোধূলি':['primary2023']}
payload['PORIBHASHA']=[dict(term='Invoice',bn='চালান',ans='চালান',note='১৭তম শিক্ষক নিবন্ধন · স্কুল পর্যায়',cite=['ntrca17'])]
# See existing field contract; use safe glossary rows without fabricated exam dates.
for term,bn in [('Affidavit','হলফনামা'),('Agenda','আলোচ্যসূচি'),('Amendment','সংশোধনী'),('Audit','নিরীক্ষা'),('Budget','বাজেট'),('Circular','পরিপত্র'),('Constitution','সংবিধান'),('Democracy','গণতন্ত্র'),('Gazette','প্রজ্ঞাপন'),('Glossary','শব্দার্থপঞ্জি'),('Pedagogy','শিক্ষাতত্ত্ব'),('Rank','পদমর্যাদা'),('Revenue','রাজস্ব'),('Transparency','স্বচ্ছতা')]:
 payload['PORIBHASHA'].append(dict(term=term,bn=bn,ans=bn,note='সাধারণ শব্দকোষ; পরীক্ষায় উপস্থিতি দাবি করা হয়নি',cite=[]))
meta={
 'primary2023':dict(label='প্রাথমিক সহকারী শিক্ষক নিয়োগ · প্রথম ধাপ',date='৮ ডিসেম্বর ২০২৩',short='প্রাথমিক ২০২৩'),
 'ntrca17':dict(label='১৭তম বেসরকারি শিক্ষক নিবন্ধন · স্কুল পর্যায়',date='৩০ ডিসেম্বর ২০২২',short='১৭তম নিবন্ধন')}
payload['EXAM_INFO_LIST']=[dict(num=k,year=2023 if k=='primary2023' else 2022,date=v['date'],slot=v['label'],count=sum(q['num']==k for q in qs)) for k,v in meta.items()]
payload['EXAM_INFO_LIST'].append(dict(num=44,year=2022,date='২৭ মে ২০২২',slot='৪৪তম বিসিএস · নির্বাচিত শব্দপ্রশ্ন',count=1))
# Preserve only metadata used in current release.
payload['EXAM_INFO']={'44':payload['EXAM_INFO']['44']}
block='const '+',\n  '.join(k+' = '+json.dumps(v,ensure_ascii=False) for k,v in payload.items())+';\n'
s=s[:a]+block+s[z:]
s=re.sub(r'const EXAM_META = \{.*?\n\};','const EXAM_META = '+json.dumps(meta,ensure_ascii=False)+';',s,flags=re.S)
s=s.replace('পরীক্ষামূলক সংস্করণ: সব সরকারি/বেসরকারি পরীক্ষার তথ্য এখনো সম্পূর্ণ নয়। কিছু উত্তর ও তারিখ যাচাই বাকি。','')
s=s.replace('পরীক্ষামূলক সংস্করণ: সব সরকারি/বেসরকারি পরীক্ষার তথ্য এখনো সম্পূর্ণ নয়। কিছু উত্তর ও তারিখ যাচাই বাকি।','সীমিত উৎস-যাচাইকৃত সংগ্রহ · বিসিএস + সরকারি প্রাথমিক + বেসরকারি শিক্ষক নিবন্ধন। সব পরীক্ষার পূর্ণ সংগ্রহ নয়।')
s=s.replace('ভেরিফায়েড প্রশ্নব্যাংক থেকে সংকলিত','প্রকাশিত উৎস মিলিয়ে নির্বাচিত; সরকারি চূড়ান্ত উত্তরপত্র নয়')
s=s.replace("${x.a}</b></div>","${x.a}</b></div><div style=\"font-size:11px;overflow-wrap:anywhere;margin-top:8px;color:var(--ink2)\">উৎস: ${x.source || ''}<br>${x.sourceUrl || ''}<br>${x.status || ''}</div>")
s=s.replace('HSC বোর্ড MCQ','শব্দ ও ব্যাকরণ')
s=s.replace('<b>বিসিএস প্রিলিমিনারি · ${bn(e.year)}</b>','<b>${e.slot} · ${bn(e.year)}</b>')
s=s.replace('<span>${e.slot}</span>','<span>📅 ${e.date}</span>')
s=s.replace('২০১৩ থেকে ২০২৬ পর্যন্ত ১৭টি বিসিএস','২০১৩–২০২৬ সময়সীমার নির্বাচিত পরীক্ষার সংগ্রহ')
s=s.replace('৩৪তম (২০১৩) → ৫০তম (২০২৬) · এই অ্যাপের প্রতিটি প্রশ্ন-তথ্য সেখান থেকেই','বর্তমানে ৩ পরীক্ষার নির্বাচিত প্রশ্ন। সাধারণ শব্দকোষের প্রতিটি শব্দ পরীক্ষায় এসেছে—এমন দাবি নয়।')
# Fix synthetic quiz key: answer letter must match shuffled option, not original pre-shuffle index.
s=s.replace("a: 'কখগঘ'[[correct, ...wrongs].indexOf(correct)] + ') ' + correct", "a: o.find(v => v.slice(3) === correct)")
s=s.replace("a: 'কখগঘ'[[word, ...wrongs].indexOf(word)] + ') ' + word", "a: o.find(v => v.slice(3) === word)")
s=s.replace("if (x.o.length === 4)","if (x.o.length === 4 && x.a)")
# Explicit abbreviation citation supported by source; other items retain curated status.
s=s.replace('<b>${f}</b>','<b>${f}</b>${a === "NCTB" ? "<p>প্রাথমিক সহকারী শিক্ষক নিয়োগ · ৮ ডিসেম্বর ২০২৩ · প্রশ্ন ১৭</p>" : ""}') if False else s
P.write_text(s)
Path('/home/user/shobdokosh-android/REVIEWED-DATA.json').write_text(json.dumps(dict(exams=meta,questions=qs,scope='Selected source-matched entries, not all 2013–2026 exams or an official answer key'),ensure_ascii=False,indent=2))
print({k:len(v) for k,v in payload.items() if isinstance(v,list)})
print('Poribhasha sample prior contract needs test')
