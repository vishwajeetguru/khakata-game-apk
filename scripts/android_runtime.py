"""Android-only adaptations of the locked V66 runtime. Fail on unexpected upstream bytes."""

def replace_once(source, old, new, tag):
    if source.count(old) != 1:
        raise ValueError(f"Android adaptation needs review: {tag}")
    return source.replace(old, new, 1)


_ANDROID_STYLE = b"""
<style id="kh-android-controls">
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose {
  min-block-size:44px; background:#f3ce84; color:#122833; border-color:#f8dea4;
}
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose *
  {color:inherit}
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose:focus-visible
  {outline:2px solid #fef2d1;outline-offset:3px}
body.kh48Mobile #khTouch #kh44FaceView[data-kh48-control] {
  min-width:44px;min-height:44px;pointer-events:auto;touch-action:none;
  padding:4px;font-size:10px;line-height:1.1;border-radius:50%;
}

body.kh48Mobile .kh26Life {display:none!important}
body.kh48Mobile #khTouch .kh22Action > span,
body.kh48Mobile #khTouch .kh22Stick > small {display:none}
body.kh48Mobile #khTouch :is(canvas,button)[data-kh48-control]{pointer-events:auto}
body.kh48Mobile #khTouch button[data-kh48-control]{
  min-width:44px;min-height:44px;box-sizing:border-box;display:grid;place-items:center;
  padding:0;border:1px solid #c1d4d79c;border-radius:50%;color:#eef9fa;
  background:#122632cb;box-shadow:0 3px 12px #0b172560;
}
body.kh48Mobile #khTouch .kh22Stick[hidden],
body.kh48Mobile #khTouch button[data-kh48-control][hidden],
body.kh48Mobile #khTouch button[data-kh48-control].kh48Off,
body.kh48Mobile #khTouch:not(.kh22Flight) button[data-air=yes],
body.kh48Mobile #khTouch.kh22Flight button[data-air=no]{display:none!important}
body.kh48Mobile #khTouch button[data-kh48-control] svg{width:52%;height:52%;pointer-events:none}
body.kh48Mobile #khTouch button[data-kh48-control]:focus-visible{outline:2px solid #f3ce84;outline-offset:3px}
body.kh48Mobile #khTouch button[data-kh48-control]:is(.held,:active,[aria-pressed=true]){background:#3b5966;border-color:#e9c984}
body.kh48Mobile #khTouch #khRadar[data-kh48-control]{--kh48-d:calc(clamp(58px,20dvh,76px)*var(--kh48-scale));width:var(--kh48-d)!important;height:var(--kh48-d);border:2px solid #d9e3dfb3!important}
body.kh48Mobile.indoors #khTouch #khRadar[data-kh48-control]{display:none}
body.kh48Mobile #khTouch [data-kh48-control=brake][aria-label=Jump]{border-color:#f1cd8e;color:#ffe3ad}
body.kh48Mobile #khTouch [data-kh48-control=fire][aria-label=Punch]{background:#452e29dd;border-color:#ebad88}
body.kh48Mobile #khTouch [data-kh48-control=aim][aria-label=Block]{background:#203b4bdd;border-color:#abd5e5}
body.kh48Mobile #khTouch [data-glyph=boxing],
body.kh48Mobile #khTouch [aria-label=Punch] [data-glyph=standard],
body.kh48Mobile #khTouch [aria-label=Block] [data-glyph=standard]{display:none}
body.kh48Mobile #khTouch :is([aria-label=Punch],[aria-label=Block]) [data-glyph=boxing]{display:inline}
</style>
"""


def android_runtime_bytes(path, data):
    patch = lambda before, after, label: replace_once(data, before, after, label)
    if path == "index.html":
        if b'id="kh-android-controls"' in data:
            raise ValueError("Android control styles already present")
        return patch(b"<body>", _ANDROID_STYLE + b"<body>", "Android control styles")
    if path == "src/game.js":
        data = patch(b"[[.66,145000],[.78,176000],[.61,118000]][mode]",
                     b"[[.66,145000],[.96,270000],[.61,118000]][mode]", "High SDR ceiling")
        data = patch(b"window.KHMobile.install({getKeys:()=>keys,look:",
                     b"window.KHMobile.install({getKeys:()=>keys,lookSurface:canvas,boat:()=>!!controlled&&!controlled.vehicle&&/Ghat$/.test(controlled.name||'')&&!flight,leaveBoat:()=>land(),passenger:()=>!!controlled?.vehicle?.passenger,lookSwipe:(dx,dy)=>kh57Look(dx*.004*v7Sensitivity,dy*.0036*v7Sensitivity),look:", "renderer touch surface")
        data = patch(b"blocked:()=>settings.open||mapOpen||!kh27Picker.hidden||window.kh28WheelOpen?.()||document.body.classList.contains('kh26TakingPhoto')",
                     b"blocked:()=>settings.open||mapOpen||!kh27Picker.hidden||window.kh28WheelOpen?.()||window.kh29LoadoutOpen?.()||v18PhotoOn||document.body.classList.contains('kh26TakingPhoto')", "modal-owned touch input")
        data = patch(b"profile:kh24HDR?'Auto':kh34Forced||kh23Phone||kh34Caveat?'Low (SDR)':'Auto (SDR)'",
                     b"profile:kh24HDR?'Auto':kh34Forced||kh34Caveat?'Low (SDR)':kh23Phone?'High (SDR)':'Auto (SDR)'", "High startup label on Android")
        data = patch(b"let kh49ResizeTimer=0,kh50WarmBudget=false,kh51BudgetRescue=false;",
                     b"""let kh49ResizeTimer=0,kh50WarmBudget=false,kh51BudgetRescue=false;
let khAndroidTier=1,khAndroidGood=0,khAndroidSlow=0;
const khAndroidTiers=[[.61,118000],[.98,250000],[1.18,360000]];
window.kh24Graphics.androidTier=1;
function khAndroidBudget(dt){
 const g=window.kh24Graphics;
 if(mode!==1||kh47Recovery||kh34Forced||kh51BudgetRescue){g.androidTier=0;return;}
 const old=khAndroidTier;
 khAndroidGood=dt<.035?khAndroidGood+1:Math.max(0,khAndroidGood-2);
 khAndroidSlow=dt>.054?khAndroidSlow+1:Math.max(0,khAndroidSlow-1);
 // High starts at the clear baseline. Load control only retracts the optional boost.
 if(old===1&&khAndroidGood>=46)khAndroidTier=2;
 else if(old===2&&khAndroidSlow>=22)khAndroidTier=1;
 if(old!==khAndroidTier){khAndroidGood=khAndroidSlow=0;resize();}
 g.androidTier=khAndroidTier;
}""", "frame-adaptive High quality tiers")
        data = patch(b"(kh50WarmBudget?[[.66,145000],[.96,270000],[.61,118000]][mode]:[.61,118000])",
                     b"(mode===1&&!kh34Forced?khAndroidTiers[khAndroidTier]:(kh50WarmBudget?[[.66,145000],[.96,270000],[.61,118000]][mode]:[.61,118000]))",
                     "High tier drawing-buffer ceilings")
        data = patch(b"scale=1;slow=fast=0;resize();",
                     b"scale=1;slow=fast=0;khAndroidTier=1;khAndroidGood=khAndroidSlow=0;window.kh24Graphics.androidTier=mode===1&&!kh34Forced&&!kh47Recovery&&!kh51BudgetRescue?1:0;resize();",
                     "reset render tier when changing quality")
        data = patch(b" if(kh47Mobile&&!kh52IOS&&mode===1&&window.ready&&!kh47Recovery&&!kh51BudgetRescue){\n",
                     b" if(kh47Mobile&&window.ready&&mode===1&&!flight){khAndroidBudget(dt);}\n else if(kh47Mobile&&!kh52IOS&&mode===1&&window.ready&&!kh47Recovery&&!kh51BudgetRescue){\n",
                     "adaptive High frame budget")
        data = patch(b"uniform float nearPlane,exposure,phase19,rain19,kh30Gain,kh30Focus,kh30Filter;uniform vec2 pix;",
                     b"uniform float nearPlane,exposure,phase19,rain19,kh30Gain,kh30Focus,kh30Filter,khAndroidDetail;uniform vec2 pix;", "SDR detail uniform")
        data = patch(b" vec3 c=texture2D(pic,p).rgb;\n float depth=",
                     b""" vec3 c=texture2D(pic,p).rgb;
 if(khAndroidDetail>.0&&kh30Focus<=.0){
   vec2 q=vec2(1.)/pix;
   vec3 avg=(texture2D(pic,p+q).rgb+texture2D(pic,p-q).rgb)*.5;
   c=max(vec3(0.),c+clamp(c-avg,vec3(-.04),vec3(.04))*khAndroidDetail);
 }
 float depth=""", "limited High-only texture detail pass")
        data = patch(b"kh30Focus:{value:0},kh30Filter:{value:0}},",
                     b"kh30Focus:{value:0},kh30Filter:{value:0},khAndroidDetail:{value:0}},", "detail uniform initialization")
        data = patch(b" post.uniforms.pic.value=target.texture;post.uniforms.depthMap.value=target.depthTexture;",
                     b""" post.uniforms.pic.value=target.texture;post.uniforms.depthMap.value=target.depthTexture;
 post.uniforms.khAndroidDetail.value=kh47Mobile&&mode===1&&khAndroidTier>0&&!flight&&!kh47Recovery&&!kh51BudgetRescue&&!v18PhotoOn ? .42 : 0;""",
                     "High-only SDR detail without touching Photo Focus")
        data = patch(
            b"const atmosphere={rainRoad:",
            b"const atmosphere={khAndroidSurface:{value:0},khAndroidContact:{value:new T.Vector4()},rainRoad:",
            "mobile world detail uniforms")
        data = patch(
            b"uniform float t;uniform sampler2D v9LampMap;",
            b"uniform float khAndroidSurface;uniform vec4 khAndroidContact;\nuniform float t;uniform sampler2D v9LampMap;",
            "world shader quality guard")
        data = patch(
            b" ro=mix(.93,.18,wetness);",
            b""" if(khAndroidSurface>.5){
   float nearRoad=1.-smoothstep(11.,39.,depth);
   float gritRelief=(fine.r-.5)*.24+(grain-.5)*.16;
   base*=1.+gritRelief*nearRoad*(1.-.45*wetness);
   base*=mix(vec3(.96,1.01,1.045),vec3(1.05,1.012,.95),edgeWear*.72);
 }
 ro=mix(.93,.18,wetness);""",
            "layered asphalt aggregate")
        data = patch(
            b""" base=mix(vec3(.098,.107,.027),vec3(.24,.125,.052),smoothstep(.28,.65,patches.b))*mix(.45,1.22,patches.r);
 }""",
            b""" base=mix(vec3(.098,.107,.027),vec3(.24,.125,.052),smoothstep(.28,.65,patches.b))*mix(.45,1.22,patches.r);
 if(khAndroidSurface>.5){
   float soil=smoothstep(.40,.72,patches.b);
   float coverage=1.-smoothstep(9.,43.,depth);
   vec3 tuft=texture2D(ageTex,P.xz*vec2(.57,.66)).rgb;
   vec3 soilGrain=texture2D(stoneTex,P.xz*vec2(1.46,1.22)).rgb;
   vec3 lush=mix(vec3(.045,.091,.019),vec3(.117,.185,.053),smoothstep(.25,.75,tuft.g));
   vec3 dirt=mix(vec3(.136,.085,.043),vec3(.233,.152,.078),soilGrain.r);
   vec3 terrain=mix(lush,dirt,soil)*mix(.73,1.20,patches.r);
   terrain*=1.+(soilGrain.g-.5)*.15*coverage;
   base=mix(base,terrain,.57+.22*coverage);
 }
 }""",
            "distance-faded grass and soil material")
        data = patch(
            b""" if(P.x>67.8&&P.x<80.2&&P.z< -22.91""",
            b""" if(khAndroidSurface>.5){
   float direct=clamp(n.y*.36+dot(n,normalize(vec3(-.58,.6,.47)))*.55,0.,1.);
   vec3 grade=mix(vec3(.88,.94,1.045),vec3(1.13,1.055,.965),direct);
   col*=mix(vec3(1.),grade,.74*daylight);
   if(khAndroidContact.w>.5&&n.y>.55&&abs(P.y-khAndroidContact.z)<.48){
     vec2 q=(P.xz-khAndroidContact.xy);
     float core=1.-smoothstep(.10,.46,length(q));
     float penumbra=1.-smoothstep(.18,.82,length((q-vec2(.16,-.11))*vec2(.84,1.16)));
     col*=1.-(.35*core+.21*penumbra)*(.55+.45*daylight);
   }
 }
 if(P.x>67.8&&P.x<80.2&&P.z< -22.91""",
            "directional daylight and player contact shadow")
        data = patch(
            b"const street=new T.Scene();street.background=hdr?skyTexture:new T.Color(0x91a9b5)",
            b"""const street=new T.Scene();street.background=hdr?skyTexture:new T.Color(0x91a9b5)
const khAndroidSky=new T.Mesh(new T.SphereGeometry(280,24,12),new T.ShaderMaterial({
 side:T.BackSide,depthTest:false,depthWrite:false,uniforms:{phase:atmosphere.period,wet:atmosphere.rainRoad},
 vertexShader:'varying vec3 viewDir;void main(){viewDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 viewDir;
 uniform float phase,wet;
 float hash21(vec2 n){return fract(sin(dot(n,vec2(127.1,311.7)))*43758.5453);}
 float skyNoise(vec2 p){vec2 f=fract(p),i=floor(p);f=f*f*(3.-2.*f);return mix(mix(hash21(i),hash21(i+vec2(1.,0.)),f.x),mix(hash21(i+vec2(0.,1.)),hash21(i+1.),f.x),f.y);}
 void main(){
   vec3 ray=normalize(viewDir);
   float h=clamp(ray.y,0.,1.),day=1.-step(1.5,phase),night=step(2.5,phase);
   vec3 low=mix(vec3(.49,.59,.69),vec3(.60,.49,.38),(1.-step(.5,phase))*.32);
   vec3 high=vec3(.105,.231,.42);
   vec3 sky=mix(low,high,pow(h,.66));
   vec2 cloudP=ray.xz/(.48+h)*vec2(2.2,3.4);
   float feather=skyNoise(cloudP)*.71+skyNoise(cloudP*2.01+1.6)*.29;
   float clouds=smoothstep(.57,.79,feather)*smoothstep(.035,.23,h)*.39;
   sky=mix(sky,vec3(.62,.67,.72),clouds);
   sky=mix(sky,vec3(.30,.37,.45),wet*.33);
   vec3 late=mix(vec3(.23,.21,.27),vec3(.058,.078,.16),h);
   vec3 dark=mix(vec3(.020,.034,.078),vec3(.004,.009,.027),h);
   gl_FragColor=vec4(mix(mix(late,dark,night),sky,day),1.);
 }`
}));
khAndroidSky.visible=false;khAndroidSky.frustumCulled=false;khAndroidSky.renderOrder=-200;street.add(khAndroidSky);""",
            "Android gradient sky and procedural cloud wisps")
        data = patch(
            b" renderer.setRenderTarget(target);renderer.render(street,camera);if(mounted&&!thirdPerson&&!avatar.r.visible)showBars()",
            b""" const worldQuality=kh47Mobile&&mode===1&&khAndroidTier>0&&!kh47Recovery&&!kh51BudgetRescue&&!kh34Forced;
 window.kh24Graphics.androidWorldDetail=worldQuality;
 atmosphere.khAndroidSurface.value=worldQuality?1:0;
 atmosphere.khAndroidContact.value.set(x,z,worldQuality&&!flight&&!controlled&&!mounted?kh28WalkGround(x,z):0,worldQuality&&!flight&&!controlled&&!mounted?1:0);
 khAndroidSky.visible=worldQuality;khAndroidSky.position.copy(camera.position);
 renderer.setRenderTarget(target);renderer.render(street,camera);if(mounted&&!thirdPerson&&!avatar.r.visible)showBars()""",
            "apply world quality only in Android High")
        data = patch(
            b"function khAndroidBudget(dt){",
            b"""let khAndroidFhdRequested=false;
try{khAndroidFhdRequested=localStorage.getItem('khAndroidFhd')==='1';}catch{}
const khAndroidFhdActive=()=>kh47Mobile&&mode===1&&khAndroidFhdRequested&&!kh34Forced&&!kh47Recovery&&!kh51BudgetRescue;
function khAndroidBudget(dt){
 if(khAndroidFhdActive())return;""",
            "fixed Full HD request and normal High governor separation")
        data = patch(
            b"const label=['Auto','High','Low'][mode]+(hdr?' (HDR)':' (SDR)');",
            b"const label=khAndroidFhdActive()?'Full HD (SDR)':['Auto','High','Low'][mode]+(hdr?' (HDR)':' (SDR)');",
            "active Full HD label")
        data = patch(
            b"  $('v7Quality').value=String(mode);",
            b"""  if(kh47Mobile&&!$('v7Quality').querySelector('option[value="3"]')){
   const fhd=document.createElement('option');fhd.value='3';fhd.textContent='Full HD 1080p';$('v7Quality').append(fhd);
  }
  if(opts[3])opts[3].disabled=!!(kh34Forced||kh47Recovery||kh51BudgetRescue);
  $('v7Quality').value=khAndroidFhdActive()?'3':String(mode);""",
            "selectable 1080p quality option")
        data = patch(
            b""" let w=Math.max(2,Math.floor(innerWidth*ratio)),h=Math.max(2,Math.floor(innerHeight*ratio));
 const prior=window.kh24Graphics.renderSize;if(prior&&prior[0]===w&&prior[1]===h)return;""",
            b""" const fullHD=khAndroidFhdActive();
 let w=fullHD?1920:Math.max(2,Math.floor(innerWidth*ratio)),h=fullHD?1080:Math.max(2,Math.floor(innerHeight*ratio));
 window.kh24Graphics.fhdRequested=khAndroidFhdRequested;
 window.kh24Graphics.fhdActive=fullHD;
 if(fullHD){
   const fit=Math.min(innerWidth/1920,innerHeight/1080);
   const cssW=1920*fit,cssH=1080*fit;
   Object.assign(canvas.style,{position:'absolute',left:(innerWidth-cssW)*.5+'px',top:(innerHeight-cssH)*.5+'px',width:cssW+'px',height:cssH+'px'});
 }else Object.assign(canvas.style,{position:'',left:'',top:'',width:'100vw',height:'100vh'});
 const prior=window.kh24Graphics.renderSize;if(prior&&prior[0]===w&&prior[1]===h)return;""",
            "exact 1920 by 1080 render target and aspect-correct presentation")
        data = patch(
            b"renderer.setSize(w,h,false);canvas.style.width='100vw';canvas.style.height='100vh'",
            b"renderer.setSize(w,h,false)",
            "preserve fitted display dimensions")
        data = patch(
            b"""function kh20Quality(selection){
 mode=[0,1,2].includes(selection)?selection:0;""",
            b"""function kh20Quality(selection,persistAndroid=true){
 if(selection===3&&(kh34Forced||kh47Recovery||kh51BudgetRescue||!kh47Mobile))return;
 khAndroidFhdRequested=selection===3;
 if(persistAndroid&&kh47Mobile)try{localStorage.setItem('khAndroidFhd',khAndroidFhdRequested?'1':'0');}catch{}
 mode=selection===3?1:[0,1,2].includes(selection)?selection:0;""",
            "persist explicit 1080p selection")
        data = patch(
            b"kh20Quality(mode);$('quality')",
            b"kh20Quality(khAndroidFhdRequested&&mode===1&&!kh34Forced&&!kh47Recovery?3:mode,false);$('quality')",
            "restore the chosen Full HD mode after relaunch")
        data = patch(
            b"kh20Quality(n);try{localStorage.setItem('kh50Quality',String(n))",
            b"kh20Quality(n);try{localStorage.setItem('kh50Quality',String(n===3?1:n))",
            "keep the High baseline for 1080p preference")
        data = patch(
            b"window.kh20InstallMenu?.(settings,{cue:villageSounds.menuCue,renderSize:()=>[frame.width,frame.height]});",
            b"kh50RefreshGraphics();window.kh20InstallMenu?.(settings,{cue:villageSounds.menuCue,renderSize:()=>[frame.width,frame.height]});",
            "populate the quality row before pause menu hydration")
        data = patch(
            b" const target=kh21FlightTarget();",
            b""" const target=khAndroidFhdActive()?frame:kh21FlightTarget();
 window.kh24Graphics.sceneRenderSize=[target.width,target.height];""",
            "verify actual scene render resolution, including eagle camera")
        data = patch(
            b"khAndroidSurface:{value:0},khAndroidContact:",
            b"khAndroidSurface:{value:0},khAndroidNativeDetail:{value:0},khAndroidContact:",
            "Full HD material-detail uniform")
        data = patch(
            b"uniform float khAndroidSurface;uniform vec4 khAndroidContact;",
            b"uniform float khAndroidSurface,khAndroidNativeDetail;uniform vec4 khAndroidContact;",
            "Full HD surfacing shader quality guard")
        data = patch(
            b""" n=normalize(n+vec3(rip.x,0.,rip.y)*2.);""",
            b""" if(khAndroidNativeDetail>.5){
   float materialFade=1.-smoothstep(9.,43.,depth);
   // Keep rain puddles flat; reveal the dry aggregate without adding a texture.
   vec2 relief=(fine.rb-.5)*.083*materialFade*(1.-wetness);
   n=normalize(n+vec3(relief.x,0.,relief.y));
 }
 n=normalize(n+vec3(rip.x,0.,rip.y)*2.);""",
            "Full HD aggregate normal variation")
        data = patch(
            b"""   terrain*=1.+(soilGrain.g-.5)*.15*coverage;
   base=mix(base,terrain,.57+.22*coverage);""",
            b"""   terrain*=1.+(soilGrain.g-.5)*.15*coverage;
   if(khAndroidNativeDetail>.5){
     float blades=smoothstep(.39,.72,texture2D(ageTex,P.xz*vec2(4.4,1.7)).g);
     terrain*=1.+(blades-.48)*.24*coverage*(1.-soil);
   }
   base=mix(base,terrain,.57+.22*coverage);""",
            "Full HD grass detail with distance fade")
        data = patch(
            b" atmosphere.khAndroidSurface.value=worldQuality?1:0;",
            b" atmosphere.khAndroidSurface.value=worldQuality?1:0;\n atmosphere.khAndroidNativeDetail.value=khAndroidFhdActive()?1:0;",
            "enable fine terrain detail only in actual Full HD")
        data = patch(
          b" let [hz,top,len]=({Cow:[131,168,1.14],Ox:[91,113,1.24],Cat:[548,815,.7],Pig:[92,171,.23],Goat:[359,418,.7],Hen:[543,675,.12],Chick:[2400,3100,.116]})[name]",
          b" const toneSpec=({Cow:[131,168,1.14],Ox:[91,113,1.24],Cat:[548,815,.7],Pig:[92,171,.23],Goat:[359,418,.7],Hen:[543,675,.12],Chick:[2400,3100,.116]})[name];if(!toneSpec)return;const [hz,top,len]=toneSpec", "guard unsupported ambient animal cue")
        # Stability builds use their own Android package. Never restore a high
        # graphics preference on boot; keep the full world and stage assets.
        data = patch(b"if(!kh52IOS)return Promise.all(items.map(task));",
                     b"if(!kh52IOS&&!/Android/i.test(navigator.userAgent))return Promise.all(items.map(task));",
                     "decode initial Android asset batches serially")
        data = patch(b"const limit=kh52IOS?768:1024;",
                     b"const limit=kh52IOS||/Android/i.test(navigator.userAgent)?768:1024;",
                     "cap Android texture upload dimensions")
        data = patch(
            b"let mode=kh34Forced||kh34Caveat?2:(kh34Request==='high'?1:kh50Saved??1),",
            b"let mode=kh34Forced||kh34Caveat?2:0,",
            "start in Balanced and never restore High after relaunch")
        data = patch(
            b"let khAndroidFhdRequested=false;\ntry{khAndroidFhdRequested=localStorage.getItem('khAndroidFhd')==='1';}catch{}\nconst khAndroidFhdActive=()=>kh47Mobile&&mode===1&&khAndroidFhdRequested&&!kh34Forced&&!kh47Recovery&&!kh51BudgetRescue;",
            b"let khAndroidFhdRequested=false;\nconst khAndroidFhdActive=()=>false;",
            "disable fixed 1080p for the compatibility preview")
        data = patch(
            b"""  if(kh47Mobile&&!$('v7Quality').querySelector('option[value="3"]')){
   const fhd=document.createElement('option');fhd.value='3';fhd.textContent='Full HD 1080p';$('v7Quality').append(fhd);
  }
  if(opts[3])opts[3].disabled=!!(kh34Forced||kh47Recovery||kh51BudgetRescue);""",
            b"  opts[0].textContent='Balanced (SDR)';opts[1].textContent='High (this session)';\n  opts[0].disabled=opts[1].disabled=!!(kh34Forced||kh47Recovery||kh51BudgetRescue);",
            "show stable and session-only quality options")
        data = patch(b"['Auto','High','Low'][mode]",b"['Balanced','High','Low'][mode]","Balanced status label")
        data = patch(
            b" if(selection===3&&(kh34Forced||kh47Recovery||kh51BudgetRescue||!kh47Mobile))return;",
            b" if(selection===3)return;\n if(kh34Forced||kh47Recovery||kh51BudgetRescue)selection=2;",
            "do not allow High in a recovery session")
        data = patch(
            b"""(mode===1&&!kh34Forced?khAndroidTiers[khAndroidTier]:(kh50WarmBudget?[[.66,145000],[.96,270000],[.61,118000]][mode]:[.61,118000]))""",
            b"[[.72,118000],[.87,160000],[.52,90000]][mode]",
            "cap Balanced, High and Low rendering budgets from startup")
        data = patch(
            b""" if(kh47Mobile&&window.ready&&mode===1&&!flight){khAndroidBudget(dt);}
 else if(kh47Mobile&&!kh52IOS&&mode===1&&window.ready&&!kh47Recovery&&!kh51BudgetRescue){
  slow=dt>.048?slow+1:Math.max(0,slow-1);fast=dt<.028?fast+1:0;
  if(!kh50WarmBudget&&fast>=26){kh50WarmBudget=true;fast=slow=0;resize();}
  else if(kh50WarmBudget&&slow>=18){kh50WarmBudget=false;fast=slow=0;resize();}
 }else if(!mode&&frames>12){""",
            b" if(!mode&&frames>12){",
            "keep High capped with no automatic upgrade")
        data = patch(
            b"\nfunction kh25Frame(now){",
            b"\n let khAndroidNextFrame=0;\nfunction kh25Frame(now){",
            "Android draw pacing state")
        data = patch(
            b""" if(window.KHMobileLayout?.portrait()){last=now;kh25Schedule();return;}
 try{draw(now);kh25Errors=0;}""",
            b""" if(window.KHMobileLayout?.portrait()||document.hidden){last=now;khAndroidNextFrame=0;kh25Schedule();return;}
  // Reuse the single frame scheduler; cap work, not simulation time.
  const framePeriod=1000/30;
  if(now+0.5<khAndroidNextFrame){kh25Schedule();return;}
  khAndroidNextFrame=khAndroidNextFrame>0&&now-khAndroidNextFrame<framePeriod
    ?khAndroidNextFrame+framePeriod:now+framePeriod;
  try{draw(now);kh25Errors=0;}""",
            "pace Android gameplay to a maximum target of 30 FPS")
        data = patch(b"kh34RetryButton.textContent='Restart with High graphics';",
                     b"kh34RetryButton.textContent='Restart in Balanced mode';",
                     "recovery action no longer forces High")
        return data

    if path == "src/v48-mobile-layout.js":
        data = patch(b"""  move:['Move',11,79,1],look:['Look',91,82,1],run:['Run / boost',20,56,1],
  brake:['Jump / brake',73,81,1],fire:['Punch / use',91,49,1],aim:['Block / aim',81,49,1],
  interact:['Interact / vehicle seat',71,48,1],loot:['Pick up',62,48,1],reload:['Reload',81,66,1],
  wheel:['Emotes',28,73,0],eagleCall:['Eagle whistle',12,40,1],talk:""",
            b"""  move:['Move',12,80,1],run:['Run / boost',23,64,1],
  brake:['Jump / brake',91,83,1],fire:['Punch / use',92,57,1],aim:['Block / aim',80,69,1],
  interact:['Interact / vehicle seat',78,46,1],loot:['Pick up',67,65,1],reload:['Reload',77,87,1],
  wheel:['Actions',30,42,1],faceView:['Face view',20,42,1],eagleCall:['Eagle whistle',10,42,1],
  mapHud:['Map',93,15,1],photoHud:['Photo',73,13,1],settingsHud:['Settings',83,13,1],eagleHud:['Eagle view',63,13,1],talk:""", "Android HUD layout")
        data = patch(b"  horn:['Horn',81,51,1],boost:['Fly faster',21,57,1],up:['Fly up',91,49,1],down:['Fly down',81,49,1]",
                     b"  horn:['Horn',91,57,1],boost:['Fly faster',23,64,1],up:['Fly up',92,57,1],down:['Fly down',91,83,1]", "ride and eagle HUD layout")
        data = patch(b"const storageKey='kh48MobileLayout-1';",
                     b"""const storageKey='kh49AndroidLayout-1';
 const previousDefaults={move:[11,79,1],run:[20,56,1],brake:[73,81,1],fire:[91,49,1],aim:[81,49,1],
  interact:[71,48,1],loot:[62,48,1],reload:[81,66,1],wheel:[28,73,0],faceView:[31,22,1],
  eagleCall:[12,40,1],horn:[81,51,1],boost:[21,57,1],up:[91,49,1],down:[81,49,1]};
 function migrate(previous){
  if(!previous||typeof previous!=='object')return null;
  const custom={};
  for(const [id,entry] of Object.entries(previous)){
   if(!presets[id]||!entry||typeof entry!=='object')continue;
   const v={...entry}, old=previousDefaults[id];
   if(old){if(v.x===old[0])delete v.x;if(v.y===old[1])delete v.y;if(v.shown===!!old[2])delete v.shown;}
   custom[id]=v;
  }
  return custom;
 }""", "Android layout version and saved customizations")
        data = patch(b"raw=JSON.parse(localStorage.getItem(storageKey)||'null');",
                     b"raw=JSON.parse(localStorage.getItem(storageKey)||'null')||migrate(JSON.parse(localStorage.getItem('kh48MobileLayout-1')||'null'));", "Android layout migration")
        data = patch(b"const nodes={move:root.querySelector('.kh22Move'),look:root.querySelector('.kh22Look')};",
                     b"const nodes={move:root.querySelector('.kh22Move')};", "single stick editor")
        data = patch(b"""const modes={foot:['move','look','run','brake','fire','aim','interact','loot','reload','wheel','eagleCall','talk','shoulder','center','gear','camera','drive','ride','passenger'],ride:['move','look','run','brake','interact','horn','camera'],flight:['move','look','boost','up','down']};""",
                     b"""const shared=['mapHud','photoHud','settingsHud','eagleHud'];
  const modes={foot:['move','run','brake','fire','aim','interact','loot','reload','wheel','faceView','eagleCall','talk','shoulder','center','gear','camera','drive','ride','passenger',...shared],ride:['move','run','brake','interact','horn','camera',...shared],flight:['move','boost','up','down',...shared]};""", "editable controls per player mode")
        return patch(b"Vehicle, item and flying buttons appear only when relevant.",
                     b"Swipe empty screen space on the right to look. Vehicle, item and flying buttons appear only when relevant.", "camera gesture hint")
    if path == "src/mobile.js":
        data = patch(b"""     function end(e){if(id===null||e&&e.pointerId!==id)return;const active=id;id=null;if(el.hasPointerCapture(active))el.releasePointerCapture(active);knob.style.removeProperty('--kx');knob.style.removeProperty('--ky');if(aim)look=[0,0];else{Object.assign(axes,{active:false,front:0,side:0});for(const k of movement)api.getKeys()[k]=false;}}
     el.onpointerdown=e=>{if(e.button!==0||id!==null)return;e.preventDefault();id=e.pointerId;el.setPointerCapture(id);move(e)};
     el.onpointermove=move;el.onpointerup=el.onpointercancel=el.onlostpointercapture=end;resets.push(()=>end());""",
        b"""     function end(e){
       if(id===null||(e&&e.pointerId!==id))return;
       const active=id;id=null;
       knob.style.removeProperty('--kx');knob.style.removeProperty('--ky');
       if(aim)look=[0,0];
       else{Object.assign(axes,{active:false,front:0,side:0});for(const key of movement)api.getKeys()[key]=false;}
       try{if(el.hasPointerCapture(active))el.releasePointerCapture(active);}catch{}
     }
     el.onpointerdown=e=>{
       if(e.button!==0||id!==null)return;
       e.preventDefault();id=e.pointerId;
       try{el.setPointerCapture(id);}catch{}
       move(e);
     };
     window.addEventListener('pointermove',move,true);
     for(const type of ['pointerup','pointercancel','lostpointercapture'])window.addEventListener(type,end,true);
     resets.push(()=>end());""", "pointer-specific input cleanup")
        data = patch(b"window.KHMobile.releaseControls=clear;window.KHMobileLayout?.mount(root);",
                     b"""const face=document.getElementById('kh44FaceView');
   if(face&&window.KHMobileLayout){
     face.dataset.extra='faceView';face.setAttribute('aria-label','Face view');
     face.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="11" r="4"/><path d="M8 20c0-3 8-3 8 0M3 8V4h4m10 0h4v4M3 16v4h3m12 0h3v-4"/></svg>';
     root.append(face);
   }
   for(const [id,key] of [['khRadar','mapHud'],['kh27PhotoHUD','photoHud'],['khGear','settingsHud'],['khEagle','eagleHud']]){
     const control=document.getElementById(id);
     if(control){control.dataset.extra=key;root.append(control);}
   }
   window.KHMobile.releaseControls=clear;window.KHMobileLayout?.mount(root);""", "Face View placement")
        data = patch(b'<div class="kh22Stick kh22Look" aria-label="Camera joystick"><div class="kh22Knob"></div><small>LOOK</small></div>', b'', "remove camera joystick")
        data = patch(b"stick(root.querySelector('.kh22Move'),false);stick(root.querySelector('.kh22Look'),true);",
            b"""stick(root.querySelector('.kh22Move'),false);
   const lookSurface=api.lookSurface;
   let swipe=null;
   function releaseSwipe(e){
     if(!swipe||(e&&e.pointerId!==swipe.id))return;
     const {id}=swipe;swipe=null;
     try{if(lookSurface.hasPointerCapture(id))lookSurface.releasePointerCapture(id);}catch{}
   }
   resets.push(()=>releaseSwipe());
   const canLook=()=>!root.hidden&&!document.hidden&&!api.blocked?.()&&!!window.ready;
   lookSurface.addEventListener('pointerdown',e=>{
     if(swipe||!canLook()||!['touch','pen'].includes(e.pointerType)||e.button!==0||e.clientX<innerWidth*.38)return;
     swipe={id:e.pointerId,x:e.clientX,y:e.clientY};
     e.preventDefault();e.stopImmediatePropagation();
     try{lookSurface.setPointerCapture(e.pointerId);}catch{}
   },true);
   window.addEventListener('pointermove',e=>{
     if(!swipe||e.pointerId!==swipe.id)return;
     if(!canLook()){releaseSwipe(e);return;}
     const dx=e.clientX-swipe.x,dy=e.clientY-swipe.y;
     swipe.x=e.clientX;swipe.y=e.clientY;
     if(dx||dy){e.preventDefault();e.stopImmediatePropagation();api.lookSwipe(dx,dy);}
   },{capture:true,passive:false});
   for(const type of ['pointerup','pointercancel','lostpointercapture'])window.addEventListener(type,releaseSwipe,true);""", "right-screen camera gesture")
        data = patch(b"const wheel=extra('wheel','Emotes'", b"const wheel=extra('wheel','Actions'", "icon-only Actions name")
        data = patch(b"const aim=extra('aim','Aim','<circle cx=\"12\" cy=\"12\" r=\"7\"/><path d=\"M12 7v10m-5-5h10\"/>'",
          b"const aim=extra('aim','Aim','<g data-glyph=\"standard\"><circle cx=\"12\" cy=\"12\" r=\"7\"/><path d=\"M12 7v10m-5-5h10\"/></g><path data-glyph=\"boxing\" d=\"M12 2l8 4v5c0 5-4 9-8 11-4-2-8-6-8-11V6z\"/>'", "Block shield icon")
        data = patch(b'''<path d="M12 2l2.2 6.2 6.5-2.2-3.1 6 4.4 4-6.3.4L12 22l-3.7-5.6-6.3-.4 4.4-4-3.1-6 6.5 2.2z"/>''', b'''<path data-glyph="standard" d="M12 2l2.2 6.2 6.5-2.2-3.1 6 4.4 4-6.3.4L12 22l-3.7-5.6-6.3-.4 4.4-4-3.1-6 6.5 2.2z"/><path data-glyph="boxing" d="M5 13V8a2 2 0 0 1 4 0V6a2 2 0 0 1 4 0v1a2 2 0 0 1 4 0v2a2 2 0 0 1 4 0v4c0 4-2 6-5 7H9c-3-2-5-4-5-7v-1c0-2 4-3 6 0m-1 8v2m7-2v2"/>''', "Punch fist icon")
        data = patch(b"function tap(){const target=name==='interact'", b"function tap(){if(name==='interact'&&api.boat?.()){api.leaveBoat?.();return;}const target=name==='interact'", "return boat to ghat by touch")
        data = patch(b"const exitState=window.kh38ExitState?.(),riding=!!api.vehicle?.(),seatHint=window.kh27VehicleHint?.();const action=exitState?",
                     b"const afloat=!!api.boat?.(),passenger=!!api.passenger?.(),exitState=afloat?{stopped:true}:window.kh38ExitState?.(),riding=afloat||!!api.vehicle?.(),seatHint=window.kh27VehicleHint?.();const action=afloat?'Return to ghat':exitState?", "boat and passenger contexts")
        data = patch(b"actions.querySelector('[data-action=horn]').hidden=!riding;",
                     b"""actions.querySelector('[data-action=horn]').hidden=!riding||afloat||passenger;
   run.hidden=afloat||passenger;jumpOrBrake.hidden=afloat||passenger;
   const moveStick=root.querySelector('.kh22Move');
   if(moveStick.hidden!==passenger){clear();moveStick.hidden=passenger;}""", "driver-only actions")
        data = patch(b"onFoot=!api.vehicle?.()&&!flight",b"onFoot=!riding&&!flight","hide walking HUD on boats")
        return patch(b"window.addEventListener('blur',clear);document.addEventListener",
                     b"window.addEventListener('blur',clear);window.addEventListener('pagehide',clear);document.addEventListener",
                     "page lifecycle cleanup")
    return data
