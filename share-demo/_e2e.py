# -*- coding: utf-8 -*-
"""Generate a temporary e2e copy of index.html that exercises the UI and prints a result line."""
import pathlib
HERE = pathlib.Path(__file__).parent
s = (HERE / 'index.html').read_text(encoding='utf-8')
TEST = r"""
<pre id="E2E" style="display:none"></pre>
<script>
(function(){
 var R=[],$=function(i){return document.getElementById(i);};
 function ok(k,v){R.push(k+'='+(v?'OK':'FAIL'));}
 function q(s){return document.querySelectorAll(s);}
 // ---- structure
 ok('NODES19',q('#nodes .tn').length===19);
 ok('EDGES22',q('#edges .edge').length===22);
 ok('BANDS6',q('#bands [data-band]').length===6);
 ok('CHAIN5',q('#bands .chain').length===5);
 ok('CHUNKS42',D.chunks.length===42);
 ok('PAIRS8',D.pairs.length===8);
 ok('GROUPS6',M.groups.length===6);
 ok('TITLE', $('h1').textContent.indexOf('配置清单')>=0);
 ok('QALABEL42', $('qaLabel').textContent.indexOf('42 条')>=0);
 ok('CARD_TEXT', q('#nodes .c1')[0].textContent.length>0);
 ok('NO_GRID_LEGACY', M.legendNote.indexOf('电压')<0 && $('info').textContent.indexOf('不再使用电压')>=0);
 // ---- BOM list modal
 $('openList').click();
 ok('LIST_OPEN',!$('listModal').hidden);
 ok('LIST_ROWS19',q('#listBody [data-locate]').length===19);
 ok('LIST_GROUPS6',q('#listBody .gl-h').length===6);
 var loc=q('#listBody [data-locate="GPU-01"]')[0];loc.click();
 ok('LIST_LOC_CLOSE',$('listModal').hidden);
 ok('LIST_LOC_SEL',$('dmeta').textContent.indexOf('图形算力')>=0);
 // ---- best-match modal
 $('openPairs').click();
 ok('PAIR_OPEN',!$('pairModal').hidden);
 ok('PAIR_ROWS8',q('#pairBody table.pt tr').length===9);
 ok('PAIR_BEST',$('pairBody').textContent.indexOf('综合最优选')>=0);
 ok('PAIR_BESTROW',q('#pairBody table.pt tr.best').length===1);
 window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}));
 ok('ESC_CLOSE',$('pairModal').hidden);
 // ---- band header jumps to list
 var band=q('#bands [data-open]')[0];
 band.dispatchEvent(new MouseEvent('click',{bubbles:true}));
 ok('BAND_OPEN',!$('listModal').hidden);
 q('#listModal [data-close]')[0].click();
 ok('MODAL_X_CLOSE',$('listModal').hidden);
 // ---- drag + edge sync + restore
 var g=q('#nodes .tn')[0],before=g.getAttribute('transform');
 var edge0=q('#edges .edge')[0].getAttribute('d');
 var r=g.getBoundingClientRect();
 var mk=function(t,x,y){return new MouseEvent(t,{bubbles:true,clientX:x,clientY:y});};
 g.dispatchEvent(mk('mousedown',r.left+6,r.top+6));
 window.dispatchEvent(mk('mousemove',r.left+96,r.top+66));
 window.dispatchEvent(mk('mouseup',r.left+96,r.top+66));
 ok('DRAG_MOVED',g.getAttribute('transform')!==before);
 ok('EDGE_SYNC',q('#edges .edge')[0].getAttribute('d')!==edge0);
 $('zlayout').click();
 ok('RESTORE',g.getAttribute('transform')===before);
 // ---- search / group filter
 $('search').value='650W';$('go').click();
 ok('SEARCH_LOCATE',$('dmeta').textContent.indexOf('PSU-01')>=0);
 var cb=q('[data-g="输出与外设"]')[0];cb.checked=false;cb.onchange();
 var mon=q('#nodes .tn')[ix.get('MON-01')];
 ok('GROUP_FILTER',mon.style.display==='none');
 cb.checked=true;cb.onchange();
 ok('GROUP_UNFILTER',mon.style.display==='');
 // ---- RAG: relevant question
 $('q').value='CPU 和显卡怎么搭配最优选？';$('send').click();
 setTimeout(function(){
  ok('ANSWER_BEST',$('answer').textContent.indexOf('综合最优结论')>=0);
  ok('ANSWER_CTX',$('answer').textContent.indexOf('设备上下文')>=0);
  ok('CITES>0',q('#cites details.cite').length>0);
  ok('PIPE5',q('#pipe details').length===5);
  ok('HIST',q('#hist .q-link').length>0);
  // ---- RAG: unrelated question must fall back
  $('q').value='今天天气怎么样';$('send').click();
  setTimeout(function(){
   ok('NO_COVER',$('answer').textContent.indexOf('资料未覆盖')>=0);
   ok('NO_CITES',q('#cites details.cite').length===0);
   var pre=$('E2E');pre.textContent='E2E_RESULT '+R.join('|');pre.style.display='block';
  },4200);
 },4200);
})();
</script>
"""
out = s.replace('</body>', TEST + '</body>')
(HERE / '_e2e.html').write_text(out, encoding='utf-8')
print('e2e_uri=' + (HERE / '_e2e.html').as_uri())
