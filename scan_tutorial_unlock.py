import os, re, struct
managed = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed"
terms = [b'tutorial', b'Tutorial', b'training', b'Training', b'firstTime', b'FirstTime', b'isTutorial', b'showTutorial', b'ShowTutorial', b'MainLoader', b'Unlock', b'unlock', b'locked', b'Locked', b'LevelManager', b'chapter', b'Chapter', b'mission', b'Mission', b'egitim', b'intro', b'Intro', b'Level', b'Map', b'map', b'Campaign', b'campaign', b'WorldMap', b'worldMap', b'OpenLevel', b'isOpen', b'IsOpen', b'available', b'Available', b'passed', b'Passed', b'complete', b'Complete', b'TutorialManager', b'tutorialDone', b'TutorialDone', b'skipTutorial', b'SkipTutorial', b'GameTutorial', b'HelpTutorial', b'NewPlayer', b'newPlayer', b'firstLaunch', b'FirstLaunch']

def extract_utf8_strings(data, min_len=4):
    out = []
    for m in re.finditer(rb'[\x20-\x7e]{' + str(min_len).encode() + rb',}', data):
        s = m.group().decode('ascii', 'replace')
        out.append((m.start(), s))
    return out

for fn in sorted(os.listdir(managed)):
    if not fn.endswith('.dll'): continue
    path = os.path.join(managed, fn)
    data = open(path,'rb').read()
    hits = {}
    for t in terms:
        c = data.count(t)
        if c: hits[t.decode('ascii','replace')] = c
    if hits:
        print('===', fn, '===')
        for k,v in sorted(hits.items(), key=lambda x:-x[1])[:25]:
            print(f'  {k}: {v}')
    # interesting string literals containing tutorial/unlock
    for pos, s in extract_utf8_strings(data):
        sl = s.lower()
        if any(x in sl for x in ['tutorial','training','unlock','locked','chapter','mission','firsttime','mainloader','levelmanager','worldmap','campaign','skiptutorial','newplayer']):
            if len(s) < 120:
                print(f'  STR@{pos}: {s}')
