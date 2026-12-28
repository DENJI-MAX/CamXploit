"""
Bavon Security - ASCII brand art.

SKULL_ART : full-size splash (78 columns).
B_MARK_ART: compact "B" letter mark (45 columns).
NAME_ART  : "Bavon Security" wordmark.
"""
import re

SKULL_ART = [
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    "XX                                                                          XX",
    "XX   MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMMMMMMMMssssssssssssssssssssssssssMMMMMMMMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMMMss'''                          '''ssMMMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMyy''                                    ''yyMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMyy''                                            ''yyMMMMMMMM   XX",
    "XX   MMMMMy''                                                    ''yMMMMM   XX",
    "XX   MMMy'                                                          'yMMM   XX",
    "XX   Mh'                                                              'hM   XX",
    "XX   -                                                                  -   XX",
    "XX                                                                          XX",
    "XX   ::                                                                ::   XX",
    "XX   MMhh.        ..hhhhhh..                      ..hhhhhh..        .hhMM   XX",
    "XX   MMMMMh   ..hhMMMMMMMMMMhh.                .hhMMMMMMMMMMhh..   hMMMMM   XX",
    "XX   ---MMM .hMMMMdd:::dMMMMMMMhh..        ..hhMMMMMMMd:::ddMMMMh. MMM---   XX",
    "XX   MMMMMM MMmm''      'mmMMMMMMMMyy.  .yyMMMMMMMMmm'      ''mmMM MMMMMM   XX",
    "XX   ---mMM ''             'mmMMMMMMMM  MMMMMMMMmm'             '' MMm---   XX",
    "XX   yyyym'    .              'mMMMMm'  'mMMMMm'              .    'myyyy   XX",
    "XX   mm''    .y'     ..yyyyy..  ''''      ''''  ..yyyyy..     'y.    ''mm   XX",
    "XX           MN    .sMMMMMMMMMss.   .    .   .ssMMMMMMMMMs.    NM           XX",
    "XX           N`    MMMMMMMMMMMMMN   M    M   NMMMMMMMMMMMMM    `N           XX",
    "XX            +  .sMNNNNNMMMMMN+   `N    N`   +NMMMMMNNNNNMs.  +            XX",
    "XX              o+++     ++++Mo    M      M    oM++++     +++o              XX",
    "XX                                oo      oo                                XX",
    "XX           oM                 oo          oo                 Mo           XX",
    "XX         oMMo                M              M                oMMo         XX",
    "XX       +MMMM                 s              s                 MMMM+       XX",
    "XX      +MMMMM+            +++NNNN+        +NNNN+++            +MMMMM+      XX",
    "XX     +MMMMMMM+       ++NNMMMMMMMMN+    +NMMMMMMMMNN++       +MMMMMMM+     XX",
    "XX     MMMMMMMMMNN+++NNMMMMMMMMMMMMMMNNNNMMMMMMMMMMMMMMNN+++NNMMMMMMMMM     XX",
    "XX     yMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMy     XX",
    "XX   m  yMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMy  m   XX",
    "XX   MMm yMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMy mMM   XX",
    "XX   MMMm .yyMMMMMMMMMMMMMMMM     MMMMMMMMMM     MMMMMMMMMMMMMMMMyy. mMMM   XX",
    "XX   MMMMd   ''''hhhhh       odddo          obbbo        hhhh''''   dMMMM   XX",
    "XX   MMMMMd             'hMMMMMMMMMMddddddMMMMMMMMMMh'             dMMMMM   XX",
    "XX   MMMMMMd              'hMMMMMMMMMMMMMMMMMMMMMMh'              dMMMMMM   XX",
    "XX   MMMMMMM-               ''ddMMMMMMMMMMMMMMdd''               -MMMMMMM   XX",
    "XX   MMMMMMMM                   '::dddddddd::'                   MMMMMMMM   XX",
    "XX   MMMMMMMM-                                                  -MMMMMMMM   XX",
    "XX   MMMMMMMMM                                                  MMMMMMMMM   XX",
    "XX   MMMMMMMMMy                                                yMMMMMMMMM   XX",
    "XX   MMMMMMMMMMy.                                            .yMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMy.                                        .yMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMy.                                    .yMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMMMs.                                .sMMMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMMMMMss.           ....           .ssMMMMMMMMMMMMMMMMMM   XX",
    "XX   MMMMMMMMMMMMMMMMMMMMNo         oNNNNo         oNMMMMMMMMMMMMMMMMMMMM   XX",
    "XX                                                                          XX",
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
]

B_MARK_ART = [
    "cddddddddddddddddddddddddddddddddddddddddddd;",
    "0Mo..........':ldkO0KKXXKK0kxoc,..........kMd",
    "0Ml......;d0WMMMMMMMMMMMMMMMMMMMWKx:......kMd",
    "0Ml...cOWMMMMMMMMMMMMMMMMMMMMMMMMMMMWO:...kMd",
    "0Ml.lNMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMNc.kMd",
    "0MdKMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM0OMd",
    "0MxcxWMMMMMNXXNMMMMMMMMMMMMMMMNXXNMMMMMWkcKMd",
    "0Md..lMKo,.,'...:kWMMMMMMMNx;...',.;dXMl.'XMd",
    "0Mx'.,O;dXMMMXl....:dWMNo;....oXMMMKd;0,.'KMd",
    "0MO;.,NMWMMMMMMWk;...XMK...:OWMMMMMMWMN,.cNMd",
    "0MxxNMX;KMMKdcclkWN0WMMMN0WNxc:lxXMMk;WMXdKMd",
    "0MMMMMO;MMl.......KMXOMNkMk.......xMM.NMMMMMd",
    "0MMMMMMXKoclddl;.oWMdkMN,MN:.:ldolcdXNMMMMMMd",
    "0MMMMMMWXMMMMMMMW0KdoNMMdox0MMMMMMMMXMMMMMMMd",
    "0MMMMXc'WMMMMMMMMkcWMMMMMMkcMMMMMMMMN'lXMMMMd",
    "0MMMd..cMMMMMMMMNdoKMMMMM0x:XMMMMMMMM:..kMMMd",
    "0MM0....d0KKOd:.....c0Kx'.....:d0NX0l....NMMd",
    "0MMO.....................................WMMd",
    "0Mdkc...................................0kOMd",
    "0Ml.:Ol;........';;.......;,........':oX:.kMd",
    "0Ml..,WMMMMWWWo...';;:c::;'...:WWMMMMMW;..kMd",
    "0Ml...dMMMMMMMMKl...........c0MMMMMMMMd...kMd",
    "0Ml...cMMMMMMMMMMMXOxdddk0NMMMMMMMMMMM'...kMd",
    "0Ml....KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMO....kMd",
    "0Ml.....OMMMMMMMMMMMMMMMMMMMMMMMMMMMK.....kMd",
    "0Ml......:XMMMMMMMMMMMMMMMMMMMMMMMNl......kMd",
    "0Ml........lXMMMMMMMMMMMMMMMMMMMKc........kMd",
    "0Ml..........:KMMMMMMMMMMMMMMM0,..........kMd",
    "oO:............xOOOx:'';dOOOOd............lOc",
]

NAME_ART = [
    ' ____                            _____                      _ _',
    '|  _ \\                          / ____|                    (_) |',
    '| |_) | __ ___   _____  _ __   | (___   ___  ___ _   _ _ __ _| |_ _   _',
    "|  _ < / _` \\ \\ / / _ \\| '_ \\   \\___ \\ / _ \\/ __| | | | '__| | __| | | |",
    '| |_) | (_| |\\ V / (_) | | | |  ____) |  __/ (__| |_| | |  | | |_| |_| |',
    '|____/ \\__,_| \\_/ \\___/|_| |_| |_____/ \\___|\\___|\\__,_|_|  |_|\\__|\\__, |',
    '                                                                   __/ |',
    '                                                                  |___/',
]

_UPPER = re.compile(r"[A-Z]")


def _rstrip_lines(lines):
    return [l.rstrip() for l in lines]



def skull_lines():
    """Yield (text, style) for the full splash, colored per character class."""
    out = []
    for line in SKULL_ART:
        if set(line) == {"X", " "}:
            out.append((line, "brand.red"))
            continue
        out.append((line, "skull.body"))
    return out


def skull_segments(line: str):
    """Split a skull line into (text, style) runs."""
    segs = []
    cur, cur_style = "", None
    for ch in line:
        if ch == "X":
            st = "brand.red"
        elif ch in "MNKXW":
            st = "skull.bone"
        elif ch in "Hhsy":
            st = "skull.shade"
        elif ch in "O0dok+`":
            st = "skull.dark"
        elif ch == " ":
            st = ""
        else:
            st = "skull.dim"
        if st == cur_style:
            cur += ch
        else:
            if cur:
                segs.append((cur, cur_style))
            cur, cur_style = ch, st
    if cur:
        segs.append((cur, cur_style))
    return segs


def bmark_segments(line: str):
    """Split a B-mark line into (text, style) runs."""
    segs = []
    cur, cur_style = "", None
    for ch in line:
        if _UPPER.match(ch):
            st = "skull.bone"
        elif ch == " ":
            st = ""
        else:
            st = "brand.red"
        if st == cur_style:
            cur += ch
        else:
            if cur:
                segs.append((cur, cur_style))
            cur, cur_style = ch, st
    if cur:
        segs.append((cur, cur_style))
    return segs
