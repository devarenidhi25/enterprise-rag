import { useMemo } from "react";

function Inline({ text }) {
  const pieces = text.split(/(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^\s)]+\))/g).filter(Boolean);
  return pieces.map((p,i)=>{
    if (p.startsWith("**")) return <strong key={i}>{p.slice(2,-2)}</strong>;
    if (p.startsWith("*") && p.endsWith("*")) return <em key={i}>{p.slice(1,-1)}</em>;
    if (p.startsWith("`")) return <code key={i}>{p.slice(1,-1)}</code>;
    const link=p.match(/^\[([^\]]+)\]\(([^)]+)\)$/); if(link && /^https?:/.test(link[2])) return <a key={i} href={link[2]} target="_blank" rel="noreferrer">{link[1]}</a>;
    return p;
  });
}

export function Markdown({ content = "" }) {
  const blocks=useMemo(()=>{
    const lines=content.replace(/\\([*_#`])/g,"$1").split(/\r?\n/); const out=[]; let i=0;
    while(i<lines.length){let line=lines[i].trim(); if(!line){i++;continue;}
      if(line.startsWith("````")||line.startsWith("```")){const lang=line.slice(3).trim(); const code=[]; i++; while(i<lines.length&&!lines[i].trim().startsWith("```"))code.push(lines[i++]); i++; out.push(<pre key={i} className="md-code"><code data-language={lang}>{code.join("\n")}</code></pre>);continue;}
      const h=line.match(/^(#{1,4})\s+(.+)$/); if(h){const Tag=`h${Math.min(h[1].length+1,5)}`;out.push(<Tag key={i}><Inline text={h[2]}/></Tag>);i++;continue;}
      if(/^\|.+\|$/.test(line)&&i+1<lines.length&&/^\|?\s*:?-+/.test(lines[i+1].trim())){const headers=line.split("|").slice(1,-1).map(x=>x.trim()); i+=2;const rows=[];while(i<lines.length&&/^\|.+\|$/.test(lines[i].trim())){rows.push(lines[i].split("|").slice(1,-1).map(x=>x.trim()));i++;}out.push(<div className="md-table-wrap" key={i}><table><thead><tr>{headers.map((x,j)=><th key={j}><Inline text={x}/></th>)}</tr></thead><tbody>{rows.map((r,j)=><tr key={j}>{headers.map((_,k)=><td key={k}><Inline text={r[k]||""}/></td>)}</tr>)}</tbody></table></div>);continue;}
      if(/^\s*([-*+] |\d+[.)] )/.test(line)){const ordered=/^\d+[.)] /.test(line);const items=[];while(i<lines.length&&/^\s*([-*+] |\d+[.)] )/.test(lines[i].trim())){items.push(lines[i++].trim().replace(/^([-*+] |\d+[.)] )/,""));}const Tag=ordered?"ol":"ul";out.push(<Tag key={i}>{items.map((x,j)=><li key={j}><Inline text={x}/></li>)}</Tag>);continue;}
      const para=[line];i++;while(i<lines.length&&lines[i].trim()&&!/^(#{1,4}\s|```|\s*([-*+] |\d+[.)] ))/.test(lines[i]))para.push(lines[i++].trim());out.push(<p key={i}><Inline text={para.join(" ")}/></p>);
    }return out;
  },[content]);
  return <div className="markdown-answer">{blocks}</div>;
}
