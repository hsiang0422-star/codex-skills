const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const PORT = process.env.PORT || 8787;
const BASE = (process.env.FBA_API_BASE_URL || '').replace(/\/$/, '');
const KEY = process.env.FBA_API_KEY || '';
const ROOT = path.join(__dirname, 'public');
const types = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript'};
const json = (res, status, value) => { res.writeHead(status, {'content-type':'application/json; charset=utf-8','cache-control':'no-store'}); res.end(JSON.stringify(value)); };
http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/api/transcribe' && req.method === 'POST') {
    if (!BASE || !KEY) return json(res, 503, {error:'�|���]�w���c�֭㪺����A�ȡF�t�u�W���ɤ��i�e�ܥ��֭㪺�~���A�ȡC'});
    try {
      const upstream = await fetch(BASE + '/audio/transcriptions', {method:'POST', headers:{authorization:'Bearer '+KEY, 'content-type':req.headers['content-type']}, body:req, duplex:'half'});
      res.writeHead(upstream.status, {'content-type':'application/json; charset=utf-8','cache-control':'no-store'});
      res.end(await upstream.text());
    } catch { json(res, 502, {error:'����A�ȳs�u����'}); }
    return;
  }
  if (url.pathname === '/api/analyze' && req.method === 'POST') {
    if (!BASE || !KEY) return json(res, 503, {error:'�|���]�w���c�֭㪺 AI ���R�A��'});
    let chunks=[]; for await (const part of req) chunks.push(part);
    let body; try { body=JSON.parse(Buffer.concat(chunks).toString()); } catch { return json(res,400,{error:'JSON �榡���~'}); }
    const prompt='�̥h�ѧO�v�r�Z��z FBA �ƥ�C�u������ܸ�T�A���q���F�ʺ|�񥼴��ѡCABC �ȼg�[��ƹ�C�|�\��u�C�����Ұ��]�A������u���B�ϨҩM���T�w�ʡF���o�E�_�C��X�c�餤�� JSON�A��� date,time,place,people,distal,proximal,behavior,consequence,primary,secondary,want,support,uncertainties�C�v�r�Z�G'+String(body.transcript||'').slice(0,12000);
    try {
      const upstream=await fetch(BASE+'/chat/completions',{method:'POST',headers:{authorization:'Bearer '+KEY,'content-type':'application/json'},body:JSON.stringify({model:process.env.FBA_ANALYSIS_MODEL||'gpt-4o-mini',temperature:0,messages:[{role:'user',content:prompt}]})});
      const result=await upstream.json(); if(!upstream.ok)return json(res,upstream.status,{error:'���R�A�ȿ��~'});
      const text=result.choices?.[0]?.message?.content||'{}'; let analysis; try{analysis=JSON.parse(text)}catch{analysis={raw_analysis:text}}
      return json(res,200,{analysis});
    } catch { return json(res,502,{error:'���R�A�ȳs�u����'}); }
  }
  const relative=url.pathname==='/'?'index.html':decodeURIComponent(url.pathname).replace(/^[/\\]+/,'');
  const file=path.resolve(ROOT,relative); if(!file.startsWith(ROOT))return json(res,403,{error:'forbidden'});
  fs.readFile(file,(err,bytes)=>{if(err){res.writeHead(404);return res.end('Not found')};res.writeHead(200,{'content-type':types[path.extname(file)]||'application/octet-stream','cache-control':'no-store'});res.end(bytes);});
}).listen(PORT,()=>console.log('FBA local server on http://localhost:'+PORT));

