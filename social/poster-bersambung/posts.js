// Konfigurasi poster bersambung (kanvas 3240x1350 -> 3 slide 1080x1350)
const B='#0045c7',Y='#f4c70f',D='#0b1b3f',W='#ffffff',L='#e6eeff';
const defs=`<defs>
<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="16" stdDeviation="14" flood-color="#0b1b3f" flood-opacity=".25"/></filter>
<linearGradient id="cu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6cf9c"/><stop offset=".5" stop-color="#c77b3a"/><stop offset="1" stop-color="#8a4a1d"/></linearGradient>
<pattern id="haz" width="60" height="60" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="30" height="60" fill="${Y}"/><rect x="30" width="30" height="60" fill="${D}"/></pattern>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#b9ccf3" stroke-width="1.5"/></pattern>
<pattern id="brick" width="80" height="40" patternUnits="userSpaceOnUse"><rect width="80" height="40" fill="#e9edf5"/><path d="M0 0H80M0 20H80M40 0V20M0 20V40M80 20V40" stroke="#c8d0de" stroke-width="3"/></pattern>
<pattern id="tile" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="60" height="60" fill="#f3f6fc"/><path d="M60 0H0V60" fill="none" stroke="#d5deee" stroke-width="3"/></pattern>
</defs>`;
const clipS2=(inner)=>inner; // helper placeholder
function rain(x0,x1,y0,y1,col,op,seed=1,skip){let s='',r=seed;const rnd=()=>{r=(r*9301+49297)%233280;return r/233280};
 for(let i=0;i<Math.round((x1-x0)*(y1-y0)/9000);i++){const x=x0+rnd()*(x1-x0),y=y0+rnd()*(y1-y0);if(skip&&skip(x,y))continue;
 s+=`<path d="M${x.toFixed(0)} ${y.toFixed(0)} l-14 42" stroke="${col}" stroke-width="6" stroke-linecap="round" opacity="${op}"/>`}return s}

module.exports=[
{dir:'2027-01-01-outdoor-aircond',tag:'TIPS RUMAH',kick:'selamat datang 2027...',fs:104,
 hook:'Outdoor unit aircond<br><span class="hl">nak letak mana</span><br>supaya senang servis?',
 svg:defs+`
 <!-- matahari & haba (S2 = luar rumah) -->
 <g fill="${Y}"><circle cx="1880" cy="330" r="120"/></g>
 <g stroke="${Y}" stroke-width="14" stroke-linecap="round">${[...Array(10)].map((_,i)=>{const a=i*Math.PI/5;return `<path d="M${(1880+Math.cos(a)*160).toFixed(0)} ${(330+Math.sin(a)*160).toFixed(0)} L${(1880+Math.cos(a)*205).toFixed(0)} ${(330+Math.sin(a)*205).toFixed(0)}"/>`}).join('')}</g>
 <g fill="none" stroke="${Y}" stroke-width="16" stroke-linecap="round" opacity=".95">
  <path d="M820 760 q40 -40 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0"/>
  <path d="M860 840 q40 -40 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0"/>
  <path d="M900 680 q40 -40 80 0 t80 0 t80 0 t80 0 t80 0 t80 0"/>
 </g>
 <!-- dinding rumah di sempadan S2/S3 -->
 <rect x="2110" y="260" width="100" height="1090" fill="url(#brick)" stroke="#aab6c9" stroke-width="4"/>
 <!-- paip tembaga bersambung -->
 <g fill="none" stroke-linecap="round" stroke-linejoin="round" filter="url(#sh)">
  <path d="M730 1012 H2860 Q2900 1012 2900 972 V650" stroke="#7a3f17" stroke-width="34"/>
  <path d="M730 1012 H2860 Q2900 1012 2900 972 V650" stroke="#d08a4b" stroke-width="24"/>
  <path d="M730 1050 H2920 Q2960 1050 2960 1010 V650" stroke="#7a3f17" stroke-width="26"/>
  <path d="M730 1050 H2920 Q2960 1050 2960 1010 V650" stroke="#dc9d60" stroke-width="17"/>
 </g>
 <path d="M730 1004 H2860" stroke="#ffe3bf" stroke-width="5" opacity=".7"/>
 <rect x="2090" y="985" width="140" height="90" rx="12" fill="#cfd6e2" stroke="#8d99ad" stroke-width="4"/>
 <!-- unit luar S1 -->
 <image href="unit.svg" x="30" y="640" width="760" height="532" filter="url(#sh)"/>
 <!-- unit dalam S3 -->
 <g filter="url(#sh)"><rect x="2380" y="420" width="800" height="230" rx="44" fill="${W}" stroke="#c3cad5" stroke-width="4"/>
 <path d="M2420 600 H3140" stroke="#c3cad5" stroke-width="4"/><rect x="2420" y="608" width="720" height="26" rx="12" fill="#d3dae5"/>
 <circle cx="3100" cy="500" r="10" fill="${B}"/><text x="2990" y="512" font-family="Poppins" font-weight="700" font-size="34" fill="#97a3b6">24°</text></g>
 <g fill="none" stroke="${B}" stroke-width="12" stroke-linecap="round" opacity=".75">
  <path d="M2470 720 q30 30 60 0 t60 0 t60 0 t60 0 t60 0"/><path d="M2500 800 q30 30 60 0 t60 0 t60 0 t60 0"/><path d="M2530 880 q30 30 60 0 t60 0 t60 0"/></g>
 `},

{dir:'2027-01-04-lantai-bilik-air',tag:'TIPS RUMAH',kick:'tips bina rumah...',fs:92,
 hook:'Kenapa lantai bilik air<br><span class="hl">perlu dirancang berbeza</span><br>daripada ruang lain?',
 svg:defs+`
 <!-- slab bersambung: aras bilik > turun di pintu > condong ke floor trap -->
 <path d="M0 1020 H1640 V1070 L2640 1105 L3240 1080 V1200 H0 Z" fill="#c9d2e0" stroke="${D}" stroke-width="6"/>
 <path d="M0 1020 H1640 V1070 L2640 1105 L3240 1080" fill="none" stroke="${W}" stroke-width="10"/>
 <path d="M0 1036 H1630" stroke="#9fb0c9" stroke-width="4" stroke-dasharray="40 20"/>
 <!-- katil S1 -->
 <g filter="url(#sh)"><rect x="120" y="720" width="44" height="300" rx="10" fill="${B}"/><rect x="140" y="880" width="700" height="90" rx="20" fill="${W}" stroke="${D}" stroke-width="5"/>
 <rect x="170" y="840" width="170" height="60" rx="28" fill="${L}" stroke="${D}" stroke-width="5"/><rect x="380" y="860" width="460" height="40" rx="18" fill="${Y}"/>
 <rect x="150" y="968" width="26" height="52" fill="${D}"/><rect x="800" y="968" width="26" height="52" fill="${D}"/></g>
 <!-- jubin dinding bilik air S3 -->
 <path d="M2160 140 H3240 V1080 L2640 1105 L2160 1088 Z" fill="url(#tile)"/>
 <!-- daun pintu terbuka S2 -->
 <g filter="url(#sh)"><path d="M1700 660 L1900 700 V990 L1700 1018 Z" fill="${W}" stroke="${D}" stroke-width="6"/><circle cx="1870" cy="850" r="12" fill="${Y}"/></g>
 <!-- dinding & bukaan pintu S2 -->
 <rect x="1600" y="160" width="90" height="480" fill="url(#brick)" stroke="#aab6c9" stroke-width="4"/>
 <rect x="1590" y="630" width="110" height="26" fill="${D}"/>
 <path d="M1700 656 V1020" stroke="${W}" stroke-width="6" stroke-dasharray="18 14"/>
 <!-- tanda beza aras -->
 <g stroke="${Y}" stroke-width="8" stroke-linecap="round" fill="none"><path d="M1560 1020 H1520 M1560 1070 H1520 M1540 990 V1100"/><path d="M1528 1002 l12 -14 12 14 M1528 1088 l12 14 12 -14"/></g>
 <!-- air atas lantai bilik air -->
 <path d="M1650 1070 L2640 1105 L3240 1080 V1062 L2640 1080 Q2200 1060 1650 1058 Z" fill="#7fc4ff" opacity=".9"/>
 <g fill="${Y}" stroke="${D}" stroke-width="3">${[1800,2050,2300].map(x=>{const y=Math.round(1070+(x-1640)*0.035)-46;return `<path d="M${x} ${y-16} l40 16 -40 16 z"/>`}).join('')}
 ${[3050,2850].map(x=>{const y=Math.round(1105-(x-2640)*0.0417)-46;return `<path d="M${x} ${y-16} l-40 16 40 16 z"/>`}).join('')}</g>
 <!-- floor trap S3 -->
 <rect x="2600" y="1090" width="80" height="22" rx="4" fill="${D}"/><path d="M2610 1101 H2670" stroke="#9fb0c9" stroke-width="4" stroke-dasharray="6 6"/>
 <rect x="2618" y="1112" width="44" height="238" fill="#6b7a93"/>
 <!-- shower S3 -->
 <g filter="url(#sh)"><rect x="3080" y="220" width="28" height="560" rx="12" fill="#9aa7bd"/><path d="M3094 300 H2960" stroke="#9aa7bd" stroke-width="26" stroke-linecap="round"/>
 <path d="M2880 300 h160 l-30 60 h-100 z" fill="${B}"/><rect x="3060" y="620" width="70" height="40" rx="12" fill="${Y}"/></g>
 <g fill="#7fc4ff">${[...Array(18)].map((_,i)=>{const x=2900+(i%6)*20+(i%3)*4,y=420+Math.floor(i/6)*190+(i%4)*30;return `<path d="M${x} ${y} q-10 22 0 30 q10 -8 0 -30z" transform="scale(1)"/>`}).join('')}</g>
 `},

{dir:'2027-01-05-rekod-perubahan-pelan',tag:'CARA KAMI KERJA',kick:'tanda kami telus...',fs:94,
 hook:'Kenapa perubahan pelan<br><span class="hl">perlu direkod</span><br>secara bertulis?',
 svg:defs+`
 <!-- gulungan kertas pelan bersambung -->
 <g filter="url(#sh)"><path d="M80 660 H3140 V1190 H80 Z" fill="#f4f8ff"/></g>
 <rect x="80" y="660" width="3060" height="530" fill="url(#grid)"/>
 <ellipse cx="80" cy="925" rx="40" ry="265" fill="#dbe6fb" stroke="${B}" stroke-width="5"/>
 <ellipse cx="3140" cy="925" rx="40" ry="265" fill="#dbe6fb" stroke="${B}" stroke-width="5"/>
 <!-- pelan lantai S1 -->
 <g fill="none" stroke="${B}" stroke-width="10"><rect x="200" y="720" width="760" height="400"/><path d="M560 720 V960 M560 1040 V1120 M200 900 H420 M500 900 H560 M760 720 V880 M760 960 V1120"/></g>
 <path d="M420 900 A80 80 0 0 1 500 980" fill="none" stroke="${B}" stroke-width="5"/>
 <path d="M560 960 A80 80 0 0 0 640 1040" fill="none" stroke="${B}" stroke-width="5" stroke-dasharray="12 10"/>
 <circle cx="560" cy="1000" r="90" fill="none" stroke="${Y}" stroke-width="12"/>
 <!-- garisan pelan bersambung ke S2 -->
 <g fill="none" stroke="${B}" stroke-width="10"><path d="M960 720 H1500 V1120 H960 M1240 720 V1120"/></g>
 <g fill="none" stroke="${B}" stroke-width="8" stroke-dasharray="26 16"><path d="M1600 760 H2300 V1100 H1600 Z M1900 760 V1100 M1600 930 H1820"/></g>
 <rect x="1620" y="700" width="200" height="56" rx="12" fill="${Y}"/><text x="1720" y="742" font-family="Anton" font-size="38" fill="${D}" text-anchor="middle">REV. B</text>
 <!-- belon cakap S2 (salah faham) -->
 <g filter="url(#sh)"><path d="M1170 180 h380 a40 40 0 0 1 40 40 v150 a40 40 0 0 1 -40 40 h-260 l-60 60 v-60 h-60 a40 40 0 0 1 -40 -40 v-150 a40 40 0 0 1 40 -40z" fill="${W}"/>
 <path d="M1640 330 h360 a40 40 0 0 1 40 40 v150 a40 40 0 0 1 -40 40 h-60 v60 l-60 -60 h-240 a40 40 0 0 1 -40 -40 v-150 a40 40 0 0 1 40 -40z" fill="${Y}"/></g>
 <text x="1360" y="345" font-family="Anton" font-size="140" fill="${B}" text-anchor="middle">?</text>
 <text x="1820" y="500" font-family="Anton" font-size="140" fill="${D}" text-anchor="middle">!</text>
 <!-- dokumen rekod S3 -->
 <g filter="url(#sh)"><rect x="2380" y="200" width="620" height="860" rx="24" fill="${W}" stroke="${D}" stroke-width="5"/></g>
 <rect x="2380" y="200" width="620" height="110" rx="24" fill="${B}"/><rect x="2380" y="280" width="620" height="30" fill="${B}"/>
 <g stroke="#c4d1ea" stroke-width="16" stroke-linecap="round">${[380,450,520,590,660].map((y,i)=>`<path d="M2440 ${y} H${i%2?2860:2940}"/>`).join('')}</g>
 <path d="M2440 860 q40 -60 80 0 t80 0 q30 -40 60 -10" fill="none" stroke="${D}" stroke-width="6"/><path d="M2440 900 H2700" stroke="${D}" stroke-width="4"/>
 <g transform="rotate(-12 2880 880)"><circle cx="2880" cy="880" r="95" fill="none" stroke="${Y}" stroke-width="14"/><path d="M2830 880 l35 35 65 -70" fill="none" stroke="${Y}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></g>
 `},

{dir:'2027-01-16-water-heater',tag:'TIPS RUMAH',kick:'sebelum dinding siap...',fs:88,
 hook:'Nak pasang water heater?<br><span class="hl">paip &amp; wiring</span><br>dah dirancang?',
 svg:defs+`
 <!-- dinding jubin S3 -->
 <rect x="2200" y="180" width="1000" height="1020" fill="url(#tile)"/>
 <!-- kabel elektrik bersambung -->
 <path d="M640 690 V640 H1560" fill="none" stroke="${D}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
 <path d="M640 690 V640 H1560" fill="none" stroke="${Y}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
 <!-- paip panas & sejuk bersambung -->
 <g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="M460 1000 V1080 H2440 Q2480 1080 2480 1040 V700" stroke="${D}" stroke-width="34"/><path d="M460 1000 V1080 H2440 Q2480 1080 2480 1040 V700" stroke="#ff5a4e" stroke-width="22"/>
  <path d="M560 1000 V1140 H2520 Q2560 1140 2560 1100 V700" stroke="${D}" stroke-width="34"/><path d="M560 1000 V1140 H2520 Q2560 1140 2560 1100 V700" stroke="#4fb6ff" stroke-width="22"/>
 </g>
 <!-- water heater S1 -->
 <g filter="url(#sh)"><rect x="340" y="660" width="340" height="350" rx="40" fill="${W}" stroke="${D}" stroke-width="5"/>
 <rect x="400" y="720" width="220" height="90" rx="14" fill="${D}"/><text x="510" y="790" font-family="Anton" font-size="62" fill="${Y}" text-anchor="middle">38°</text>
 <circle cx="450" cy="900" r="34" fill="${B}"/><circle cx="570" cy="900" r="34" fill="${Y}"/></g>
 <!-- suis & soket S2 -->
 <g filter="url(#sh)"><rect x="1460" y="420" width="400" height="420" rx="40" fill="${W}"/>
 <rect x="1520" y="480" width="280" height="160" rx="20" fill="${L}"/><rect x="1590" y="500" width="140" height="120" rx="16" fill="${D}"/><rect x="1610" y="510" width="100" height="56" rx="10" fill="${Y}"/>
 <circle cx="1560" cy="760" r="16" fill="#ff5a4e"/></g>
 <path d="M1700 680 l-60 120 h50 l-30 110 90 -150 h-55 l40 -80z" fill="${Y}"/>
 <path d="M1660 840 V1000" stroke="${Y}" stroke-width="12" stroke-dasharray="20 14"/>
 <!-- shower S3 -->
 <g filter="url(#sh)"><rect x="2430" y="640" width="180" height="90" rx="30" fill="${B}"/><circle cx="2520" cy="685" r="26" fill="${Y}"/>
 <path d="M2520 640 V330 H2860" fill="none" stroke="#8e9bb2" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
 <path d="M2780 330 h180 l-30 70 h-120 z" fill="${B}"/></g>
 <g fill="#4fb6ff">${[...Array(15)].map((_,i)=>{const x=2810+(i%5)*26,y=450+Math.floor(i/5)*150+(i%2)*40;return `<path d="M${x} ${y} q-10 22 0 30 q10 -8 0 -30z"/>`}).join('')}</g>
 <g fill="none" stroke="${Y}" stroke-width="10" stroke-linecap="round" opacity=".9"><path d="M3010 520 q-20 -30 0 -60 t0 -60"/><path d="M3070 560 q-20 -30 0 -60 t0 -60"/></g>
 `},

{dir:'2027-01-18-keselamatan-ke-site',tag:'CARA KAMI KERJA',kick:'nak tengok progress?',fs:100,
 hook:'Owner nak datang site?<br><span class="hl">aspek keselamatan</span><br>apa perlu jaga?',
 svg:defs+`
 <!-- pita amaran bersambung -->
 <path d="M0 1050 L3240 1010 V1080 L0 1120 Z" fill="url(#haz)" stroke="${D}" stroke-width="4"/>
 <!-- kon di sempadan slide -->
 ${[1080,2160].map(x=>`<g filter="url(#sh)"><path d="M${x-110} 1210 h220 l-30 -20 h-160z" fill="${D}"/><path d="M${x-80} 1190 L${x-22} 800 h44 L${x+80} 1190z" fill="${Y}"/><path d="M${x-55} 1020 h110 l-10 -70 h-90z M${x-38} 900 h76 l-6 -45 h-64z" fill="${W}"/></g>`).join('')}
 <!-- topi keselamatan S1 -->
 <g filter="url(#sh)"><path d="M230 960 C230 700 420 620 520 620 C620 620 810 700 810 960 Z" fill="${Y}"/>
 <path d="M150 960 H900 Q900 1010 850 1010 H200 Q150 1010 150 960Z" fill="#d9ab00"/><path d="M470 625 h100 v330 h-100z" fill="#ffd94a"/><path d="M300 960 C300 800 360 720 420 690" stroke="#ffe27a" stroke-width="16" fill="none" stroke-linecap="round"/></g>
 <!-- jaket keselamatan S2 -->
 <g filter="url(#sh)"><path d="M1420 260 L1560 220 Q1620 320 1620 320 Q1620 320 1680 220 L1820 260 L1900 420 L1840 460 L1840 900 H1400 V460 L1340 420Z" fill="${Y}"/>
 <rect x="1400" y="620" width="440" height="40" fill="${W}"/><rect x="1400" y="760" width="440" height="40" fill="${W}"/><path d="M1620 320 V900" stroke="#d9ab00" stroke-width="8"/></g>
 <!-- telefon S3 -->
 <g filter="url(#sh)"><rect x="2520" y="200" width="420" height="780" rx="56" fill="${D}"/><rect x="2545" y="240" width="370" height="700" rx="36" fill="${W}"/></g>
 <rect x="2545" y="240" width="370" height="90" rx="36" fill="${B}"/><rect x="2545" y="300" width="370" height="30" fill="${B}"/><circle cx="2600" cy="288" r="24" fill="${Y}"/>
 <rect x="2570" y="370" width="250" height="90" rx="24" fill="${L}"/><rect x="2640" y="490" width="250" height="90" rx="24" fill="${Y}"/><rect x="2570" y="610" width="200" height="90" rx="24" fill="${L}"/>
 <path d="M2800 560 l14 14 24 -28 M2830 560 l14 14 24 -28" stroke="${B}" stroke-width="7" fill="none" stroke-linecap="round"/>
 `},

{dir:'2027-01-28-lampu-outdoor',tag:'TIPS RUMAH',kick:'tips bina rumah...',fs:104,
 hook:'Lampu outdoor cantik,<br><span class="hl">tapi tahan</span><br>hujan ke?',
 svg:defs+`
 ${rain(20,1060,600,1180,'#8fb4f2',.8,3)}
 ${rain(1100,2140,140,1180,'#ffffff',.45,7)}
 ${rain(2180,3240,140,1180,'#8fb4f2',.8,11,(x,y)=>x>2290 && y>200)}
 <!-- dinding luar bersambung -->
 <rect x="0" y="1180" width="3240" height="40" fill="${D}"/>
 <path d="M0 760 H3240" stroke="#9aa7bd" stroke-width="12"/>
 <!-- lampu dinding S1 -->
 <g filter="url(#sh)"><rect x="480" y="690" width="120" height="180" rx="16" fill="${D}"/><path d="M600 760 H660" stroke="${D}" stroke-width="18"/>
 <path d="M640 690 h140 l-20 220 h-100z" fill="${W}" stroke="${D}" stroke-width="10"/><circle cx="710" cy="800" r="40" fill="${Y}"/><path d="M630 690 h160 l-30 -40 h-100z" fill="${D}"/></g>
 <g fill="#8fb4f2">${[[690,600],[760,620],[820,700],[600,640]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="10"/>`).join('')}</g>
 <!-- perisai IP S2 -->
 <g filter="url(#sh)"><path d="M1620 280 L1900 380 V640 C1900 820 1760 920 1620 980 C1480 920 1340 820 1340 640 V380Z" fill="${Y}"/></g>
 <path d="M1620 430 q-90 130 -90 200 a90 90 0 0 0 180 0 q0 -70 -90 -200z" fill="${B}"/>
 <text x="1620" y="900" font-family="Anton" font-size="110" fill="${D}" text-anchor="middle">IP65</text>
 <!-- anjung & lampu terlindung S3 -->
 <g filter="url(#sh)"><path d="M2300 300 L3240 160 V300 L2330 380Z" fill="${B}"/><path d="M2300 300 L2330 380 L2310 400 L2280 310Z" fill="${D}"/></g>
 <path d="M2760 720 L2620 1180 H3100 L2960 720Z" fill="${Y}" opacity=".25"/>
 <g filter="url(#sh)"><rect x="2780" y="520" width="140" height="70" rx="12" fill="${D}"/><path d="M2790 590 h120 l-20 150 h-80z" fill="${W}" stroke="${D}" stroke-width="10"/><circle cx="2850" cy="665" r="34" fill="${Y}"/></g>
 `},

{dir:'2027-01-29-update-isu-site',tag:'CARA KAMI KERJA',kick:'tanda kami telus...',fs:92,
 hook:'Kalau ada isu site,<br><span class="hl">apa maklumat</span><br>perlu ada dalam update?',
 svg:defs+`
 <!-- garis masa bersambung -->
 <path d="M60 1040 H3180" stroke="${Y}" stroke-width="22" stroke-linecap="round"/>
 ${[620,1400,1900,2700].map(x=>`<circle cx="${x}" cy="1040" r="40" fill="${W}" stroke="${D}" stroke-width="10"/>`).join('')}
 <!-- telefon + notifikasi S1 -->
 <g filter="url(#sh)"><rect x="450" y="620" width="340" height="360" rx="44" fill="${D}"/><rect x="472" y="650" width="296" height="330" rx="26" fill="${W}"/></g>
 <path d="M620 690 L710 850 H530Z" fill="${Y}" stroke="${D}" stroke-width="8" stroke-linejoin="round"/><path d="M620 750 V800 M620 822 V826" stroke="${D}" stroke-width="12" stroke-linecap="round"/>
 <rect x="510" y="890" width="220" height="24" rx="12" fill="${L}"/>
 <!-- lokasi & tindakan S2 -->
 <g filter="url(#sh)"><path d="M1400 940 C1300 820 1260 760 1260 690 a140 140 0 0 1 280 0 c0 70 -40 130 -140 250z" fill="${Y}"/></g><circle cx="1400" cy="690" r="54" fill="${B}"/>
 <g filter="url(#sh)" transform="rotate(-40 1900 760)"><rect x="1870" y="640" width="60" height="300" rx="20" fill="${W}"/><path d="M1820 560 a80 80 0 1 0 160 0 l-40 0 0 50 -80 0 0 -50z" fill="${W}"/></g>
 <text x="1400" y="1160" font-family="Anton" font-size="56" fill="${W}" text-anchor="middle">LOKASI</text>
 <text x="1900" y="1160" font-family="Anton" font-size="56" fill="${W}" text-anchor="middle">TINDAKAN</text>
 <text x="620" y="1160" font-family="Anton" font-size="56" fill="${D}" text-anchor="middle">ISU</text>
 <!-- status S3 -->
 <g filter="url(#sh)"><rect x="2420" y="300" width="560" height="600" rx="40" fill="${W}" stroke="${D}" stroke-width="5"/></g>
 <circle cx="2700" cy="490" r="120" fill="${B}"/><path d="M2640 490 l40 40 80 -90" fill="none" stroke="${W}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
 <rect x="2480" y="680" width="440" height="40" rx="20" fill="${L}"/><rect x="2480" y="680" width="330" height="40" rx="20" fill="${Y}"/>
 <rect x="2480" y="760" width="300" height="24" rx="12" fill="${L}"/><rect x="2480" y="810" width="220" height="24" rx="12" fill="${L}"/>
 <text x="2700" y="1160" font-family="Anton" font-size="56" fill="${D}" text-anchor="middle">STATUS</text>
 `},
];
