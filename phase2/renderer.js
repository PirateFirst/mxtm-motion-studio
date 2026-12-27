/*! MXTM Motion Studio · Phase II · deterministic procedural parallax renderer */
(() => {
  "use strict";
  const W=720,H=1280, TAU=Math.PI*2;
  const clamp=(x)=>Math.min(1,Math.max(0,x)), ease=x=>{x=clamp(x);return x*x*(3-2*x)};
  const ink='#101c26', dark='#070e15', cream='#f4ead8', gold='#ebc08a', teal='#65c9c7', sky='#95bdcd';
  const motifs=['workshop','sequence','conductor','archive','atelier'];
  const sets=[
    {head:['A WORKSHOP','COMES ALIVE'],strap:'THE ATELIER THAT LEARNS TO MOVE',foot:'What matters is what the tools can do.',light:[540,585],hue:'#a37047'},
    {head:['FROM SCRIPT','TO SCREEN'],strap:'THE INSTRUMENTS WE ALREADY OWN',foot:'Script. Sequence. Scene. Film.',light:[355,635],hue:'#8c6b56'},
    {head:['ONE','TIMELINE'],strap:'EVERY FRAME HAS A PURPOSE',foot:'Type, camera, light, voice and music.',light:[524,505],hue:'#4d777d'},
    {head:['FAILURE LEAVES','A LESSON'],strap:'SUCCESS LEAVES A TECHNIQUE',foot:'The next film inherits both.',light:[552,548],hue:'#89714e'},
    {head:['THE ATELIER','LEARNS TO MOVE'],strap:'MXTM TECHNOLOGIES',foot:'We are better at getting better faster.',light:[395,681],hue:'#7a6551'}
  ];
  function prng(seed){return () => {seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}}
  const dust=Array.from({length:56},(_,i)=>{const r=prng(8423+i*171);return [r()*800-40,r()*1250,r(),r()]});
  let grain;
  function texture(){
    if(grain)return grain;
    const c=document.createElement('canvas');c.width=c.height=128;const k=c.getContext('2d');const im=k.createImageData(128,128),rand=prng(20717);
    for(let i=0;i<im.data.length;i+=4){const n=rand()>.55?224:22;im.data[i]=im.data[i+1]=im.data[i+2]=n;im.data[i+3]=Math.round(rand()*44)}
    k.putImageData(im,0,0);grain=c;return c;
  }
  function rect(g,x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
  function path(g,pts,fill,stroke,width=1){
    if(!pts.length)return;g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
    if(fill){g.closePath();g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke()}
  }
  function ring(g,x,y,r,stroke,w=1,fill=null){g.beginPath();g.arc(x,y,r,0,TAU);if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.stroke()}}
  function ellipse(g,x,y,rx,ry,stroke,w=1,fill=null){g.beginPath();g.ellipse(x,y,rx,ry,0,0,TAU);if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.stroke()}}
  function shade(g,x,y,r,a,b='#10182000'){const r1=g.createRadialGradient(x,y,1,x,y,r);r1.addColorStop(0,a);r1.addColorStop(1,b);return r1}
  function grad(g,x,y,xx,yy,stops){const q=g.createLinearGradient(x,y,xx,yy);stops.forEach(([p,c])=>q.addColorStop(p,c));return q}
  function text(g,s,x,y,size,color=cream,{mono=false,italic=false,bold=true,align='left',max=600}={}){
    const family=mono?'monospace':'Georgia, serif';
    let n=size;
    g.font=(italic?'italic ':'')+(bold?'700 ':'400 ')+n+'px '+family;
    while(g.measureText(s).width>max&&n>15){n--;g.font=(italic?'italic ':'')+(bold?'700 ':'400 ')+n+'px '+family}
    g.textBaseline='alphabetic';g.textAlign=align;g.fillStyle=color;g.fillText(s,x,y);return n;
  }
  function depth(g,c,d,draw){
    g.save();
    const z=1+c.push*d;
    g.translate(360+c.truck*d,690+c.pedestal*d);g.rotate(c.roll*d);g.scale(z,z);g.translate(-360,-690);
    draw();g.restore();
  }
  function atmosphere(g,p,t,look){
    rect(g,-80,-80,880,1440,grad(g,50,0,590,1250,[[0,'#0a131c'],[.45,ink],[.82,'#17282d'],[1,dark]]));
    const [x,y]=look.light;
    rect(g,-80,-80,880,1440,shade(g,x,y,520,look.hue));
    rect(g,-80,-80,880,1440,shade(g,x-325,y+180,340,'#2948567d'));
    for(let i=0;i<dust.length;i++){const [dx,dy,k,m]=dust[i];const xx=(dx+t*(k-.44)*4+900)%800-40,yy=dy+Math.sin(t*.38+i)*9;rect(g,xx,yy,k*1.5+1,k*1.5+1,m>.75?'#eac99658':'#9bc9d246')}
  }
  function room(g,kind='vault'){
    const v=[380,616];
    path(g,[[-90,245],v,[-90,1090]],'#10202b');
    path(g,[[810,247],v,[810,1060]],'#223238');
    path(g,[[-80,1100],v,[820,1098],[820,1290],[-80,1290]],grad(g,400,640,410,1160,[[0,'#554e3f'],[.64,'#202b2d'],[1,'#08151c']]));
    for(let i=-130;i<=850;i+=94)path(g,[v,[i,1250]],null,'#a389693f',1.5);
    for(let i=1;i<8;i++){const k=(i/8)**1.8,y=619+k*602;path(g,[[v[0]-(v[0]+95)*k,y],[v[0]+(850-v[0])*k,y]],null,'#ddab7440',1.5)}
    for(const [flip,max] of [[false,330],[true,305]]){
      const xx=(x)=>flip?720-x:x;
      for(let i=0;i<5;i++){
        const k=i/4,x=xx(15+k*max),y=300+k*272,b=1000-k*355;
        path(g,[[x-8,y],[x+7,y+10],[x+7,b-7],[x-8,b]],i%2?'#282b29':'#1d2630','#edbf7834',1);
        if(i<4&&kind!=='archive') path(g,[[x+7,y+60],[x+27,y+71],[x+27,y+145],[x+7,y+151]],'#a16c414f','#dfae755d',1);
      }
    }
    if(kind==='vault'){
      for(let i=0;i<5;i++) {
        let rx=310-i*40,ry=220-i*28;
        g.beginPath();g.ellipse(380,614,rx,ry,0,Math.PI,TAU);g.lineWidth=i===0?5:2;g.strokeStyle=i===0?'#deab6b7e':'#c7a17546';g.stroke();
      }
    }
  }
  function folio(g,x,y,w,h,rot,face,stamp=''){
    g.save();g.translate(x,y);g.rotate(rot);
    path(g,[[12,12],[w+14,13],[w+11,h+17],[12,h+14]],'#0007');
    const bg=grad(g,0,0,w,h,[[0,face],[1,'#644d38']]);
    path(g,[[0,0],[w-13,0],[w,14],[w,h],[0,h]],bg,'#edc899',1.6);
    if(stamp)text(g,stamp,14,30,Math.max(13,w*.12),'#1d2528',{mono:true,max:w-24});
    for(let i=0;i<5;i++)path(g,[[14,44+i*(h-52)/6],[w-18-(i%3)*w*.08,44+i*(h-52)/6]],null,'#382e293c',1.8);
    rect(g,15,h-19,w*.52,2,'#443d29ab');g.restore();
  }
  function compass(g,x,y,r,angle=0){
    g.save();g.translate(x,y);g.rotate(angle);
    ring(g,0,0,r,null,1,'#142529');ring(g,0,0,r,'#efc179',4);
    ring(g,0,0,r*.86,'#dea6618c',1.2);
    for(let i=0;i<32;i++){const a=i*TAU/32,k=i%4===0?.72:.81;path(g,[[Math.cos(a)*r*k,Math.sin(a)*r*k],[Math.cos(a)*r*.9,Math.sin(a)*r*.9]],null,i%4===0?'#e7b976':'#9f7b4e',i%4===0?1.8:1)}
    for(let i=0;i<8;i++){const a=i*TAU/8,R=(i%2?.56:.76)*r,s=r*.13,p=[Math.cos(a)*R,Math.sin(a)*R],l=[Math.cos(a-Math.PI/2)*s,Math.sin(a-Math.PI/2)*s],b=[Math.cos(a+Math.PI/2)*s,Math.sin(a+Math.PI/2)*s];path(g,[[0,0],l,p],i%2?'#789d9e':'#d1a161');path(g,[[0,0],b,p],i%2?'#36595d':'#775539')}
    ring(g,0,0,r*.09,'#f7c985',2,'#081319');g.restore();
  }
  function workshop(g,c,p,t){
    depth(g,c,.22,()=>room(g));
    depth(g,c,.45,()=>{
      const sun=grad(g,390,650,574,367,[[0,'#adc2b5'],[.55,'#f8d3a0'],[1,'#e9a862']]);
      path(g,[[459,373],[550,397],[547,665],[457,638]],sun,'#dba76c',4);
      path(g,[[463,608],[492,602],[522,609],[547,594],[547,661],[460,636]],'#7c8b746e');
      for(let i=1;i<4;i++)path(g,[[458+i*22,380],[458+i*22,649]],null,'#625745',4);
      path(g,[[460,465],[548,489]],null,'#6b5846',5);path(g,[[460,537],[548,561]],null,'#6b5846',5);
      path(g,[[452,397],[548,415],[323,751],[164,816],[139,791]],grad(g,495,420,202,813,[[0,'#ffd59984'],[.75,'#f6bd6859'],[1,'#edbe6a05']]));
      path(g,[[470,555],[526,574],[380,768],[273,790]],grad(g,476,568,280,800,[[0,'#edb67a77'],[1,'#fbe0aa06']]));
      rect(g,210,615,155,14,'#283132')
    });
    depth(g,c,.8,()=>{
      const light=g.createRadialGradient(431,570,5,431,570,170);light.addColorStop(0,'#e7a759a5');light.addColorStop(1,'#ffd17c00');rect(g,245,400,370,360,light);
      path(g,[[425,767],[463,598],[432,535]],null,'#a2794e',8);
      path(g,[[433,511],[471,514],[491,554],[420,568],[419,543]],'#3d3b32','#bc9055',2);
      path(g,[[422,557],[491,550],[479,565],[427,572]],'#ffd3a0');
      path(g,[[185,751],[502,731],[662,836],[110,892]],grad(g,300,746,340,873,[[0,'#e8bd80'],[1,'#70543f']]),'#b58b5c',3);
      path(g,[[110,892],[662,836],[641,875],[106,919]],'#252524','#977048',2);
      folio(g,240,759,176,102,-.06,'#c5a275','SCRIPT');
      ellipse(g,453,804,70,24,'#514a39',4,'#1f2a2e');compass(g,453,785,47,-.2+p*.26);
      path(g,[[190,828],[239,817],[244,821],[191,833]],'#d5ae77');
    });
    depth(g,c,1.28,()=>{path(g,[[-90,350],[52,414],[37,918],[2,1072],[-97,1115]],'#0a161d','#73614b68',1);path(g,[[655,996],[773,934],[800,1320],[585,1320]],'#0a171c','#937a4e50',1.5)});
  }
  function card(g,x,y,w,h,angle,label,i,q){
    g.save();g.translate(x,y);g.rotate(angle);
    const shadeColor=['#a3845d','#678084','#546e72','#2d4446'][i];
    path(g,[[10,18],[w+18,18],[w+17,h+19],[10,h+21]],'#020609a8');
    path(g,[[0,0],[w,0],[w,h],[0,h]],grad(g,15,0,w,h,[[0,shadeColor],[1,'#15232a']]),'#d6a878',2.4);
    rect(g,0,0,w,12,'#ac7d4b');
    if(i===0){
      for(let j=0;j<10;j++)path(g,[[22,57+j*10],[w-(j%3)*13-24,57+j*10]],null,'#edd4a07d',j%4?1.5:2.7);
    } else if(i===1){
      for(let j=0;j<3;j++){rect(g,17,46+j*45,w-35,37,'#1d3541');path(g,[[24,75+j*45],[52,57+j*45],[86,72+j*45],[122,52+j*45],[w-23,73+j*45]],null,'#84c0c4a6',2)}
    } else {
      path(g,[[12,h-45],[w*.42,61],[w*.66,78],[w-12,h-45]],'#28433d','#78ada278',2);
      ring(g,w*.68,62,14,null,1,'#d28d51');
      if(i===3) for(let j=0;j<10;j++){rect(g,8,25+j*13,4,5,'#e8c99bc7');rect(g,w-12,25+j*13,4,5,'#e8c99bc7')}
    }
    rect(g,14,h-40,w-28,24,'#16191acb');text(g,label,22,h-22,16,i===3?gold:cream,{mono:true,max:w-42});
    rect(g,14,h-10,(w-28)*q,2,i===3?gold:teal);g.restore();
  }
  function sequence(g,c,p,t){
    depth(g,c,.20,()=>room(g));
    depth(g,c,.40,()=>{
      path(g,[[-50,903],[402,558],[772,706],[721,1100]],'#223038','#a58259',2);
      for(let i=0;i<7;i++)path(g,[[135+i*47,775-i*17],[464+i*35,1003-i*12]],null,'#d4a26942',1.4);
      for(let i=0;i<3;i++)path(g,[[50,969-i*49],[646,938-i*60]],null,'#7bb7bb81',2);
    });
    const items=[['SCRIPT',86,583,-.19,.62],['SEQUENCE',243,534,-.09,.82],['SCENE',391,559,.04,1],['FILM',461,709,.13,1.21]];
    items.forEach(([lbl,x,y,a,z],i)=>depth(g,c,z,()=>{const q=ease(p*3-i*.37);card(g,x+27*(1-q),y+69*(1-q),158,212,a,lbl,i,q);}));
    depth(g,c,1.3,()=>{path(g,[[-50,959],[97,881],[164,918],[113,1041],[-50,1122]],'#0a171e','#af91645a',2);path(g,[[570,1022],[805,933],[827,1280],[615,1280]],'#0d1c23','#715c44',2)});
  }
  function conductor(g,c,p,t){
    depth(g,c,.20,()=>room(g,'timeline'));
    depth(g,c,.48,()=>{for(let i=0;i<10;i++){const y=437+i*51;path(g,[[64,y+99],[635,y-84]],null,i%2?'#78aba956':'#c29d6468',2);path(g,[[635,y-84],[795,y+13]],null,'#75a6a63b',1.5)}});
    depth(g,c,.82,()=>{
      const tones=['#dcb681','#386c91','#bd815d','#65b1ae','#9e9f87'];
      const labels=['TYPE','CAMERA','LIGHT','VOICE','MUSIC'];
      g.save();g.translate(65,528);g.transform(1,-.19,.33,1,0,0);
      path(g,[[0,0],[517,0],[517,373],[0,373]],grad(g,0,0,510,370,[[0,'#33484c'],[1,'#13252f']]),'#9a886a',3);
      for(let i=0;i<5;i++){
        const y=37+i*61;
        rect(g,18,y-3,482,43,'#0e2330');text(g,labels[i],31,y+25,15,'#d7d6c3',{mono:true,max:82});
        for(let j=0;j<4;j++){
          const x=128+j*86+(i%2)*6; rect(g,x,y+4,58+(j%2)*14,26,tones[i]);
          if(i>=3)for(let k=0;k<13;k++){const d=4+13*Math.abs(Math.sin(k*.9+i+j+t*.2));rect(g,x+5+k*3.7,y+17-d/2,1.1,d,'#14252fc4')}
          else path(g,[[x+6,y+23],[x+22,y+16],[x+49,y+20]],null,'#17272cc1',2);
        }
      }
      const beam=135+330*ease(p);
      rect(g,beam-3,16,30,325,grad(g,beam-3,20,beam+25,20,[[0,'#ffdda3c7'],[1,'#eab98100']]));
      rect(g,beam,15,2.5,318,'#ffd69c');path(g,[[beam-8,13],[beam+9,13],[beam,23]],gold);
      g.restore();
    });
    depth(g,c,1.25,()=>{path(g,[[612,905],[738,805],[789,850],[750,1280],[525,1280]],'#091820','#5c73697d',2);path(g,[[-80,945],[87,956],[159,1057],[-80,1150]],'#07161e','#8c7b5780',2)});
  }
  function vault(g,c,p,t){
    depth(g,c,.18,()=>room(g,'archive'));
    depth(g,c,.45,()=>{
      for(const side of [0,1])for(let i=0;i<6;i++){
        const x=side?444+i*13:62+i*14, y=483+i*30;
        path(g,[[x,y],[x+187,y-12],[x+189,y+27],[x,y+45]],i%2?'#172b32':'#30403e','#a78c5c60',2);
        rect(g,x+18,y+12,29,3,i%2?'#b17a49':'#74a39d');
      }
      rect(g,326,455,52,367,'#17292d');rect(g,347,476,3,331,'#d4a76473');
    });
    depth(g,c,.87,()=>{
      path(g,[[124,797],[474,732],[643,822],[185,949]],'#483e32','#c49a65',3);
      folio(g,160,725,164,177,-.08,'#b37d60','LESSON');
      folio(g,367,698,167,177,.11,'#c7a479','TECHNIQUE');
      const x=194+291*ease(p);
      ring(g,x,823,13,null,1,'#f2bb7664');ring(g,x,823,3.5,null,1,'#fff3c6');
      path(g,[[186,823],[487,823]],null,'#e9bd7f66',1);
    });
    depth(g,c,1.35,()=>{path(g,[[-70,333],[44,391],[42,980],[-51,1150]],'#0a1721','#a0834966',2);path(g,[[657,302],[835,392],[818,1210],[653,1081]],'#0a191e','#9b7d4e60',2)});
  }
  function atelier(g,c,p,t){
    depth(g,c,.18,()=>room(g));
    depth(g,c,.48,()=>{for(let i=0;i<4;i++){g.beginPath();g.ellipse(364,689,275-i*30,319-i*35,0,Math.PI,TAU);g.strokeStyle=i%2?'#817252':'#bf9266';g.lineWidth=i%2?4:9;g.stroke()}rect(g,136,714,465,277,shade(g,367,777,281,'#cf8f546c'));});
    depth(g,c,.88,()=>{
      ellipse(g,363,916,179,26,'#cd9a6c45',2,'#070f13');ellipse(g,363,886,163,20,'#c49762',3,'#382f29');
      path(g,[[220,879],[229,846],[491,846],[505,879]],'#4b4338','#b18658',2);
      ellipse(g,364,849,135,24,'#dfb17f',3,'#493e33');
      const r=133+7*Math.sin(p*Math.PI);
      g.save();g.translate(365,686);g.transform(1,-.06,.13,.93,0,0);ring(g,0,0,r+12,'#dda66f5d',2);compass(g,0,0,r,-.40+ease(p)*.34);g.restore();
      path(g,[[365,795],[365,865]],null,'#d3a27394',3);
    });
    depth(g,c,1.23,()=>{path(g,[[-100,857],[92,850],[141,998],[61,1250],[-100,1240]],'#0a151d','#7d6850a6',2);path(g,[[622,918],[802,849],[820,1240],[577,1300]],'#0a151d','#7d6850a6',2)});
  }
  const sceneDraw=[workshop,sequence,conductor,vault,atelier];
  function approvedMedia(g,a,shot,p){
    if(!a)return false;
    const width=a.videoWidth||a.naturalWidth||0,height=a.videoHeight||a.naturalHeight||0;
    if(!width||!height||(a.readyState!=null&&a.readyState<2))return false;
    const z=Math.max(W/width,H/height)*(1+p*.04);
    g.drawImage(a,(W-width*z)*.5,(H-height*z)*.52,width*z,height*z);
    return true;
  }
  function label(g,look,shot,t,p,index,source){
    const top=grad(g,0,0,0,505,[[0,'#070e18'],[.62,'#0a121ac9'],[1,'#10172000']]);rect(g,0,0,W,505,top);
    const lower=grad(g,0,861,0,1280,[[0,'#090f1700'],[.52,'#081219dd'],[1,'#071119']]);rect(g,0,861,W,419,lower);
    rect(g,44,116,632,1,'#aa895c9d');
    text(g,'MXTM MOTION STUDIO',44,90,19,gold,{mono:true,max:540});
    text(g,'0'+(index+1)+' / 05',675,90,15,cream,{mono:true,align:'right',max:134});
    const title=Array.isArray(shot.headline)?shot.headline:
      Array.isArray(shot.overlay?.title)?shot.overlay.title:look.head;
    g.save();g.translate(0,(1-ease((t-shot.start)*3))*5);
    for(let i=0;i<title.slice(0,2).length;i++) text(g,title[i],42,213+i*89,81,i===0?cream:gold,{max:636});
    g.restore();
    let strap=look.strap;
    text(g,strap,45,355,18,sky,{mono:true,max:625});
    rect(g,44,1100,632,1,'#aa895c9d');
    text(g,look.foot,44,1152,32,cream,{italic:true,bold:false,max:630});
    text(g,source,44,1212,16,sky,{mono:true,max:628});
    rect(g,44,1242,632,2,'#415049');rect(g,44,1242,632*clamp(p),2,gold);
  }
  function draw(g,t,plan,assets={}){
    if(!g?.canvas||!plan?.shots?.length)return null;
    t=Math.max(0,Math.min(Number(t)||0,plan.duration??42));
    const shots=plan.shots,i0=shots.findIndex(s=>t>=s.start&&t<s.end),ix=i0<0?shots.length-1:i0,shot=shots[ix];
    const m=Math.max(0,motifs.indexOf(shot.visual)), index=motifs.includes(shot.visual)?m:ix%motifs.length;
    const look=sets[index],p=clamp((t-shot.start)/Math.max(.01,shot.end-shot.start));
    const c={truck:Math.cos(p*Math.PI)*(ix%2?18:-23),pedestal:6-14*ease(p),roll:(p-.5)*.024*(ix%2?-1:1),push:.024+.113*ease(p)};
    g.save();g.scale(g.canvas.width/W,g.canvas.height/H);g.imageSmoothingEnabled=true;
    const key=shot.media?.assetId??shot.assetId;
    const allowed=key && (shot.media?.status==='approved'||shot.media?.approval==='approved'||shot.approvalStatus==='approved');
    const item=allowed?assets[key]:null;
    const used=!!item&&approvedMedia(g,item,shot,p);
    const isMotion=used&&typeof item.videoWidth==='number';
    if(!used){
      atmosphere(g,p,t,look);sceneDraw[index](g,c,p,t);
      // Intentional phone viewing correction: lift the geometry, not the editorial type.
      g.save();g.globalCompositeOperation='screen';
      const lx=[467,358,351,395,363][index], ly=[646,744,720,810,760][index];
      rect(g,0,360,W,659,shade(g,lx,ly,364,index===2?'#5b8a9c6c':'#bd895584','#0a162900'));
      g.restore();
    }
    rect(g,0,0,W,H,shade(g,345,657,762,'#ffffff00','#030a11aa'));
    g.save();g.globalAlpha=.22;try{const tile=g.createPattern(texture(),'repeat');if(tile)rect(g,0,0,W,H,tile)}catch{}g.restore();
    const age=t-shot.start;
    if(ix>0&&age<.31&&!used){
      const k=1-ease(age/.31),x=720*ease(age/.31);
      g.save();g.globalAlpha=k*.36;g.translate(x,0);g.rotate(-.12);
      rect(g,-195,0,390,1360,grad(g,-195,0,195,0,[[0,'#dbad7800'],[.5,'#dbad78'],[1,'#dbad7800']]));
      g.restore();
    }
    const source=isMotion?'MOTION SOURCE  /  APPROVED CLIP':used?'APPROVED STILL  /  SINGLE-PLANE CAMERA MOVE':'MOTION SOURCE  /  PROCEDURAL PARALLAX';
    label(g,look,shot,t,p,ix,source);
    g.restore();
    return {shotId:shot.id??String(ix+1),source:isMotion?'approved_clip':used?'approved_still_single_plane':'procedural_parallax',layers:used?1:4,progress:p};
  }
  window.MXTMPhase2Renderer=Object.freeze({draw,version:'phase2-canvas-3'});
})();
