import openpyxl,pickle,shutil,os,re
from openpyxl.styles import Font,Alignment,PatternFill
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'
f=R+'docs/PS4_Text_Changes_v1.23.xlsx'; wb=openpyxl.load_workbook(f)
if 'Articles and plurals' in wb.sheetnames: wb.remove(wb['Articles and plurals'])
w=wb.create_sheet('Articles and plurals'); w.append(['ID','Game','Text table','Kind','PS4 text with its codes'])
A=pickle.load(open('/tmp/w/sub/aff.pkl','rb')); full={}
t=openpyxl.load_workbook('/mnt/attach/outputs/DQ_Heroes_I-II_Translation_Table.xlsx',read_only=True)
for s in t:
    for r in s.iter_rows(values_only=True):
        if r and str(r[0]).startswith('TT-'): full[r[0]]=str(r[12])
n=0
for (g,k),L in A.items():
    for x in L: w.append([x[0],'I' if g=='DQ Heroes' else 'II',x[1],k,full[x[0]]]); n+=1
for c in w[1]: c.font=Font(name='Arial',bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3864')
for row in w.iter_rows(min_row=2):
    for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
for a,b in zip('ABCDE',(12,7,11,20,100)): w.column_dimensions[a].width=b
w.freeze_panes='A2'; w.auto_filter.ref=w.dimensions; wb.save(f); print('sheet rows',n)
D=R+'tools/ps4cmp/'
for s,d in (('/tmp/w/subload.py','sub_load.py'),('/tmp/w/swtab.py','sub_swtab.py'),('/tmp/w/subtab.py','sub_subtab.py'),*[(f'/tmp/w/ps4cmp/{x}.py',f'sub_{x}.py') for x in('extras','look','win','timechk','mkevents')],*[(f'/tmp/w/sub/{x}.py',f'sub_{x}.py') for x in('sim','mkcache','xl','forms','fin')],('/tmp/w/ids.py','code_ids.py'),('/tmp/w/a64.py','code_a64.py'),('/tmp/w/dd.py','code_dd.py')): shutil.copy(s,D+d)
def ed(p,old,new):
    s=open(R+p,encoding='utf-8').read(); assert s.count(old)==1,(p,s.count(old)); open(R+p,'w',encoding='utf-8').write(s.replace(old,new))
open(D+'README.md','a').write('\nCutscene subtitle times: sub_load, sub_swtab, sub_subtab (read the tables) -> sub_extras, sub_look, sub_win, sub_timechk (find the 36 PS4 lines without a Switch row and their times) -> sub_mkevents (writes translation/ps4_subtitle_events_v123.json) -> sub_sim (replays both programs\' subtitle logic) -> sub_xl, sub_fin (spreadsheet). They were run without the sub_ prefix (sub_load as subload.py, sub_swtab as swtab.py, sub_subtab as subtab.py). sub_forms counts names, articles and plurals. code_*: disassembly helpers.\n')
s=open(R+'docs/TECHNICAL.md',encoding='utf-8').read(); m='The Undub edition ships no replacement story movies.'; assert s.count(m)==1
add='''**Correction (27 Dec 2026):** the statement above that lines cannot be assigned to movies is wrong. The times are in separate tables: DQH1 entry 58, sub-table 47 (1,750 records) and DQH2 entry 122 (2,000 records, 1,982 used). Record N belongs to text row N and has 12 bytes: start and end (i32, 1/60 s from the start of the movie), movie number (u16), hero (0 male, 1 female, 255 both), one spare byte. The PS4 English tables are DQH1 entry 6236 with text entry 151, and DQH2 entry 7105 with text entry 398. The PS4 Japanese tables are identical to the Switch tables. DQH1 only moves forward through a movie's rows, so rows must be in time order. DQH1 has 1,750 used rows; row 1036 is empty on purpose.

`tools/subtitle_events.py` adds the PS4 lines that have no Switch row (`translation/ps4_subtitle_events_v123.json`). The tables keep their size: a row that only repeats the line before it is joined with that line, and the free row is used for the new line.

'''
open(R+'docs/TECHNICAL.md','w',encoding='utf-8').write(s.replace(m,add+m))
ed('CHANGELOG.md','  - New source file translation/ps4_exact_v123.json (498 rows)','''  - **Update 27 Dec, the 36 PS4 subtitle lines without a Switch row (source only, not built, not seen in game):** 29 are now added at their PS4 place (DQH1 12, DQH2 17; 3 of them use an existing row). The other 7 have no display time in the PS4 English table and are never shown there. Two more DQH1 lines are split off as on the PS4 ("Full steam ahead!", "Healix has shown us the way."). Lines for only the male or female hero carry the hero flag. New: tools/subtitle_events.py, translation/ps4_subtitle_events_v123.json; entries 58 (DQH1) and 122 (DQH2) are now in entries_needed.json, so step 0 (extract_entries.py) must be run again. ps4_exact_v123.json now has 503 rows.
  - **Correction 27 Dec:** besides the 30 messages above, up to 266 more messages lack a PS4 article, plural or he/she form ("You picked up Slime medal!"). Plan for all of them: docs/Names_and_Plurals_Plan.md.
  - New source file translation/ps4_exact_v123.json (498 rows)''')
ed('tools/README.md','from your RomFS into `work/cache/entries.pkl` |','from your RomFS into `work/cache/entries.pkl` (run again for v1.23: two subtitle timing entries were added) |')
