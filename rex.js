const INK='#14121f';
function mouth(m,o,y){ if(o>.12) return `<ellipse cx="0" cy="${y}" rx="${26+o*14}" ry="${7+o*30}" fill="${INK}"/><ellipse cx="0" cy="${y+o*16}" rx="${15+o*6}" ry="${o*11}" fill="#ff7b8a"/>`;
  if(m=='shocked') return `<ellipse cx="0" cy="${y}" rx="18" ry="24" fill="${INK}"/>`;
  if(m=='excited') return `<path d="M-38 ${y-8} Q0 ${y+38} 38 ${y-8} Z" fill="${INK}"/>`;
  return `<path d="M-26 ${y+4} Q0 ${y+(m=='curious'?14:-2)} 26 ${y+4}" stroke="${INK}" stroke-width="8" fill="none" stroke-linecap="round"/>`; }
function eyes(m,f,y,dx){ const blink=(f%70)<4; return [-1,1].map(s=>{const x=s*dx;
  if(m=='excited') return `<text x="${x}" y="${y+22}" font-size="66" text-anchor="middle">🤩</text>`.replace('🤩','⭐');
  const r=m=='shocked'?34:27; let e=`<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" stroke="${INK}" stroke-width="5"/><circle cx="${x+(m=='bored'?6:0)}" cy="${y+(m=='bored'?8:0)}" r="${m=='shocked'?8:13}" fill="${INK}"/>`;
  if(blink) e=`<path d="M${x-r} ${y} Q${x} ${y+12} ${x+r} ${y}" stroke="${INK}" stroke-width="7" fill="none"/>`;
  else if(m=='bored') e+=`<path d="M${x-r-3} ${y} A${r+3} ${r+3} 0 0 1 ${x+r+3} ${y} Z" fill="var(--skin)" stroke="${INK}" stroke-width="5"/>`;
  const br={bored:0,curious:s>0?-18:4,shocked:-22,excited:-12}[m]; return e+`<path d="M${x-26} ${y-46+br} L${x+26} ${y-46+br+(m=='shocked'?s*-6:0)}" stroke="${INK}" stroke-width="9" stroke-linecap="round"/>`;}).join(''); }
const rex = (m,o,f)=>`<g style="--skin:#e9dcc0">
   <rect x="-90" y="215" width="180" height="60" fill="#c9bb9b" stroke="${INK}" stroke-width="7"/><rect x="-190" y="270" width="380" height="90" rx="18" fill="#e9dcc0" stroke="${INK}" stroke-width="8"/><path d="M-150 305H150M-150 332H150" stroke="${INK}" stroke-width="10" stroke-dasharray="26 14"/>
   <rect x="-185" y="-170" width="370" height="390" rx="34" fill="#e9dcc0" stroke="${INK}" stroke-width="8"/><rect x="-148" y="-135" width="296" height="265" rx="30" fill="${m=='shocked'?'#ffb3b3':m=='excited'?'#c8ffd4':'#bfe3ff'}" stroke="${INK}" stroke-width="7"/>
   <rect x="40" y="162" width="100" height="20" rx="6" fill="${INK}"/><circle cx="-130" cy="172" r="12" fill="${m=='bored'?'#888':'#ff4d4d'}"/>
   <g style="--skin:#bfe3ff">${eyes(m,f,-40,64)}${mouth(m,o,60)}</g></g>`;
