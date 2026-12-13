# -*- coding: utf-8 -*-
"""把专辑页 DEMO_TRACKS 的时长填成实测值。"""
import io, re, shutil, os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DURS = [
    ('rencuo2.html', 287),
    ('justforyou.html', 242),
    ('shuinengliaojiesheidejimo.html', 247),
    ('shuobudexinqing.html', 269),
    ('dreamon.html', 167),
    ('nidechouwodedemeng.html', 248),
    ('takeitotherun.html', 224),
    ('zheyiciwodemingzijiaozuogudu.html', 255),
    ('zhufudege.html', 239),
    ('chengqiangdejiamian.html', 237),
]


def fmt(sec):
    return '%d:%02d' % (sec // 60, sec % 60)


def main():
    p = os.path.join(W, 'rencuo.html')
    s = io.open(p, encoding='utf-8').read()
    for f, sec in DURS:
        pat = re.compile(r"dur:'--:--', href:\"%s\"\}" % re.escape(f))
        s, n = pat.subn("dur:'%s', href:\"%s\"}" % (fmt(sec), f), s)
        if n != 1:
            print('WARN', f, n)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    shutil.copyfile(p, os.path.join(W, 'rencuo_new.html'))
    print('done')


if __name__ == '__main__':
    main()
