const CAST={
 him:{skin:'#7a4a2e',nose:'#5a331e',top:'#2f7a7e',acc:'#f2b631',pants:'#3b3a48',shoe:'#f4f1ea',
  back:()=>'',
  head:`<path d="M-54,-6 Q0,16 54,-6 L66,-118 Q70,-184 0,-186 Q-70,-184 -66,-118 Z" fill="SK" ${ln}/>
        <path d="M-66,-96 a14,18 0 1 0 0,30 M66,-96 a14,18 0 1 1 0,30" fill="SK" ${ln}/>`,
  hair:`<path d="M-70,-118 L-68,-196 Q0,-222 68,-196 L70,-118 Q62,-152 34,-156 Q0,-140 -34,-156 Q-62,-152 -70,-118 Z" fill="${K}" ${ln}/>`,
  eyeY:-100,eyeX:27,eyeR:[19,24],brow:-138},
 neu:{skin:'#d9a074',nose:'#a8714a',top:'#f2b631',acc:'#e0785f',pants:'#2d4a6e',shoe:'#e0785f',
  back:()=>[[-92,-110,46],[92,-110,46],[-84,-40,40],[84,-40,40],[-60,-180,52],[60,-180,52],[0,-200,56]].map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${K}" ${ln}/>`).join(''),
  head:`<ellipse cx="0" cy="-88" rx="68" ry="86" fill="SK" ${ln}/>
        <circle cx="-66" cy="-52" r="15" fill="none" stroke="#f2b631" stroke-width="7"/><circle cx="66" cy="-52" r="15" fill="none" stroke="#f2b631" stroke-width="7"/>`,
  hair:[[-50,-160,30],[-18,-176,32],[18,-176,32],[50,-160,30],[-70,-130,22],[70,-130,22]].map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${K}"/>`).join(''),
  eyeY:-98,eyeX:28,eyeR:[20,22],brow:-128,glasses:1},
 her:{skin:'#f0c4a0',nose:'#c98f6c',top:'#8a5cf0',acc:'#f4f1ea',pants:'#22212b',shoe:'#22212b',
  back:()=>`<path d="M-86,40 L-88,-130 Q-86,-212 0,-214 Q86,-212 88,-130 L86,40 Q0,56 -86,40 Z" fill="${K}" ${ln}/>`,
  head:`<path d="M-50,-4 Q0,12 50,-4 Q66,-70 62,-130 Q56,-186 0,-188 Q-56,-186 -62,-130 Q-66,-70 -50,-4 Z" fill="SK" ${ln}/>`,
  hair:`<path d="M-66,-104 L-66,-150 Q-60,-204 0,-206 Q60,-204 66,-150 L66,-104 Z" fill="${K}" ${ln}/>`,
  eyeY:-82,eyeX:25,eyeR:[18,20],brow:-108}
};
