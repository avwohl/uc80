# Best peer on each of 111 programs

[Early Unix comparison](../early_unix.md)

Each row compares the revised uc80 with the best of five peers. Lower is better. Speed and size use separate builds. Follow a program name for its source and all measurements.

## Commands and games (32)

| Program | uc80 cycles | Peer cycles | Fastest peer | uc80 bytes | Peer bytes | Smallest peer |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| [basename](builds.md#basename) | 6,423 | **4,709** | sdcc | 418 | **364** | sdcc |
| [bcd](builds.md#bcd) | 544,994 | **337,876** | llvm-z80 | 939 | **864** | llvm-z80 |
| [cal](builds.md#cal) | **132,446** | 142,531 | llvm-z80 | **3,095** | 4,574 | llvm-z80 |
| [cat](builds.md#cat) | 129,265 | **111,500** | llvm-z80 | 2,302 | **696** | llvm-z80 |
| [checkeq](builds.md#checkeq) | **308,463** | 616,783 | sdcc | **2,926** | 4,764 | llvm-z80 |
| [chmod](builds.md#chmod) | **62,236** | 120,962 | z88dk-zsdcc | **2,489** | 3,988 | llvm-z80 |
| [cmp](builds.md#cmp) | **140,290** | 175,905 | llvm-z80 | **3,514** | 4,758 | llvm-z80 |
| [col](builds.md#col) | **260,275** | 271,149 | llvm-z80 | **3,704** | 5,354 | llvm-z80 |
| [colcrt](builds.md#colcrt) | 2,120,569 | **1,175,762** | llvm-z80 | **2,796** | 4,391 | sdcc |
| [colrm](builds.md#colrm) | **86,835** | 87,165 | llvm-z80 | **735** | 815 | sdcc |
| [comm](builds.md#comm) | **133,825** | 168,677 | llvm-z80 | **2,538** | 4,096 | llvm-z80 |
| [echo](builds.md#echo) | **8,249** | 9,402 | sdcc | **354** | 368 | sdcc |
| [expand](builds.md#expand) | **149,017** | 162,976 | llvm-z80 | **1,199** | 1,216 | sdcc |
| [fold](builds.md#fold) | **137,153** | 144,484 | llvm-z80 | 946 | **857** | llvm-z80 |
| [fortune](builds.md#fortune) | **265,784** | 341,368 | llvm-z80 | **2,355** | 2,828 | llvm-z80 |
| [hangman](builds.md#hangman) | **340,444** | 528,833 | llvm-z80 | **6,146** | 6,499 | llvm-z80 |
| [head](builds.md#head) | **48,851** | 53,498 | llvm-z80 | **2,182** | 3,683 | llvm-z80 |
| [join](builds.md#join) | **235,252** | 236,870 | llvm-z80 | **3,968** | 5,414 | llvm-z80 |
| [number](builds.md#number) | 103,644 | **92,754** | llvm-z80 | 5,653 | **4,495** | sdcc |
| [od](builds.md#od) | **665,535** | 714,820 | llvm-z80 | **3,756** | 5,716 | llvm-z80 |
| [printenv](builds.md#printenv) | **5,315** | 5,661 | llvm-z80 | 415 | **386** | llvm-z80 |
| [rev](builds.md#rev) | **240,120** | 301,168 | llvm-z80 | 2,259 | **809** | llvm-z80 |
| [soelim](builds.md#soelim) | 143,748 | **133,113** | sdcc | **2,599** | 3,773 | llvm-z80 |
| [split](builds.md#split) | **42,084** | 42,619 | llvm-z80 | 1,092 | **801** | llvm-z80 |
| [sum](builds.md#sum) | **343,807** | 487,639 | sdcc | **3,359** | 4,330 | llvm-z80 |
| [tr](builds.md#tr) | 340,043 | **300,770** | llvm-z80 | **1,565** | 1,591 | llvm-z80 |
| [tsort](builds.md#tsort) | **89,458** | 96,664 | llvm-z80 | **2,869** | 4,558 | sdcc |
| [unexpand](builds.md#unexpand) | **217,922** | 225,539 | llvm-z80 | **2,399** | 3,829 | llvm-z80 |
| [uniq](builds.md#uniq) | **197,020** | 347,212 | llvm-z80 | **2,528** | 3,919 | llvm-z80 |
| [uuencode](builds.md#uuencode) | **516,244** | 719,539 | llvm-z80 | **2,868** | 4,442 | sdcc |
| [wc](builds.md#wc) | **229,098** | 365,345 | sdcc | **3,302** | 4,455 | llvm-z80 |
| [what](builds.md#what) | 79,192 | **57,515** | llvm-z80 | 868 | **694** | llvm-z80 |

## Extracts (11)

| Program | uc80 cycles | Peer cycles | Fastest peer | uc80 bytes | Peer bytes | Smallest peer |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| [backgammon](builds.md#backgammon) | **323,157** | 766,260 | sdcc | **2,401** | 3,881 | sdcc |
| [cribbage](builds.md#cribbage) | **377,106** | 460,002 | z88dk-zsdcc | **2,344** | 3,865 | llvm-z80 |
| [dd](builds.md#dd) | **58,072** | 146,351 | z88dk-zsdcc | **2,526** | 3,725 | sdcc |
| [ls-mode](builds.md#ls-mode) | 194,783 | **136,038** | sdcc | 313 | **311** | sdcc |
| [make-suffix](builds.md#make-suffix) | 16,014 | **15,262** | llvm-z80 | **388** | 416 | llvm-z80 |
| [quiz](builds.md#quiz) | **103,552** | 174,544 | z88dk-zsdcc | **2,091** | 3,668 | sdcc |
| [refer-shell](builds.md#refer-shell) | 438,161 | **354,422** | llvm-z80 | **430** | 487 | sdcc |
| [sh-glob](builds.md#sh-glob) | **166,465** | 239,161 | z88dk-80cc | **2,021** | 3,491 | sdcc |
| [spell](builds.md#spell) | **51,164** | 109,209 | z88dk-zsdcc | **1,782** | 3,295 | sdcc |
| [units-hash](builds.md#units-hash) | **57,600** | 108,439 | z88dk-zsdcc | **1,798** | 3,348 | llvm-z80 |
| [wump](builds.md#wump) | **188,145** | 455,391 | z88dk-zsdcc | **2,017** | 3,410 | sdcc |

## Library drivers (68)

| Program | uc80 cycles | Peer cycles | Fastest peer | uc80 bytes | Peer bytes | Smallest peer |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| [abs](builds.md#abs) | **20,119** | 53,645 | z88dk-80cc | **1,538** | 3,083 | sdcc |
| [asin](builds.md#asin) | 1,424,789 | **1,209,971** | z88dk-80cc | **4,987** | 8,293 | z88dk-zsdcc, sdcc |
| [atan](builds.md#atan) | **740,809** | 905,573 | z88dk-80cc | **3,901** | 7,159 | llvm-z80 |
| [atoi](builds.md#atoi) | **11,584** | 40,896 | z88dk-zsdcc | **1,659** | 3,171 | sdcc |
| [atol](builds.md#atol) | **43,810** | 86,267 | z88dk-sccz80 | **2,332** | 3,534 | llvm-z80 |
| [b_char](builds.md#b_char) | 81,350 | **77,030** | sdcc | **253** | 291 | sdcc |
| [bcmp](builds.md#bcmp) | 89,659 | **65,550** | sdcc | **1,679** | 3,232 | sdcc |
| [bzero](builds.md#bzero) | **20,792** | 21,651 | llvm-z80 | **237** | 330 | llvm-z80 |
| [c_exp](builds.md#c_exp) | 2,130,805 | **1,043,548** | z88dk-sccz80 | **5,311** | 8,266 | z88dk-zsdcc |
| [c_sqrt](builds.md#c_sqrt) | **424,161** | 740,943 | z88dk-sccz80 | **4,288** | 8,031 | sdcc |
| [cabs](builds.md#cabs) | **526,036** | 942,095 | z88dk-80cc | **3,975** | 7,631 | sdcc |
| [d_abs](builds.md#d_abs) | **204,313** | 431,595 | z88dk-sccz80 | **2,580** | 4,643 | llvm-z80 |
| [d_cnjg](builds.md#d_cnjg) | **116,551** | 247,590 | z88dk-sccz80 | **2,572** | 4,293 | llvm-z80 |
| [d_int](builds.md#d_int) | **240,819** | 467,282 | z88dk-sccz80 | **2,415** | 4,289 | llvm-z80 |
| [d_lg10](builds.md#d_lg10) | 906,307 | **616,175** | z88dk-sccz80 | **4,141** | 7,638 | sdcc |
| [d_mod](builds.md#d_mod) | **351,907** | 596,158 | z88dk-sccz80 | **3,414** | 5,947 | llvm-z80 |
| [d_nint](builds.md#d_nint) | **265,394** | 516,551 | z88dk-sccz80 | **3,138** | 5,487 | llvm-z80 |
| [d_prod](builds.md#d_prod) | **231,060** | 488,616 | z88dk-sccz80 | **2,447** | 4,298 | llvm-z80 |
| [ffs](builds.md#ffs) | 123,076 | **82,279** | sdcc | **1,690** | 3,130 | sdcc |
| [fgets](builds.md#fgets) | **118,728** | 121,362 | llvm-z80 | **466** | 521 | llvm-z80 |
| [fputs](builds.md#fputs) | 60,745 | **45,671** | sdcc | **227** | 249 | llvm-z80 |
| [getenv](builds.md#getenv) | 9,047 | **7,730** | llvm-z80 | 366 | **321** | llvm-z80 |
| [getopt](builds.md#getopt) | **10,738** | 10,796 | sdcc | **2,065** | 3,572 | llvm-z80 |
| [gets](builds.md#gets) | 88,037 | **87,843** | llvm-z80 | **418** | 487 | llvm-z80 |
| [hypot](builds.md#hypot) | **479,607** | 876,904 | z88dk-80cc | **3,784** | 7,623 | sdcc |
| [i_dim](builds.md#i_dim) | **291,721** | 371,527 | z88dk-zsdcc | **2,226** | 3,270 | sdcc |
| [i_indx](builds.md#i_indx) | **133,835** | 236,986 | z88dk-zsdcc | **1,778** | 3,331 | llvm-z80 |
| [i_mod](builds.md#i_mod) | **287,149** | 373,801 | z88dk-80cc | **2,326** | 3,492 | sdcc |
| [i_sign](builds.md#i_sign) | **438,201** | 566,917 | z88dk-zsdcc | **2,225** | 3,258 | sdcc |
| [icvt](builds.md#icvt) | 432,768 | **372,777** | llvm-z80 | **633** | 966 | llvm-z80 |
| [index](builds.md#index) | **25,224** | 47,835 | llvm-z80 | **1,589** | 3,197 | sdcc |
| [inet_addr](builds.md#inet_addr) | **74,582** | 187,304 | z88dk-zsdcc | **2,405** | 4,074 | llvm-z80 |
| [inet_lnaof](builds.md#inet_lnaof) | **38,277** | 109,435 | z88dk-zsdcc | **1,621** | 3,161 | sdcc |
| [inet_makeaddr](builds.md#inet_makeaddr) | **49,285** | 134,429 | z88dk-zsdcc | **1,695** | 3,236 | sdcc |
| [inet_netof](builds.md#inet_netof) | **36,032** | 102,707 | z88dk-zsdcc | **1,629** | 3,169 | sdcc |
| [inet_network](builds.md#inet_network) | **80,157** | 196,437 | z88dk-80cc | **2,228** | 4,016 | llvm-z80 |
| [inet_ntoa](builds.md#inet_ntoa) | **70,407** | 190,439 | z88dk-zsdcc | **1,694** | 3,235 | llvm-z80 |
| [j0](builds.md#j0) | **885,308** | 1,267,525 | z88dk-sccz80 | **6,449** | 9,814 | z88dk-zsdcc |
| [memccpy](builds.md#memccpy) | 55,262 | **49,348** | sdcc | **335** | 381 | sdcc |
| [memchr](builds.md#memchr) | 64,874 | **62,074** | z88dk-zsdcc | **1,642** | 3,234 | sdcc |
| [memcpy](builds.md#memcpy) | 48,038 | **43,730** | sdcc | **306** | 352 | sdcc |
| [memset](builds.md#memset) | 48,442 | **37,414** | llvm-z80 | **263** | 306 | llvm-z80 |
| [mktemp](builds.md#mktemp) | 12,827 | **11,291** | llvm-z80 | **337** | 404 | llvm-z80 |
| [pow](builds.md#pow) | 2,378,916 | **1,446,749** | z88dk-80cc | **4,672** | 8,289 | z88dk-zsdcc |
| [pow_di](builds.md#pow_di) | **460,350** | 802,903 | z88dk-80cc | **2,979** | 5,437 | llvm-z80 |
| [pow_ii](builds.md#pow_ii) | **395,293** | 571,212 | z88dk-80cc | **2,356** | 3,539 | llvm-z80 |
| [pow_zi](builds.md#pow_zi) | **257,658** | 425,492 | z88dk-sccz80 | **3,353** | 5,598 | llvm-z80 |
| [puts](builds.md#puts) | **33,759** | 38,600 | sdcc | 221 | **214** | llvm-z80 |
| [qsort](builds.md#qsort) | 176,852 | **151,460** | sdcc | 1,291 | **1,119** | llvm-z80 |
| [rand](builds.md#rand) | 279,342 | **46,641** | llvm-z80 | **1,636** | 3,298 | llvm-z80 |
| [rdwr](builds.md#rdwr) | **136,115** | 137,064 | llvm-z80 | **523** | 627 | llvm-z80 |
| [rindex](builds.md#rindex) | **42,374** | 76,344 | llvm-z80 | **1,597** | 3,196 | sdcc |
| [s_cat](builds.md#s_cat) | 100,776 | **79,538** | llvm-z80 | **550** | 603 | sdcc |
| [s_cmp](builds.md#s_cmp) | **56,980** | 127,878 | z88dk-zsdcc | **1,749** | 3,245 | sdcc |
| [s_copy](builds.md#s_copy) | 86,314 | **83,347** | sdcc | **341** | 347 | sdcc |
| [sin](builds.md#sin) | **733,720** | 872,228 | z88dk-80cc | **5,555** | 7,084 | llvm-z80 |
| [sinh](builds.md#sinh) | 1,294,119 | **1,170,074** | z88dk-80cc | **5,093** | 8,435 | z88dk-zsdcc |
| [strcat](builds.md#strcat) | **41,776** | 45,157 | llvm-z80 | **296** | 340 | sdcc |
| [strcpy](builds.md#strcpy) | **38,104** | 39,457 | llvm-z80 | **285** | 334 | sdcc |
| [strcspn](builds.md#strcspn) | **125,264** | 142,146 | llvm-z80 | **1,637** | 3,170 | llvm-z80 |
| [strlen](builds.md#strlen) | **29,226** | 56,041 | sdcc | **1,578** | 3,131 | llvm-z80 |
| [strncpy](builds.md#strncpy) | **56,196** | 58,599 | llvm-z80 | **357** | 442 | llvm-z80 |
| [strpbrk](builds.md#strpbrk) | **102,074** | 122,761 | llvm-z80 | **1,621** | 3,232 | sdcc |
| [strspn](builds.md#strspn) | **155,239** | 170,806 | llvm-z80 | **1,646** | 3,177 | llvm-z80 |
| [strtok](builds.md#strtok) | 25,270 | **20,859** | llvm-z80 | 333 | **327** | llvm-z80 |
| [swab](builds.md#swab) | 111,244 | **109,920** | sdcc | **312** | 368 | sdcc |
| [tanh](builds.md#tanh) | 2,225,224 | **1,815,857** | z88dk-80cc | **5,153** | 7,961 | z88dk-zsdcc |
| [timezone](builds.md#timezone) | **69,540** | 139,165 | llvm-z80 | **2,053** | 3,509 | llvm-z80 |

## Excluded programs (28)

| Program | Failed builds or checks |
| --- | --- |
| [apply](builds.md#apply) | z88dk-80cc size WRONG |
| [atof](builds.md#atof) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [awk-fields](builds.md#awk-fields) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG<br>z88dk-sccz80 size WRONG<br>z88dk-sccz80 speed WRONG<br>z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [c_cos](builds.md#c_cos) | llvm-z80 size WRONG<br>llvm-z80 speed WRONG<br>sdcc size WRONG<br>sdcc speed WRONG<br>z88dk-zsdcc size BUILD |
| [c_div](builds.md#c_div) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [c_log](builds.md#c_log) | z88dk-zsdcc speed BUILD |
| [c_sin](builds.md#c_sin) | llvm-z80 size WRONG<br>llvm-z80 speed WRONG<br>sdcc size WRONG<br>sdcc speed WRONG<br>z88dk-zsdcc size BUILD |
| [cb](builds.md#cb) | sdcc size BUILD-TIMEOUT<br>sdcc speed BUILD-TIMEOUT<br>z88dk-zsdcc size BUILD-TIMEOUT<br>z88dk-zsdcc speed BUILD-TIMEOUT |
| [ecvt](builds.md#ecvt) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [exp](builds.md#exp) | llvm-z80 size WRONG<br>llvm-z80 speed WRONG<br>sdcc size WRONG<br>sdcc speed WRONG<br>uc80 size WRONG<br>uc80 speed WRONG<br>uc80-0.10.3 size WRONG<br>uc80-0.10.3 speed WRONG<br>uc80-0.8.0 default WRONG<br>uc80-0.9.0 size WRONG<br>uc80-0.9.0 speed WRONG<br>z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [factor](builds.md#factor) | z88dk-zsdcc size BUILD |
| [fgrep](builds.md#fgrep) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [floor](builds.md#floor) | z88dk-80cc size TIMEOUT<br>z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [grep](builds.md#grep) | uc80-0.8.0 default WRONG<br>z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG<br>z88dk-zsdcc speed BUILD |
| [j1](builds.md#j1) | z88dk-zsdcc speed BUILD |
| [l3](builds.md#l3) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [log](builds.md#log) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [look](builds.md#look) | z88dk-80cc size TIMEOUT<br>z88dk-80cc speed WRONG<br>z88dk-zsdcc size BUILD |
| [memcmp](builds.md#memcmp) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [ptx](builds.md#ptx) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [sort-lines](builds.md#sort-lines) | z88dk-80cc size BUILD<br>z88dk-80cc speed BUILD |
| [sqrt](builds.md#sqrt) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [strcmp](builds.md#strcmp) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [strncat](builds.md#strncat) | z88dk-80cc size WRONG<br>z88dk-80cc speed WRONG |
| [strncmp](builds.md#strncmp) | z88dk-80cc speed WRONG |
| [tan](builds.md#tan) | z88dk-zsdcc size WRONG<br>z88dk-zsdcc speed WRONG |
| [uucp](builds.md#uucp) | z88dk-80cc speed TIMEOUT |
| [uudecode](builds.md#uudecode) | sdcc size BUILD<br>sdcc speed BUILD |
